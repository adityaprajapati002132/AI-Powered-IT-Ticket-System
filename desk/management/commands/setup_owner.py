"""Create the first owner once. Never promote an existing customer."""
import os
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from desk.models import Article

ARTICLES = [
    (
        "Access",
        "How do I reset my password?",
        "Open your company’s sign-in page and select Forgot password. Verify your identity and use the newest reset link. If the link has expired, request another one. Never share a password or OTP in a ticket.",
    ),
    (
        "Network",
        "Troubleshoot a VPN connection",
        "Confirm that a public website opens before starting the VPN. Reconnect using your usual work profile and note any error code. If it persists, include the time and network type in a new request.",
    ),
    (
        "Hardware",
        "Connect a second display",
        "Check power and cable connections. Select the correct input on the monitor. In Windows, use Win + P and select Extend. Report the device model if the display is still missing.",
    ),
    (
        "Billing",
        "Report a duplicate invoice",
        "Check whether the invoice references and dates match. Send the invoice references to support. Leave out full card numbers, bank details and payment credentials.",
    ),
    (
        "Software",
        "What should I include in a bug report?",
        "Include the app version, steps to reproduce the issue, expected result and actual result. Remove personal data from error messages before sharing them.",
    ),
]


class Command(BaseCommand):
    help = "Initialize a dedicated helpdesk database with an owner and articles."

    @transaction.atomic
    def handle(self, **options):
        if User.objects.filter(is_superuser=True, is_active=True).exists():
            self.stdout.write("An active administrator already exists. No credentials changed.")
            return
        if User.objects.filter(username__iexact="deskadmin").exists():
            raise CommandError("Reserved username in use. Check your dedicated database.")
        password = os.getenv("ADMIN_PASSWORD", "")
        if len(password.strip()) < 16 or password.strip() != password or len(password)>128:
            raise CommandError("Set ADMIN_PASSWORD to 16-128 characters with no outer whitespace.")
        User.objects.create_superuser(username="deskadmin", first_name="Desk Admin", password=password)
        for category, title, body in ARTICLES:
            Article.objects.get_or_create(title=title, defaults={"category":category, "body":body})
        self.stdout.write("Initial administrator created.")
