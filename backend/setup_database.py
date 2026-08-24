"""Initialize the database from the consolidated schema (db/schema.sql).

Single-shot installer — there are no incremental migrations.
    python setup_database.py

If RECONCILE_THREADS=1 is set, rebuilds conversation threads for every
existing project after the schema is applied.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT_DIR = str(Path(__file__).parent)
sys.path.append(ROOT_DIR)

from auth import hash_password
from data.demo_seed import DEMO_COMPANIES, DEMO_CONTACTS, DEMO_ICPS, DEMO_PROJECT
from repositories.registry import RepoRegistry
from vtutils.confparser import env_config, parse_config
from vtutils.vtlogger import initLog
from db.sqlite_storage import SQLiteStorage

vtlog = initLog("setup_database")


DEMO_EMAIL = "demo@gtm-demo.io"
DEMO_PASSWORD = "demo"


def apply_migrations(storage: SQLiteStorage, migrations_dir: Path | None = None) -> None:
    return None


def apply_schema(storage: SQLiteStorage, schema_file: Path) -> None:
    sql = "\n".join(
        line for line in schema_file.read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("--")
    )
    for statement in [s.strip() for s in sql.split(";") if s.strip()]:
        try:
            storage.execute(statement)
        except Exception as exc:
            if "duplicate column name" in str(exc).lower():
                continue
            raise


def seed_demo_data(storage: SQLiteStorage, repos: RepoRegistry) -> None:
    existing_demo = repos.users.get_by_email(DEMO_EMAIL)
    if existing_demo:
        demo_user_id = int(existing_demo["id"])
        existing_membership = repos.project_members.find_one({"user_id": demo_user_id})
        if existing_membership:
            vtlog.info("demo_seed_skip", reason="demo_user_exists")
            return
    else:
        demo_user_id = repos.users.create({
        "email": DEMO_EMAIL,
        "password_hash": hash_password(DEMO_PASSWORD),
        "full_name": "Demo User",
        "role": "demo",
        "is_active": 1,
    })

    existing_project = repos.projects.find_one({"name": DEMO_PROJECT["name"]})
    project_id = int(existing_project["id"]) if existing_project else repos.projects.create(DEMO_PROJECT)
    repos.project_members.create({
        "project_id": project_id,
        "user_id": demo_user_id,
        "role": "viewer",
    })

    icp_ids = [repos.icps.create({**item, "project_id": project_id}) for item in DEMO_ICPS]

    company_ids_by_domain: dict[str, int] = {}
    for company in DEMO_COMPANIES:
        company_id = repos.companies.upsert_by_domain(company)
        company_ids_by_domain[company["domain"]] = company_id

    contact_ids: list[int] = []
    for contact in DEMO_CONTACTS:
        full_name = contact["full_name"]
        parts = full_name.split(" ", 1)
        company_id = company_ids_by_domain[contact["company_domain"]]
        payload = {
            "company_id": company_id,
            "first_name": parts[0],
            "last_name": parts[1] if len(parts) > 1 else None,
            "full_name": full_name,
            "job_title": contact["title"],
            "normalized_role": contact["title"],
            "email": contact["email"],
            "linkedin_url": contact.get("linkedin_url"),
            "status": contact["status"],
            "country": next((c["country"] for c in DEMO_COMPANIES if c["domain"] == contact["company_domain"]), None),
        }
        contact_ids.append(repos.contacts.upsert_by_email(payload))

    lead_specs = [
        (icp_ids[0], 'acmecorp.demo', 'sarah@acmecorp.demo', 'qualified', 'A', 0.92, 0.81, 0.89),
        (icp_ids[0], 'techscale.demo', 'james@techscale.demo', 'ready', 'A', 0.9, 0.78, 0.86),
        (icp_ids[1], 'revflow.demo', 'lisa@revflow.demo', 'contacted', 'A', 0.95, 0.74, 0.88),
        (icp_ids[2], 'growthos.demo', 'tom@growthos.demo', 'qualified', 'B', 0.84, 0.65, 0.78),
        (icp_ids[0], 'datapulse.demo', 'maria@datapulse.demo', 'ready', 'A', 0.87, 0.72, 0.82),
        (icp_ids[1], 'nexussw.demo', 'kevin@nexussw.demo', 'contacted', 'A', 0.93, 0.8, 0.9),
        (icp_ids[2], 'pipelineai.demo', 'david@pipelineai.demo', 'qualified', 'B', 0.8, 0.69, 0.76),
        (icp_ids[2], 'opsgrid.demo', 'marcus@opsgrid.demo', 'ready', 'B', 0.82, 0.7, 0.79),
    ]

    contact_by_email = {c['email']: c for c in repos.contacts.find({}) if c.get('email')}
    lead_ids: list[int] = []
    for idx, (icp_id, domain, email, status, tier, fit, signal, final) in enumerate(lead_specs, start=1):
        company_id = company_ids_by_domain[domain]
        contact = contact_by_email[email]
        lead_id = repos.lead_candidates.create({
            "project_id": project_id,
            "icp_id": icp_id,
            "company_id": company_id,
            "contact_id": contact["id"],
            "lead_status": status,
            "icp_fit_score": fit,
            "signal_score": signal,
            "persona_fit_score": round((fit + signal) / 2, 2),
            "data_quality_score": 0.91,
            "freshness_score": 0.88,
            "final_score": final,
            "qualification_summary": f"Demo lead #{idx} matched the seeded ICP and enrichment signals.",
            "ready_for_outreach": 1 if status in {"ready", "contacted"} else 0,
            "priority_tier": tier,
            "scored_at": "2026-08-20T10:00:00Z",
            "scoring_explanation": "Strong ICP match with demo engagement indicators.",
        })
        lead_ids.append(lead_id)

    message_specs = [
        (lead_ids[0], 'email', 'Cut reporting time at Acme', 'Hi Sarah, teams like Acme use GTM Automation to cut manual reporting and shorten sales cycles.', 'approved'),
        (lead_ids[1], 'email', 'A RevOps workflow for TechScale', 'Hi James, I put together a workflow showing how TechScale could automate scoring and reporting.', 'approved'),
        (lead_ids[2], 'email', 'Revenue visibility for RevFlow', 'Hi Lisa, GTM Automation centralizes revenue signals for CRO teams.', 'sent'),
        (lead_ids[4], 'linkedin', None, 'Maria, sharing a quick note on improving lead scoring accuracy across DataPulse outreach.', 'draft'),
        (lead_ids[7], 'email', 'OpsGrid demo sequence', 'Hi Marcus, here is a sample outbound sequence tuned for RevOps teams.', 'approved'),
    ]
    message_ids = []
    for i, (lead_id, channel, subject, body, status) in enumerate(message_specs, start=1):
        message_ids.append(repos.outreach_messages.create({
            "lead_id": lead_id,
            "channel": channel,
            "subject": subject,
            "body": body,
            "status": status,
            "model": "demo-seed",
            "prompt": "demo",
            "prompt_tokens": 120,
            "completion_tokens": 90,
            "context": {"seed": True},
            "raw_response": {"seed": True, "index": i},
            "generated_at": f"2026-08-2{i}T09:00:00Z",
            "approved_at": f"2026-08-2{i}T09:10:00Z" if status in {"approved", "sent"} else None,
            "sent_at": f"2026-08-2{i}T09:30:00Z" if status == "sent" else None,
        }))

    send_specs = [
        (message_ids[0], 'fake', 'demo-send-1', 'sent', None),
        (message_ids[1], 'fake', 'demo-send-2', 'sent', None),
        (message_ids[2], 'fake', 'demo-send-3', 'sent', None),
        (message_ids[4], 'fake', 'demo-send-4', 'bounced', 'Mailbox unavailable'),
        (message_ids[1], 'fake', 'demo-send-5', 'sent', None),
    ]
    send_ids = []
    for i, (message_id, provider, ext_id, status, error) in enumerate(send_specs, start=1):
        send_ids.append(repos.outreach_sends.create({
            "outreach_message_id": message_id,
            "provider": provider,
            "message_id_external": ext_id,
            "status": status,
            "attempted_at": f"2026-08-2{i}T11:00:00Z",
            "sent_at": f"2026-08-2{i}T11:01:00Z" if status == 'sent' else None,
            "error_message": error,
            "raw_response": {"seed": True, "status": status},
        }))

    reply_specs = [
        (message_ids[0], send_ids[0], 'positive', 'Interested — can you share pricing?'),
        (message_ids[1], send_ids[1], 'neutral', 'Thanks, will review with my team next week.'),
        (message_ids[2], send_ids[2], 'negative', 'Not a priority for us this quarter.'),
    ]
    for i, (message_id, send_id, intent, body) in enumerate(reply_specs, start=1):
        repos.outreach_replies.create({
            "outreach_message_id": message_id,
            "outreach_send_id": send_id,
            "provider": 'fake',
            "message_id_external": f'demo-reply-{i}',
            "in_reply_to": f'demo-send-{i}',
            "from_email": DEMO_CONTACTS[i-1]['email'],
            "from_name": DEMO_CONTACTS[i-1]['full_name'],
            "subject": 'Re: Demo outreach',
            "body": body,
            "intent": intent,
            "confidence": 0.94,
            "classifier": 'demo-seed',
            "raw_response": {"seed": True, "intent": intent},
            "received_at": f'2026-08-2{i}T13:00:00Z',
        })

    for i, run_type in enumerate(['full_pipeline', 'draft_generation'], start=1):
        run_id = repos.pipeline_runs.create({
            "project_id": project_id,
            "icp_id": icp_ids[i - 1],
            "run_type": run_type,
            "status": 'completed',
            "started_at": f'2026-08-1{i}T08:00:00Z',
            "finished_at": f'2026-08-1{i}T08:10:00Z',
            "total_processed": 12 + i,
            "total_created": 6 + i,
            "total_failed": 0,
            "config": {"seed": True, "run": run_type},
        })
        repos.pipeline_run_steps.create({
            "pipeline_run_id": run_id,
            "module_name": run_type,
            "status": 'completed',
            "started_at": f'2026-08-1{i}T08:00:00Z',
            "finished_at": f'2026-08-1{i}T08:10:00Z',
            "input_count": 10,
            "output_count": 8,
            "failed_count": 0,
            "result_data": {"seed": True},
        })
        repos.module_logs.create({
            "pipeline_run_id": run_id,
            "module_name": run_type,
            "level": 'info',
            "message": f'{run_type} completed for demo project',
            "context": {"seed": True},
        })

    vtlog.info("demo_seed_done", project_id=project_id, user_id=demo_user_id)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Apply schema and seed GTM Automation database")
    parser.add_argument("--seed-demo", action="store_true", help="seed demo user and sample data")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = env_config(f"{ROOT_DIR}/.env")
    configuration = parse_config("all.ini", config)
    db_path = configuration["sqlite"]["path"]
    if not Path(db_path).is_absolute():
        db_path = str(Path(ROOT_DIR) / db_path)

    vtlog.info("setup_db_start", db_path=db_path)
    storage = SQLiteStorage(db_path)

    schema_file = Path(ROOT_DIR) / "db" / "schema.sql"
    apply_schema(storage, schema_file)
    vtlog.info("schema_applied", file=str(schema_file))

    version = storage.get_one("schema_meta", {"key": "version"})
    vtlog.info("setup_db_done", version=version["value"] if version else None)

    seed_demo = args.seed_demo or os.environ.get("DEMO_USER_ENABLED", "true").lower() in ("1", "true", "yes")
    if seed_demo:
        repos = RepoRegistry(storage)
        seed_demo_data(storage, repos)

    if os.environ.get("RECONCILE_THREADS") == "1":
        vtlog.info("reconcile_threads_start")
        repos = RepoRegistry(storage)
        from services.conversation_service import rebuild_threads
        projects = repos.projects.find({}, order_by="id ASC", limit=10000)
        total = {"created": 0, "updated": 0, "skipped": 0}
        for project in projects:
            pid = int(project["id"])
            result = rebuild_threads(repos, project_id=pid)
            for k in total:
                total[k] += result.get(k, 0)
            vtlog.info("reconcile_threads_project", project_id=pid, **result)
        vtlog.info("reconcile_threads_done", **total)

    storage.close()


if __name__ == "__main__":
    main()
