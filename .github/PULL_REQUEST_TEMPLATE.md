## Summary
<!-- Concise description of the change and rationale -->

## Related Issue
<!-- Closes #123 -->

## Verification Checklist
- [ ] **No Secrets Committed:** Confirmed zero `.env`, `*.db`, API keys, secrets, TOTP keys, or MPINs are included.
- [ ] **RiskManager Compliance (Broker / Execution PRs):** Every live broker order path passes through `RiskManager.validate_live_order(...)`, respects Emergency Kill Switch, and preserves `Decimal` ledger math.
- [ ] **Frontend Checks:** Ran `npm run type-check`, `npm run lint`, `npm run build`, and Playwright E2E smoke suite cleanly.
- [ ] **Backend Checks:** Ran `ruff check .`, `pytest -v`, and `python scripts/preflight_check.py --dry-run`.
- [ ] **Legal / License Notice:** Any new open-source dependencies or brand references comply with MIT / Apache-2.0 notices (`THIRD_PARTY_NOTICES.md`).
