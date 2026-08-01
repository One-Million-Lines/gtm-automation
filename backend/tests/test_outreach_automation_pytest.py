from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from db.sqlite_storage import SQLiteStorage
from repositories import RepoRegistry
from services.email_sender import FakeEmailSender, set_default_email_sender
from services.linkedin_sender import FakeLinkedInSender, set_default_linkedin_sender
from services.outreach_automation_service import automate_outreach
from services.outreach_generator import FakeOutreachGenerator, set_default_outreach_generator
from services.outreach_service import generate_outreach_for


ROOT_DIR = Path(__file__).resolve().parent.parent


def build_repos() -> tuple[RepoRegistry, SQLiteStorage, Path]:
    db_path = ROOT_DIR / "data" / f"pytest-{uuid4().hex}.sqlite"
    storage = SQLiteStorage(str(db_path))
    storage.run_script_file(str(ROOT_DIR / "db" / "schema.sql"))
    return RepoRegistry(storage), storage, db_path


def seed_ready_lead(repos: RepoRegistry) -> tuple[int, int]:
    project_id = repos.projects.create({"name": "pytest outreach"})
    icp_id = repos.icps.create({
        "project_id": project_id,
        "name": "SaaS sales",
        "value_proposition": "improve outbound reply rates",
        "outreach_angle": "quick sales workflow note",
        "pain_points": ["manual prospecting"],
    })
    company_id = repos.companies.create({
        "name": "PytestCo",
        "domain": f"pytest-{uuid4().hex}.example",
        "industry": "saas",
        "status": "discovered",
    })
    contact_id = repos.contacts.create({
        "company_id": company_id,
        "first_name": "Taylor",
        "full_name": "Taylor Test",
        "job_title": "VP Sales",
        "email": "taylor@pytest.example",
        "linkedin_url": "https://www.linkedin.com/in/taylor-pytest",
        "status": "new",
    })
    lead_id = repos.lead_candidates.create({
        "project_id": project_id,
        "icp_id": icp_id,
        "company_id": company_id,
        "contact_id": contact_id,
        "lead_status": "ready",
        "ready_for_outreach": 1,
        "priority_tier": "A",
        "final_score": 0.97,
        "scoring_explanation": {
            "fit": {"matched": ["industry", "role"]},
            "intent": {"contributions": [{"signal_type": "hiring_intent", "contribution": 0.9}]},
        },
    })
    return project_id, lead_id


def test_fake_linkedin_sender_is_deterministic() -> None:
    sender = FakeLinkedInSender()
    first = sender.send(
        to_profile_url="https://www.linkedin.com/in/example",
        message="Hi there",
        outreach_message_id=123,
    )
    second = sender.send(
        to_profile_url="https://www.linkedin.com/in/example",
        message="Hi again",
        outreach_message_id=123,
    )
    assert first["ok"] is True
    assert first["status"] == "sent"
    assert first["provider"] == "fake_linkedin"
    assert first["message_id_external"] == "fake-linkedin-123-1"
    assert second["message_id_external"] == "fake-linkedin-123-2"
    assert len(sender.sent_messages) == 2


def test_linkedin_generation_and_multichannel_automation() -> None:
    repos, storage, db_path = build_repos()
    try:
        set_default_outreach_generator(FakeOutreachGenerator())
        set_default_email_sender(FakeEmailSender())
        set_default_linkedin_sender(FakeLinkedInSender())
        project_id, lead_id = seed_ready_lead(repos)

        linkedin_draft = generate_outreach_for(repos, lead_id, channel="linkedin", dry_run=True)
        assert linkedin_draft["ok"] is True
        assert linkedin_draft["subject"] == ""
        assert len(linkedin_draft["body"]) <= 300

        result = automate_outreach(
            repos,
            project_id=project_id,
            channels=["email", "linkedin"],
            limit=10,
            min_tier="B",
        )
        assert result["summary"]["generated"] == 2
        assert result["summary"]["sent"] == 2
        assert result["per_channel"]["email"]["send"]["status_counts"]["sent"] == 1
        assert result["per_channel"]["linkedin"]["send"]["status_counts"]["sent"] == 1

        messages = repos.outreach_messages.storage.fetchall(
            "SELECT id, channel, status FROM outreach_messages WHERE lead_id = ? ORDER BY channel",
            (lead_id,),
        )
        assert {m["channel"] for m in messages} == {"email", "linkedin"}
        assert {m["status"] for m in messages} == {"sent"}
        sends = repos.outreach_sends.storage.fetchall(
            "SELECT os.status, om.channel, os.provider FROM outreach_sends os "
            "JOIN outreach_messages om ON om.id = os.outreach_message_id "
            "WHERE om.lead_id = ? ORDER BY om.channel",
            (lead_id,),
        )
        assert [(s["channel"], s["status"]) for s in sends] == [("email", "sent"), ("linkedin", "sent")]
        assert {s["provider"] for s in sends} == {"fake", "fake_linkedin"}
    finally:
        set_default_outreach_generator(None)
        set_default_email_sender(None)
        set_default_linkedin_sender(None)
        storage.close()
        db_path.unlink(missing_ok=True)
