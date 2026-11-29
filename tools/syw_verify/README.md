# syw_verify (demo stand-in for canon-verify)

An independent ledger verifier. It shares no code with `syw_ledger`, though both use the `cryptography` library. The checker supplies the key they trust.

```bash
python tools/syw_verify/verify.py --ledger ledger/syw-ledger.jsonl --trusted-key-hex <hex> [--checkpoint SEQ:SHA256]
```

Checks: valid JSON, exact fields, contiguous `seq`, the hash chain, the signer equal to the trusted key, the signature, canonical form, no duplicate rows, a trailing newline, and (optionally) a checkpoint row. Exits `0` if valid, `1` if not.

Limits: it doesn't show that any record is true. Without `--checkpoint`, rows at the end can be removed undetected.
