from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from desk.models import Ticket, Event, Article
from desk.triage import local

CASES = [
    (
        "VPN disconnects every few minutes",
        "The VPN connection drops during video calls on home wifi.",
        "High",
    ),
    (
        "Unable to reset account password",
        "My reset link expires as soon as I open the email.",
        "Medium",
    ),
    (
        "Laptop screen flickering",
        "The laptop display flashes when I unplug the charger.",
        "High",
    ),
    (
        "Duplicate charge on invoice",
        "Please check the two identical charges on this month’s invoice.",
        "Medium",
    ),
    (
        "Outlook calendar not syncing",
        "New meetings are missing from the calendar in the app.",
        "Low",
    ),
    (
        "Office Wi-Fi outage",
        "No one on the third floor can connect to the wireless network.",
        "Critical",
    ),
    (
        "New team member needs access",
        "Please enable read access to the shared project folder.",
        "Low",
    ),
    (
        "Printer shows offline",
        "The shared printer has power but is missing from the device list.",
        "Medium",
    ),
    (
        "Teams crashes during screen sharing",
        "The Teams app closes after I click share.",
        "High",
    ),
    (
        "Update subscription details",
        "Please correct our billing contact for the next invoice.",
        "Low",
    ),
    (
        "SSO sign-in blocked",
        "I get an authentication error after approving the MFA prompt.",
        "High",
    ),
    (
        "External monitor is blank",
        "The monitor is not detected after I reconnect my laptop.",
        "Medium",
    ),
    (
        "Slow internet on office network",
        "Large files take more than ten minutes to download.",
        "Medium",
    ),
    (
        "Excel license not recognised",
        "I cannot edit any spreadsheet after the software update.",
        "Medium",
    ),
    ("Webcam missing in calls", "My camera does not appear in the device menu.", "Low"),
    (
        "Email delivery delayed",
        "Messages in Outlook arrive thirty minutes late.",
        "High",
    ),
]
from .setup_owner import ARTICLES
from django.conf import settings
from django.core.management.base import CommandError
from getpass import getpass

class Command(BaseCommand):
    help = "Create synthetic demo content in an empty database."

    @transaction.atomic
    def handle(self, **opts):
        if settings.HOSTED:
            raise CommandError("Local samples are disabled on hosted services.")
        if User.objects.exclude(username="@sla").exists():
            self.stdout.write("Existing accounts found. No changes made.")
            return
        password = getpass("Choose local demo password (10+ characters, hidden): ")
        if len(password.strip()) < 10:
            raise CommandError("Use 10 or more characters.")
        users = []
        for i, (login, name) in enumerate(
            [
                ("admin", "Local Admin"),
                ("agent", "Priya Shah"),
                ("rohan", "Rohan Mehta"),
                ("customer", "Aarav Singh"),
                ("isha", "Isha Kapoor"),
                ("dev", "Dev Patel"),
                ("tara", "Tara Jain"),
            ]
        ):
            users.append(
                User.objects.create_user(
                    username=login,
                    first_name=name,
                    password=password if i in [0, 1, 3] else None,
                    is_staff=i < 3,
                    is_superuser=i == 0,
                )
            )
        now = timezone.now()
        for j in reversed(range(57)):
            i = j % len(CASES)
            title, desc, priority = CASES[i]
            created = now - timedelta(
                minutes=(
                    [8, 22, 45, 78, 100, 125, 150, 182, 207, 240, 255][j]
                    if j < 11
                    else 60 * (6 + (j - 11) * 3.35)
                )
            )
            state = (
                [
                    "Open",
                    "In progress",
                    "Open",
                    "Pending",
                    "Resolved",
                    "In progress",
                    "Pending",
                    "Open",
                    "Resolved",
                    "Open",
                    "Pending",
                ][j]
                if j < 11
                else [
                    "Resolved",
                    "Closed",
                    "Resolved",
                    "In progress",
                    "Resolved",
                    "Closed",
                    "Open",
                ][j % 7]
            )
            owner = users[3 + (j + j // 16) % 4]
            agent = None if state == "Pending" else users[1 + j % 2]
            result = local(title, desc)
            result["priority"] = priority
            t = Ticket.objects.create(
                title=title,
                description=desc,
                owner=owner,
                agent=agent,
                status=state,
                created=created,
                resolved=(
                    created + timedelta(minutes=55)
                    if state in ["Resolved", "Closed"]
                    else None
                ),
                first_reply=(
                    created + timedelta(minutes=10)
                    if state not in ["Pending", "Open"]
                    else None
                ),
                **result
            )
            Event.objects.create(
                ticket=t, actor=owner, text="Submitted request", created=created
            )
            if agent:
                Event.objects.create(
                    ticket=t,
                    actor=agent,
                    text="Accepted request as ticket",
                    created=created + timedelta(minutes=3),
                )
                if t.first_reply:
                    Event.objects.create(
                        ticket=t,
                        actor=agent,
                        text="Thanks for the details. I’m checking this now and will update you here.",
                        message=True,
                        created=t.first_reply,
                    )
                if t.resolved:
                    Event.objects.create(
                        ticket=t,
                        actor=agent,
                        text="Marked as " + state,
                        created=t.resolved,
                    )
        for cat, title, body in ARTICLES:
            Article.objects.create(category=cat, title=title, body=body)
        self.stdout.write("Seeded 57 example records.")
