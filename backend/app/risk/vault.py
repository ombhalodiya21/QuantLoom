from __future__ import annotations

import base64
import hashlib
import json
import logging
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from .models import EncryptedBrokerCredential

logger = logging.getLogger(__name__)


def _normalize_fernet_key(raw_key: str) -> bytes:
    cleaned = raw_key.strip()
    if not cleaned:
        logger.warning(
            "MASTER_ENCRYPTION_KEY is unset; generating ephemeral Fernet key for current process."
        )
        return Fernet.generate_key()
    try:
        Fernet(cleaned.encode("utf-8"))
        return cleaned.encode("utf-8")
    except Exception:
        digest = hashlib.sha256(cleaned.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest)


def mask_secret(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        return ""
    if len(stripped) <= 4:
        return "••••"
    return f"••••{stripped[-4:]}"


class CredentialSummary(BaseModel):
    broker_id: str
    environment: str
    configured: bool
    api_key_masked: str
    whitelisted_static_ip: str | None = None
    updated_at: str


class FernetCredentialVault:
    """Encrypts and persists broker API keys, TOTP secrets, and MPINs using Fernet."""

    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        master_key: str = "",
    ) -> None:
        self.session_factory = session_factory
        self._fernet = Fernet(_normalize_fernet_key(master_key))

    def encrypt_dict(self, payload: dict[str, Any]) -> str:
        raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        return self._fernet.encrypt(raw).decode("utf-8")

    def decrypt_dict(self, ciphertext: str) -> dict[str, Any]:
        try:
            plaintext = self._fernet.decrypt(ciphertext.encode("utf-8"))
        except InvalidToken as exc:
            raise ValueError(
                "Unable to decrypt stored broker credentials with current MASTER_ENCRYPTION_KEY."
            ) from exc
        parsed = json.loads(plaintext.decode("utf-8"))
        return parsed if isinstance(parsed, dict) else {}

    async def save_credential(
        self,
        *,
        broker_id: str,
        environment: str,
        secrets_payload: dict[str, str],
        whitelisted_static_ip: str | None = None,
    ) -> CredentialSummary:
        clean_id = broker_id.strip().lower()
        primary_key = (
            secrets_payload.get("api_key")
            or secrets_payload.get("consumer_key")
            or secrets_payload.get("access_token")
            or ""
        )
        masked = mask_secret(primary_key)
        ciphertext = self.encrypt_dict(secrets_payload)

        async with self.session_factory() as session:
            row = await session.get(EncryptedBrokerCredential, clean_id)
            if row is None:
                row = EncryptedBrokerCredential(
                    broker_id=clean_id,
                    environment=environment,
                    encrypted_payload=ciphertext,
                    api_key_masked=masked,
                    whitelisted_static_ip=whitelisted_static_ip,
                )
                session.add(row)
            else:
                row.environment = environment
                row.encrypted_payload = ciphertext
                row.api_key_masked = masked
                row.whitelisted_static_ip = whitelisted_static_ip
            await session.commit()
            await session.refresh(row)

            return CredentialSummary(
                broker_id=row.broker_id,
                environment=row.environment,
                configured=True,
                api_key_masked=row.api_key_masked,
                whitelisted_static_ip=row.whitelisted_static_ip,
                updated_at=row.updated_at.isoformat(),
            )

    async def list_summaries(self) -> list[CredentialSummary]:
        async with self.session_factory() as session:
            rows = (await session.scalars(select(EncryptedBrokerCredential))).all()
            return [
                CredentialSummary(
                    broker_id=row.broker_id,
                    environment=row.environment,
                    configured=bool(row.encrypted_payload),
                    api_key_masked=row.api_key_masked,
                    whitelisted_static_ip=row.whitelisted_static_ip,
                    updated_at=row.updated_at.isoformat(),
                )
                for row in rows
            ]

    async def get_decrypted_secrets(
        self, broker_id: str
    ) -> tuple[dict[str, str], str, str | None] | None:
        """Internal-only decryption helper; never return these values in API responses."""
        async with self.session_factory() as session:
            row = await session.get(EncryptedBrokerCredential, broker_id.strip().lower())
            if row is None:
                return None
            decoded = self.decrypt_dict(row.encrypted_payload)
            clean_map = {str(k): str(v) for k, v in decoded.items()}
            return clean_map, row.environment, row.whitelisted_static_ip
