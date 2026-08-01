"""Project-level outreach automation across email and LinkedIn."""
from __future__ import annotations

from collections import Counter
from typing import Any, Optional

from services.outreach_generator import OUTREACH_CHANNELS
from services.outreach_service import approve_message, run_outreach_batch
from services.send_service import DEFAULT_MAX_PER_DAY, send_for_message


def _normalize_channels(channels: Optional[list[str]]) -> list[str]:
    raw = channels or ["email", "linkedin"]
    normalized: list[str] = []
    for c in raw:
        channel = str(c or "").strip().lower()
        if channel not in OUTREACH_CHANNELS:
            raise ValueError(f"unknown_channel:{channel}")
        if channel not in normalized:
            normalized.append(channel)
    return normalized


def automate_outreach(
    repos,
    *,
    project_id: int,
    channels: Optional[list[str]] = None,
    limit: int = 100,
    dry_run: bool = False,
    min_tier: str = "B",
    max_per_day: int = DEFAULT_MAX_PER_DAY,
) -> dict:
    """Generate, approve, and send outreach for ready project leads.

    Uses channel-specific generation and sender implementations. Generated drafts are
    immediately approved because this endpoint is explicitly an automation entrypoint.
    """
    selected_channels = _normalize_channels(channels)
    per_channel: dict[str, dict[str, Any]] = {}
    totals = Counter()

    for channel in selected_channels:
        generation = run_outreach_batch(
            repos,
            project_id=int(project_id),
            min_tier=min_tier,
            only_missing=True,
            limit=int(limit),
            dry_run=dry_run,
            channel=channel,
            ready_only=True,
        )
        generated_items = generation.get("items") or []
        approved = 0
        send_items: list[dict] = []
        status_counts: Counter[str] = Counter()

        if dry_run:
            for item in generated_items:
                status_counts["dry_run"] += 1
                send_items.append({**item, "ok": True, "status": "dry_run", "channel": channel})
        else:
            for item in generated_items:
                mid = item.get("message_id")
                if not mid:
                    status_counts["failed"] += 1
                    send_items.append({**item, "ok": False, "error": "missing_message_id", "channel": channel})
                    continue
                approval = approve_message(repos, int(mid))
                if approval.get("ok"):
                    approved += 1
                else:
                    status_counts["failed"] += 1
                    send_items.append({**item, "ok": False, "error": approval.get("error"), "channel": channel})
                    continue
                sent = send_for_message(
                    repos,
                    int(mid),
                    max_per_day=int(max_per_day),
                    enforce_quota=True,
                )
                status_counts[str(sent.get("status") or sent.get("error") or "failed")] += 1
                send_items.append(sent)

        per_channel[channel] = {
            "generation": generation,
            "approved": approved,
            "send": {
                "attempted": len(send_items),
                "status_counts": dict(status_counts),
                "items": send_items,
            },
        }
        totals["scanned"] += int(generation.get("scanned") or 0)
        totals["generated"] += int(generation.get("generated") or 0)
        totals["persisted"] += int(generation.get("persisted") or 0)
        totals["approved"] += approved
        totals["attempted"] += len(send_items)
        for status, count in status_counts.items():
            totals[status] += count

    return {
        "project_id": int(project_id),
        "channels": selected_channels,
        "limit": int(limit),
        "min_tier": min_tier.upper(),
        "max_per_day": int(max_per_day),
        "dry_run": dry_run,
        "summary": dict(totals),
        "per_channel": per_channel,
    }
