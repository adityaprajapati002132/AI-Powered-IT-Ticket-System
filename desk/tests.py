from unittest.mock import patch
from datetime import timedelta
from django.core.management import call_command
from django.utils import timezone
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from .models import Ticket, Event
from .triage import local, classify


class SupportTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("customer", password="customer-test")
        cls.other = User.objects.create_user("another")
        cls.agent = User.objects.create_user("agent", is_staff=True)
        cls.admin = User.objects.create_user("admin", is_superuser=True, is_staff=True)
        cls.second = User.objects.create_user("second", is_staff=True)

    def setUp(self):
        self.client.force_authenticate(self.owner)
        self.mock = patch("desk.triage.gemini", return_value=None)
        self.mock.start()
        self.addCleanup(self.mock.stop)
        res = self.client.post(
            "/api/tickets/",
            {
                "title": "VPN outage",
                "description": "Entire office lost network access.",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.t = Ticket.objects.get()
        self.url = f"/api/tickets/{self.t.pk}/"

    def update(self, user, **data):
        self.client.force_authenticate(user)
        return self.client.patch(self.url, data, format="json")

    def accept(self):
        r = self.update(self.agent, status="Open", version=1)
        self.assertEqual(r.status_code, 200)
        self.t.refresh_from_db()
        self.assertEqual(self.t.agent, self.agent)

    def test_classifier(self):
        self.assertEqual((self.t.category, self.t.priority), ("Network", "Critical"))
        self.assertEqual(
            local("Broken laptop", "Battery failure")["category"], "Hardware"
        )
        self.assertEqual(local("xyz", "something strange")["category"], "Other")

    def test_bad_provider_response(self):
        with patch("desk.triage.gemini", return_value={"category": [], "priority": 42}):
            self.assertEqual(
                classify("reset password", "locked out")["source"], "Local classifier"
            )

    def test_access(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.get("/api/tickets/").data, [])
        self.assertEqual(
            self.client.post(self.url + "messages/", {"text": "hello"}).status_code, 403
        )
        self.assertEqual(
            self.update(self.owner, status="Open", version=1).status_code, 403
        )

    def test_agent_scope(self):
        self.accept()
        self.assertEqual(
            self.update(self.second, version=2, priority="Low").status_code, 403
        )
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(
            self.update(self.agent, version=2, agent=self.second.id).status_code, 403
        )
        self.assertEqual(
            self.update(self.admin, version=2, agent=self.second.id).status_code, 200
        )

    def test_no_double_accept(self):
        self.accept()
        self.assertEqual(
            self.update(self.admin, version=1, status="Open").status_code, 409
        )
        self.assertEqual(Ticket.objects.count(), 1)

    def test_workflow(self):
        self.accept()
        self.assertEqual(
            self.update(self.agent, version=2, status="Closed").status_code, 400
        )
        for i, s in enumerate(["In progress", "Resolved", "Closed", "Open"], 2):
            self.assertEqual(
                self.update(self.agent, version=i, status=s).status_code, 200
            )
        self.t.refresh_from_db()
        self.assertIsNone(self.t.resolved)
        self.assertEqual(Event.objects.count(), 6)

    def test_chat(self):
        self.accept()
        self.assertEqual(
            self.client.post(self.url + "draft/").data["source"], "Local template"
        )
        self.assertEqual(
            self.client.post(
                self.url + "messages/", {"text": "Please retry."}
            ).status_code,
            201,
        )
        self.t.refresh_from_db()
        self.assertIsNotNone(self.t.first_reply)
        self.client.force_authenticate(self.owner)
        self.assertEqual(
            self.client.get(self.url).data["events"][-1]["text"], "Please retry."
        )
        self.assertEqual(self.client.post(self.url + "draft/").status_code, 403)

    def test_escalation(self):
        self.t.created = timezone.now() - timedelta(hours=9)
        self.t.save()
        call_command("check_sla")
        call_command("check_sla")
        self.t.refresh_from_db()
        self.assertEqual(self.t.escalation, 2)
        self.assertEqual(Event.objects.filter(text__startswith="Escalation").count(), 1)

    def test_jwt(self):
        self.client.force_authenticate(None)
        tokens = self.client.post(
            "/api/login/", dict(username="customer", password="customer-test")
        ).data
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + tokens["access"])
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.client.credentials()
        self.assertEqual(
            self.client.post(
                "/api/logout/", {"refresh": tokens["refresh"]}
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                "/api/refresh/", {"refresh": tokens["refresh"]}
            ).status_code,
            401,
        )

    def test_registration(self):
        self.client.force_authenticate(None)
        data = dict(
            username="new-user",
            name="Test User",
            password="customer-demo",
            is_staff=True,
        )
        self.assertEqual(
            self.client.post("/api/register/", data, format="json").data["role"],
            "Customer",
        )
        self.assertEqual(
            self.client.post("/api/register/", data, format="json").status_code, 400
        )


class DeploymentTests(APITestCase):
    def test_setup_does_not_promote_existing_customer(self):
        from django.core.management.base import CommandError
        customer = User.objects.create_user("deskadmin")
        with self.assertRaises(CommandError):
            call_command("setup_owner")
        customer.refresh_from_db()
        self.assertFalse(customer.is_superuser)

    def test_no_sample_accounts_when_hosted(self):
        from django.core.management.base import CommandError
        with self.settings(HOSTED=True):
            with self.assertRaises(CommandError):
                call_command("seed_demo")
        self.assertFalse(User.objects.exists())

    def test_owner_setup_does_not_reset_existing_password(self):
        import secrets
        password = secrets.token_urlsafe(24)
        with patch.dict("os.environ", ADMIN_PASSWORD=password):
            call_command("setup_owner")
        with patch.dict("os.environ", ADMIN_PASSWORD=secrets.token_urlsafe(24)):
            call_command("setup_owner")
        owner = User.objects.get(username="deskadmin")
        self.assertTrue(owner.is_superuser)
        self.assertTrue(owner.check_password(password))
