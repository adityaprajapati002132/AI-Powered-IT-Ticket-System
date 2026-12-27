from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Response and resolution targets in hours (24/7 clock).
TARGETS = {"Critical": (0.5, 4), "High": (2, 12), "Medium": (6, 24), "Low": (12, 72)}
STATES = ["Pending", "Open", "In progress", "Resolved", "Closed"]


class Ticket(models.Model):
    owner = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="requests_made"
    )
    agent = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="cases", null=True, blank=True
    )
    title = models.CharField(max_length=120)
    description = models.TextField()
    category = models.CharField(max_length=32)
    priority = models.CharField(max_length=12, choices=[(x, x) for x in TARGETS])
    status = models.CharField(
        max_length=16,
        default="Pending",
        choices=[(x, x) for x in STATES],
        db_index=True,
    )
    source = models.CharField(max_length=50)
    summary = models.TextField()
    created = models.DateTimeField(default=timezone.now, db_index=True)
    first_reply = models.DateTimeField(null=True, blank=True)
    resolved = models.DateTimeField(null=True, blank=True)
    escalation = models.PositiveSmallIntegerField(default=0)
    version = models.PositiveIntegerField(default=1)

    @property
    def number(self):
        return f"{'REQ' if self.status=='Pending' else 'IT'}-{self.pk:04d}"

    def sla(self):
        now = timezone.now()
        first, due = [self.created + timedelta(hours=h) for h in TARGETS[self.priority]]
        end = self.resolved or now
        missed = (self.first_reply or end) > first
        late = end > due
        return dict(
            reply_by=first, due=due, missed=missed, late=late, breach=late or missed
        )


class Event(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    text = models.TextField()
    message = models.BooleanField(default=False)
    created = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created", "id"]


class Article(models.Model):
    title = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=32)
    body = models.TextField()
    published = models.BooleanField(default=True)
