from django.core.management.base import BaseCommand
from django.db import transaction
from desk.models import Ticket
from desk.api import record
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = "Log first-response and resolution breaches once per escalation level."

    def handle(self, **opts):
        n = 0
        with transaction.atomic():
            bot, _ = User.objects.get_or_create(
                username="@sla",
                defaults={"is_active": False, "first_name": "SLA monitor"},
            )
            for t in Ticket.objects.select_for_update().exclude(
                status__in=["Resolved", "Closed"]
            ):
                sla = t.sla()
                level = 2 if sla["late"] else 1 if sla["missed"] else 0
                if level > t.escalation:
                    t.escalation = level
                    t.save(update_fields=["escalation"])
                    record(
                        t,
                        bot,
                        "Escalation "
                        + str(level)
                        + (
                            " · Resolution overdue"
                            if level == 2
                            else " · First response overdue"
                        ),
                    )
                    n += 1
        self.stdout.write(f"{n} new escalations")
