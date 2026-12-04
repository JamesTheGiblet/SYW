# SYW demo ledger

Append-only, hash-chained, Ed25519-signed use records. Written by [syw_ledger](../tools/syw_ledger/ledger.py), checked by the independent [syw_verify](../tools/syw_verify/verify.py). These are demo stand-ins for ChronoSCRIBE and canon-verify.

| Row | use_id | Decision |
|---|---|---|
| 1 | syw-use-2026-11-29-0001 | returned |
| 2 | syw-use-2026-11-29-0002 (corrects 0001) | returned |
| 3 | syw-use-2026-12-04-0001 (build session, AI used to build) | approved |
| 4 | syw-use-2026-12-04-0002 (inspection sign-off: SYW-IR-0001 and SYW-IR-0002) | approved |
| 5 | syw-use-2026-12-04-0003 (James Gilbert confirms rows 1 and 2) | returned |
| 6 | syw-use-2026-12-04-0004 (build session: spec v1.1.1) | approved |
| 7 | syw-use-2026-12-04-0005 (build session: spec v1.1.2) | approved |
| 8 | syw-use-2026-12-04-0006 (build session: v1.0 fields enforced, spec v1.1.3; first row written by ledger 0.2.0) | approved |
| 9 | syw-use-2026-12-04-0007 (inspection sign-off: SYW-IR-0003) | approved |

**Verify it yourself (ideally on a fresh clone):**

```bash
python tools/syw_verify/verify.py --ledger ledger/syw-ledger.jsonl \
  --trusted-key-hex $(cat ledger/ledger-demo-public-key.txt) \
  --checkpoint $(cat ledger/CHECKPOINT)
```

- **Trusted key:** `ledger-demo-public-key.txt`. It's a demo key generated on 2026-11-29. The private key is kept locally in `.keys/` and is never committed. It is **not** a verified human identity.
- **Checkpoint:** `CHECKPOINT` holds the seq and hash of the last row at the time of writing. Without it, rows at the end could be removed undetected (SYW section 13). Keep your own copy somewhere else.
- Never edit rows. A correction is a new row.
