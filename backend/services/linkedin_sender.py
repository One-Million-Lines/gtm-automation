"""Pluggable LinkedIn sender.

Keyless by default via FakeLinkedInSender; real providers are env-gated.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Optional, Protocol


class LinkedInSender(Protocol):
    name: str

    def send(
        self,
        *,
        to_profile_url: str,
        message: str,
        outreach_message_id: Optional[int] = None,
    ) -> dict:
        """Return {ok, provider, message_id_external, status, error?, raw_response}."""
        ...


@dataclass
class FakeLinkedInSender:
    name: str = "fake_linkedin"
    counter: int = 0
    sent_messages: list[dict] = field(default_factory=list)
    fail_on: tuple[str, ...] = ()

    def send(
        self,
        *,
        to_profile_url: str,
        message: str,
        outreach_message_id: Optional[int] = None,
    ) -> dict:
        self.counter += 1
        external_id = f"fake-linkedin-{outreach_message_id}-{self.counter}"
        record = {
            "to_profile_url": to_profile_url,
            "message": message,
            "outreach_message_id": outreach_message_id,
            "message_id_external": external_id,
        }
        self.sent_messages.append(record)
        if to_profile_url in self.fail_on:
            return {
                "ok": False,
                "provider": self.name,
                "message_id_external": external_id,
                "status": "failed",
                "error": "fake_linkedin_failure",
                "raw_response": {"fake": True, **record},
            }
        return {
            "ok": True,
            "provider": self.name,
            "message_id_external": external_id,
            "status": "sent",
            "raw_response": {"fake": True, **record},
        }


@dataclass
class UnipileLinkedInSender:
    """Unipile LinkedIn adapter.

    Requires LINKEDIN_UNIPILE_API_KEY and LINKEDIN_UNIPILE_ACCOUNT_ID.
    Optional LINKEDIN_UNIPILE_BASE_URL defaults to https://api1.unipile.com:13111/api/v1.
    """
    name: str = "unipile"
    api_key: Optional[str] = None
    account_id: Optional[str] = None
    base_url: Optional[str] = None

    def __post_init__(self) -> None:
        self.api_key = self.api_key or os.environ.get("LINKEDIN_UNIPILE_API_KEY")
        self.account_id = self.account_id or os.environ.get("LINKEDIN_UNIPILE_ACCOUNT_ID")
        self.base_url = (
            self.base_url
            or os.environ.get("LINKEDIN_UNIPILE_BASE_URL")
            or "https://api1.unipile.com:13111/api/v1"
        ).rstrip("/")

    def send(
        self,
        *,
        to_profile_url: str,
        message: str,
        outreach_message_id: Optional[int] = None,
    ) -> dict:
        if not self.api_key or not self.account_id:
            return {
                "ok": False,
                "provider": self.name,
                "message_id_external": None,
                "status": "failed",
                "error": "not_configured",
                "raw_response": {"account_id": bool(self.account_id)},
            }
        try:
            import httpx
        except Exception as exc:  # pragma: no cover - dependency missing
            return {
                "ok": False,
                "provider": self.name,
                "message_id_external": None,
                "status": "failed",
                "error": f"httpx_unavailable: {exc}",
                "raw_response": {},
            }

        payload = {
            "account_id": self.account_id,
            "text": message or "",
            "linkedin_profile_url": to_profile_url,
        }
        try:
            r = httpx.post(
                f"{self.base_url}/chats",
                headers={"X-API-KEY": self.api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=20.0,
            )
            data: dict = {}
            try:
                data = r.json()
            except Exception:
                data = {"body": r.text[:500]}
            ext = str(data.get("id") or data.get("message_id") or f"unipile-{outreach_message_id}")
            if 200 <= r.status_code < 300:
                return {
                    "ok": True,
                    "provider": self.name,
                    "message_id_external": ext,
                    "status": "sent",
                    "raw_response": data,
                }
            return {
                "ok": False,
                "provider": self.name,
                "message_id_external": ext,
                "status": "failed",
                "error": data.get("message") or f"http_{r.status_code}",
                "raw_response": data,
            }
        except Exception as exc:
            return {
                "ok": False,
                "provider": self.name,
                "message_id_external": None,
                "status": "failed",
                "error": str(exc),
                "raw_response": {},
            }


def build_linkedin_sender_from_env() -> LinkedInSender:
    provider = (os.environ.get("LINKEDIN_PROVIDER") or "fake").strip().lower()
    if provider == "unipile":
        return UnipileLinkedInSender()
    return FakeLinkedInSender()


_default_linkedin_sender: LinkedInSender = FakeLinkedInSender()


def get_default_linkedin_sender() -> LinkedInSender:
    return _default_linkedin_sender


def set_default_linkedin_sender(sender: Optional[LinkedInSender]) -> None:
    global _default_linkedin_sender
    _default_linkedin_sender = sender if sender is not None else FakeLinkedInSender()


def send_linkedin(
    *,
    to_profile_url: str,
    message: str,
    outreach_message_id: Optional[int] = None,
    sender: Optional[LinkedInSender] = None,
) -> dict:
    return (sender or _default_linkedin_sender).send(
        to_profile_url=to_profile_url,
        message=message,
        outreach_message_id=outreach_message_id,
    )
