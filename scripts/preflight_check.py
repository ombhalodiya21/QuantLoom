#!/usr/bin/env python3
"""QuantLoom pre-flight production readiness check (SEBI static IP, Fernet key, DB & API health)."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sqlite3
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        values[k.strip()] = v.strip().strip('"').strip("'")
    return values


def _is_valid_fernet_key(raw: str) -> bool:
    if not raw:
        return False
    try:
        from cryptography.fernet import Fernet

        Fernet(raw.encode("utf-8"))
        return True
    except ImportError:
        try:
            return len(base64.urlsafe_b64decode(raw.encode("utf-8"))) == 32
        except Exception:
            return False
    except Exception:
        return False


def _fetch_json(url: str, timeout: float = 5.0) -> dict[str, object]:
    req = urllib.request.Request(url, headers={"User-Agent": "quantloom-preflight/1.0"})
    if "127.0.0.1" in url or "localhost" in url:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="QuantLoom pre-flight production check.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate structure, Fernet format helper, DB write permissions, and config without blocking on live network/env.",
    )
    parser.add_argument(
        "--backend-url",
        default=os.environ.get("QUANTLOOM_BACKEND_URL", "http://127.0.0.1:8000"),
        help="Running QuantLoom backend base URL.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    env_path = repo_root / ".env"
    env_vars = {**_parse_env_file(env_path), **os.environ}
    failures: list[str] = []

    print("=== QuantLoom Pre-Flight Check ===")

    # 1. .env & MASTER_ENCRYPTION_KEY check
    if not env_path.is_file():
        msg = f".env missing at {env_path} (copy .env.example to .env before live deploy)"
        if args.dry_run:
            print(f"[WARN] {msg} [dry-run allowed]")
        else:
            print(f"[FAIL] {msg}")
            failures.append(msg)
    else:
        print(f"[PASS] Found .env at {env_path}")

    master_key = env_vars.get("MASTER_ENCRYPTION_KEY", "")
    if _is_valid_fernet_key(master_key):
        print("[PASS] MASTER_ENCRYPTION_KEY is a valid 32-byte Fernet key.")
    else:
        msg = "MASTER_ENCRYPTION_KEY is unset or invalid Fernet key."
        if args.dry_run:
            print(f"[WARN] {msg} [dry-run allowed]")
        else:
            print(f"[FAIL] {msg}")
            failures.append(msg)

    # 2. Outbound Static IPv4 vs EXPECTED_STATIC_IPV4 (Kotak Neo / SEBI 2026)
    expected_ip = env_vars.get("EXPECTED_STATIC_IPV4", "").strip()
    if args.dry_run and not expected_ip:
        print("[PASS] Outbound static IP check skipped in --dry-run (EXPECTED_STATIC_IPV4 unset).")
    else:
        try:
            ip_data = _fetch_json("https://api.ipify.org?format=json")
            outbound_ip = str(ip_data.get("ip", "")).strip()
            if not outbound_ip:
                raise RuntimeError("Empty IP returned by ipify.")
            if expected_ip and outbound_ip != expected_ip:
                msg = f"Outbound IPv4 ({outbound_ip}) does not match EXPECTED_STATIC_IPV4 ({expected_ip})."
                print(f"[FAIL] {msg}")
                failures.append(msg)
            elif expected_ip:
                print(f"[PASS] Outbound static IPv4 verified: {outbound_ip}")
            else:
                print(f"[WARN] Detected outbound IPv4 {outbound_ip}; set EXPECTED_STATIC_IPV4 to enforce SEBI check.")
        except Exception as exc:
            msg = f"Public IP lookup failed: {exc}"
            if args.dry_run:
                print(f"[WARN] {msg} [dry-run]")
            else:
                print(f"[FAIL] {msg}")
                failures.append(msg)

    # 3. Database directory writeability & SQLite sanity
    db_url = env_vars.get("PAPER_DATABASE_URL", "sqlite+aiosqlite:///./backend/quantloom_paper.db")
    try:
        with tempfile.NamedTemporaryFile(dir=repo_root / "backend", prefix=".preflight_", delete=True):
            pass
        con = sqlite3.connect(":memory:")
        con.execute("SELECT 1").fetchone()
        con.close()
        print(f"[PASS] Database runtime & workspace write check passed ({db_url.split(':', 1)[0]}).")
    except Exception as exc:
        msg = f"Database / filesystem write check failed: {exc}"
        print(f"[FAIL] {msg}")
        failures.append(msg)

    # 4. Backend /health check
    health_url = f"{args.backend_url.rstrip('/')}/health"
    try:
        health_payload = _fetch_json(health_url, timeout=4.0)
        if health_payload.get("status") == "ok":
            print(f"[PASS] Backend /health OK ({health_url})")
        else:
            raise RuntimeError(f"Unexpected health payload: {health_payload}")
    except Exception as exc:
        msg = f"Backend /health unreachable at {health_url}: {exc}"
        if args.dry_run:
            print(f"[WARN] {msg} [dry-run allowed]")
        else:
            print(f"[FAIL] {msg}")
            failures.append(msg)

    # 5. Binance public REST ping
    try:
        _fetch_json("https://api.binance.com/api/v3/ping", timeout=5.0)
        print("[PASS] Binance public spot connectivity OK.")
    except Exception as exc:
        msg = f"Binance public connectivity check failed: {exc}"
        if args.dry_run:
            print(f"[WARN] {msg} [dry-run allowed]")
        else:
            print(f"[FAIL] {msg}")
            failures.append(msg)

    if failures:
        print(f"\nPre-flight failed ({len(failures)} blocker(s)).")
        return 1

    print("\nPre-flight status: GREEN.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
