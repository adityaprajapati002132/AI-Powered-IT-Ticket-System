import os, re
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import Ticket, Event, Article, TARGETS
from .triage import classify, local, draft, CATEGORIES


def field(req, key, size, minimum=1, strip=True):
    val = req.data.get(key) if isinstance(req.data, dict) else None
    if isinstance(val, str) and strip:
        val = val.strip()
    if not isinstance(val, str) or not minimum <= len(val) <= size:
        raise ValidationError(
            {"detail": f"{key.capitalize()} must contain {minimum}–{size} characters."}
        )
    return val


def check(test, reason):
    if not test:
        raise ValidationError({"detail": reason})


def person(u):
    if u:
        return dict(
            id=u.pk,
            name=u.get_full_name() or u.username,
            role="Admin" if u.is_superuser else "Agent" if u.is_staff else "Customer",
        )


def visible(u):
    qs = Ticket.objects.select_related("owner", "agent")
    if u.is_superuser:
        return qs
    if u.is_staff:
        return qs.filter(Q(agent=u) | Q(status="Pending") | Q(owner=u))
    return qs.filter(owner=u)


def item(t):
    return dict(
        id=t.pk,
        number=t.number,
        title=t.title,
        description=t.description,
        owner=person(t.owner),
        agent=person(t.agent),
        priority=t.priority,
        category=t.category,
        status=t.status,
        created=t.created,
        source=t.source,
        summary=t.summary,
        version=t.version,
        first_reply=t.first_reply,
        resolved=t.resolved,
        escalation=t.escalation,
        **t.sla(),
    )


def history(t):
    return [
        dict(actor=person(e.actor), text=e.text, message=e.message, created=e.created)
        for e in t.events.select_related("actor")
    ]


def record(t, u, text, chat=False):
    Event.objects.create(ticket=t, actor=u, text=text, message=chat)


def form(req):
    return field(req, "title", 120, 4), field(req, "description", 3000, 5)


@api_view(["POST"])
@permission_classes([AllowAny])
def register(req):
    username = field(req, "username", 40, 3)
    check(
        re.fullmatch(r"[a-zA-Z0-9._-]+", username),
        "Use letters, numbers, dots, hyphens or underscores.",
    )
    name = field(req, "name", 60, 2)
    password = field(req, "password", 128, 10, False)
    try:
        with transaction.atomic():
            u = User.objects.create_user(
                username=username, password=password, first_name=name
            )
    except IntegrityError:
        raise ValidationError({"detail": "This username is taken."})
    return Response(person(u), status=201)


@api_view(["GET"])
def workspace(req):
    u = req.user
    agents = (
        [
            person(x)
            for x in User.objects.filter(is_active=True, is_staff=True).order_by(
                "first_name"
            )
        ]
        if u.is_staff
        else []
    )
    return Response(
        dict(
            me=person(u),
            agents=agents,
            tickets=[item(t) for t in visible(u).order_by("-created")],
            articles=list(Article.objects.filter(published=True).values()),
            categories=CATEGORIES,
            priorities=list(TARGETS),
            cloud=bool(os.getenv("GEMINI_API_KEY")),
        )
    )


@api_view(["POST"])
def preview(req):
    return Response(local(*form(req)))


@api_view(["POST", "GET"])
def collection(req):
    if req.method == "GET":
        return Response([item(t) for t in visible(req.user).order_by("-created")])
    title, desc = form(req)
    prediction = classify(title, desc)
    staff = req.user.is_staff
    with transaction.atomic():
        t = Ticket.objects.create(
            title=title,
            description=desc,
            owner=req.user,
            status="Open" if staff else "Pending",
            agent=req.user if staff else None,
            **prediction,
        )
        record(
            t, req.user, "Created ticket" if staff else "Submitted request for review"
        )
    return Response(item(t), status=201)


TRANSITIONS = {
    "Pending": ["Open"],
    "Open": ["In progress", "Resolved"],
    "In progress": ["Resolved", "Open"],
    "Resolved": ["Closed", "Open"],
    "Closed": ["Open"],
}


@api_view(["GET", "PATCH"])
def detail(req, pk):
    u = req.user
    if req.method == "GET":
        t = get_object_or_404(visible(u), pk=pk)
        return Response(
            dict(**item(t), events=history(t), next_states=TRANSITIONS[t.status])
        )
    if not u.is_staff:
        raise PermissionDenied()
    data = req.data
    check(
        isinstance(data, dict)
        and set(data) <= {"status", "agent", "priority", "category", "version"},
        "Invalid fields.",
    )
    with transaction.atomic():
        t = get_object_or_404(Ticket.objects.select_for_update(), pk=pk)
        if not (u.is_superuser or t.agent_id == u.pk or t.status == "Pending"):
            raise PermissionDenied()
        if t.version != data.get("version"):
            return Response(
                {"detail": "Ticket changed. Reopen it to see the latest version."},
                status=409,
            )
        state = data.get("status", t.status)
        changes = []
        if t.status == "Pending":
            check(state == "Open", "Accept this request first.")
            if "agent" not in data:
                data = {**data, "agent": u.pk}
        if "agent" in data:
            aid = data["agent"]
            if not u.is_superuser and aid != u.pk:
                raise PermissionDenied()
            check(type(aid) == int, "Select a support agent.")
            agent = get_object_or_404(User, pk=aid, is_active=True, is_staff=True)
            if agent != t.agent:
                t.agent = agent
                changes.append("Assigned to " + person(agent)["name"])
        for key, options in [("category", CATEGORIES), ("priority", list(TARGETS))]:
            if key in data and data[key] != getattr(t, key):
                check(data[key] in options, "Invalid " + key)
                changes.append(key.capitalize() + " changed to " + data[key])
                setattr(t, key, data[key])
        if state != t.status:
            check(state in TRANSITIONS[t.status], "Invalid status transition.")
            if state == "Resolved":
                t.resolved = timezone.now()
            if state == "Open":
                t.resolved = None
            changes.append(
                "Accepted request as ticket"
                if t.status == "Pending"
                else f"{t.status} → {state}"
            )
            t.status = state
        check(changes, "No changes to save.")
        t.version += 1
        t.save()
        record(t, u, " · ".join(changes))
        return Response(item(t))


@api_view(["POST"])
def message(req, pk):
    text = field(req, "text", 2000)
    with transaction.atomic():
        t = get_object_or_404(Ticket.objects.select_for_update(), pk=pk)
        u = req.user
        if not (u.is_superuser or u.pk in [t.owner_id, t.agent_id]):
            raise PermissionDenied()
        check(
            t.status not in ["Pending", "Closed"],
            "Conversation is unavailable for this status.",
        )
        record(t, u, text, True)
        if u.is_staff and not t.first_reply:
            t.first_reply = timezone.now()
            t.save(update_fields=["first_reply"])
    return Response({"sent": True}, status=201)


@api_view(["POST"])
def suggest(req, pk):
    t = get_object_or_404(visible(req.user), pk=pk)
    if not (req.user.is_superuser or t.agent == req.user):
        raise PermissionDenied()
    return Response(draft(t))
