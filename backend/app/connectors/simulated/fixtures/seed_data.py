"""Deterministic seeded workspace (ADR-006, docs/05 §6).

Dates are generated as offsets from "today" at seed time, so the demo never
goes stale. The workspace deliberately plants ONE discoverable connection —
an unfulfilled commitment, a document that exists but was never shared, and a
meeting agenda item that depends on both — reachable only by traversing the
entity graph, not by keyword search alone. This is the demo's core beat
(docs/01 §10, docs/12).

A second recurring pattern (an evening calendar event proposed for rescheduling
across two different runs) exists to drive the Standing Decision demo
(ADR-005): reject the same action kind twice, get offered a rule.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone


@dataclass
class SeedEntity:
    kind: str          # person|project|document|thread|meeting
    label: str
    normalized_key: str
    role: str = "mentions"  # role of THIS item -> entity


@dataclass
class SeedItem:
    kind: str          # email|event|document|note|task
    external_id: str
    title: str
    body: str
    participants: list[dict]
    day_offset: int    # relative to "today", may be negative (past) or positive (future)
    thread_key: str | None
    entities: list[SeedEntity] = field(default_factory=list)
    meta: dict = field(default_factory=dict)


def _iso(day_offset: int, hour: int = 9, minute: int = 0) -> str:
    now = datetime.now(timezone.utc)
    base = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return (base + timedelta(days=day_offset)).isoformat()


def build_seed_items() -> list[SeedItem]:
    ravi = SeedEntity("person", "Ravi Menon", "person:ravi-menon")
    priya_self = SeedEntity("person", "You", "person:self")
    northwind = SeedEntity("project", "Northwind", "project:northwind")
    thread_commercials = SeedEntity("thread", "Q3 commercials", "thread:q3-commercials")
    doc_pricing = SeedEntity("document", "Northwind Pricing v3", "document:northwind-pricing-v3")
    meeting_review = SeedEntity("meeting", "Northwind Q3 Review", "meeting:northwind-q3-review")

    lena = SeedEntity("person", "Lena Ortiz", "person:lena-ortiz")
    daniel = SeedEntity("person", "Daniel Kim", "person:daniel-kim")
    internal_project = SeedEntity("project", "Hackathon Launch", "project:hackathon-launch")
    evening_sync = SeedEntity("meeting", "Evening Team Sync", "meeting:evening-team-sync")

    items: list[SeedItem] = []

    # --- The planted connection: Northwind ------------------------------
    items.append(SeedItem(
        kind="email", external_id="mail-001", thread_key="thread-commercials",
        title="Re: Q3 commercials",
        body=(
            "Hi Ravi, thanks for your patience on this. I'll get you revised pricing "
            "by the end of this week so we're aligned before the review."
        ),
        participants=[{"name": "You", "email": "you@praxis.example", "role": "from"},
                      {"name": "Ravi Menon", "email": "ravi@northwind.example", "role": "to"}],
        day_offset=-9, entities=[ravi, northwind, thread_commercials],
    ))
    items.append(SeedItem(
        kind="document", external_id="doc-001", thread_key=None,
        title="Northwind Pricing v3",
        body="Q3 commercial terms — revised discount tiers and volume pricing for Northwind renewal.",
        participants=[{"name": "You", "email": "you@praxis.example", "role": "owner"}],
        day_offset=-7, entities=[northwind, doc_pricing],
        meta={"shared_with": []},  # never shared — the planted gap
    ))
    items.append(SeedItem(
        kind="event", external_id="evt-001", thread_key=None,
        title="Northwind Q3 Review",
        body="Quarterly business review. Agenda: roadmap update, support escalations, commercials.",
        participants=[
            {"name": "Ravi Menon", "email": "ravi@northwind.example", "role": "attendee"},
            {"name": "Lena Ortiz", "email": "lena@northwind.example", "role": "attendee"},
            {"name": "Daniel Kim", "email": "daniel@northwind.example", "role": "attendee"},
        ],
        day_offset=1, entities=[ravi, lena, daniel, northwind, meeting_review],
        meta={"start_hour": 9, "start_minute": 30, "end_hour": 10, "end_minute": 15, "agenda_open_item": "commercials"},
    ))
    items.append(SeedItem(
        kind="note", external_id="note-001", thread_key=None,
        title="Notes from last Northwind sync",
        body="Ravi flagged pricing needs to land before the Q3 review or the renewal timeline slips.",
        participants=[{"name": "You", "email": "you@praxis.example", "role": "author"}],
        day_offset=-10, entities=[ravi, northwind],
    ))

    # --- Standing Decision demo material: evening reschedules ----------
    for i, offset in enumerate([-4, 2], start=1):
        items.append(SeedItem(
            kind="event", external_id=f"evt-evening-{i:02d}", thread_key=None,
            title="Evening Team Sync",
            body="Daily sync with the launch team.",
            participants=[{"name": "Lena Ortiz", "email": "lena@example.com", "role": "attendee"},
                          {"name": "Daniel Kim", "email": "daniel@example.com", "role": "attendee"}],
            day_offset=offset, entities=[lena, daniel, internal_project, evening_sync],
            meta={"start_hour": 18, "start_minute": 30, "end_hour": 19, "end_minute": 0},
        ))

    # --- Noise / breadth: everyday mail, docs, notes, tasks -------------
    noise_specs = [
        ("email", "Standup notes — Tuesday", "Quick recap of yesterday's standup.", -6, "thread-standup"),
        ("email", "Invoice reminder: Q2 renewal", "Following up on the outstanding invoice.", -12, None),
        ("email", "Re: onboarding checklist", "Sharing the updated onboarding checklist for new hires.", -3, "thread-onboarding"),
        ("email", "Weekly newsletter", "This week's product updates and release notes.", -2, None),
        ("email", "Re: budget review", "Attaching the revised Q3 budget for your review.", -8, "thread-budget"),
        ("email", "Travel itinerary confirmation", "Your flight and hotel booking is confirmed.", -14, None),
        ("email", "Re: interview feedback", "Sharing feedback from yesterday's candidate interview.", -5, "thread-hiring"),
        ("email", "Server maintenance window", "Scheduled maintenance this weekend, minor downtime expected.", -1, None),
        ("event", "1:1 with manager", "Regular check-in.", -3, None),
        ("event", "Dentist appointment", "Personal.", 3, None),
        ("event", "Product design review", "Review new onboarding flow mockups.", 2, None),
        ("event", "All-hands", "Company-wide monthly update.", -15, None),
        ("document", "Onboarding Checklist v2", "Steps for onboarding a new team member.", -3, None),
        ("document", "Q3 Budget Draft", "Draft budget allocations across teams.", -8, None),
        ("document", "Hackathon Launch — Runbook", "Deployment runbook for the launch.", -2, None),
        ("document", "Interview Scorecard Template", "Standard scorecard for candidate interviews.", -20, None),
        ("note", "Ideas for next sprint", "Rough notes on candidate features.", -1, None),
        ("note", "Reading list", "Articles to read this month.", -18, None),
        ("note", "Grocery list", "Personal errand note.", -1, None),
        ("task", "Renew passport", "Personal admin task.", 10, None),
        ("task", "Submit expense report", "Reimbursement for last month's travel.", -4, None),
        ("task", "Review PR #482", "Code review for the launch team.", -1, None),
        ("email", "Re: vendor contract renewal", "Reviewing terms for the annual vendor renewal.", -11, "thread-vendor"),
        ("email", "Team lunch this Friday", "RSVP for the team lunch.", -2, None),
        ("event", "Vendor renewal call", "Discuss renewal terms with the vendor.", 4, None),
        ("document", "Vendor Contract Draft", "Draft renewal terms for the annual vendor contract.", -11, None),
        ("note", "Meeting prep — 1:1", "Talking points for the next 1:1.", -3, None),
        ("email", "Re: conference travel approval", "Approved — book travel for the conference.", -13, "thread-travel"),
        ("event", "Conference travel", "Attending the annual industry conference.", 15, None),
        ("task", "Book conference travel", "Flights and hotel for the conference.", -12, None),
        ("email", "Re: hackathon judging criteria", "Sharing the rubric ahead of the demo.", -1, "thread-hackathon"),
        ("note", "Demo talking points", "Key points to hit during the presentation.", 0, None),
    ]
    for i, (kind, title, body, offset, thread) in enumerate(noise_specs, start=1):
        items.append(SeedItem(
            kind=kind, external_id=f"{kind[:3]}-noise-{i:03d}", thread_key=thread,
            title=title, body=body,
            participants=[{"name": "You", "email": "you@praxis.example", "role": "owner"}],
            day_offset=offset, entities=[internal_project] if kind != "note" else [],
        ))

    return items
