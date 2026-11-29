"""Independent verifier for SYW demo ledgers. Shares no code with the ledger writer.

Stand-in for canon-verify. The checker names the key they trust; nothing is trusted from the file.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


VERSION = "syw-verify-demo/0.1.0"
ROW_FIELDS = {"ledger_version", "seq", "prev_sha256", "appended_at", "signer", "record", "signature"}
LIMITS = [
    "Checks integrity, order and signer only; says nothing about whether a record is true.",
    "Without --checkpoint, rows at the end can be removed undetected; with it, only rows after the checkpoint can.",
    "Shares no code with the writer, but both rely on the same 'cryptography' library.",
]


def reencode(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def verify(ledger_path, trusted_key_hex, checkpoint=None):
    errors = []
    try:
        key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(trusted_key_hex))
    except ValueError:
        return {"valid": False, "rows_checked": 0, "errors": ["Trusted key is not 32-byte hex"]}
    try:
        raw = Path(ledger_path).read_bytes()
    except OSError as exc:
        return {"valid": False, "rows_checked": 0, "errors": [f"Cannot read ledger: {exc}"]}
    lines = raw.splitlines()
    if not lines:
        errors.append("Ledger is empty")
    if raw and not raw.endswith(b"\n"):
        errors.append("Ledger does not end with a newline (possible truncation)")
    previous = "0" * 64
    seen = set()
    for number, line in enumerate(lines, 1):
        where = f"line {number}"
        try:
            row = json.loads(line)
        except ValueError:
            errors.append(f"{where}: not valid JSON")
            previous = hashlib.sha256(line).hexdigest()
            continue
        if not isinstance(row, dict) or set(row) != ROW_FIELDS:
            errors.append(f"{where}: unexpected fields")
        else:
            if row["seq"] != number:
                errors.append(f"{where}: seq {row['seq']} out of order (deleted, reordered or duplicated row)")
            if row["prev_sha256"] != previous:
                errors.append(f"{where}: chain broken; previous-row hash does not match")
            if row["signer"] != trusted_key_hex:
                errors.append(f"{where}: signed by an untrusted key")
            body = {k: v for k, v in row.items() if k != "signature"}
            try:
                key.verify(bytes.fromhex(row["signature"]), reencode(body).encode("ascii"))
            except (ValueError, TypeError, InvalidSignature):
                errors.append(f"{where}: signature does not verify against the trusted key")
            if reencode(row).encode("ascii") != line:
                errors.append(f"{where}: row is not in canonical form (edited by hand?)")
        digest = hashlib.sha256(line).hexdigest()
        if digest in seen:
            errors.append(f"{where}: duplicate of an earlier row")
        seen.add(digest)
        previous = digest
    if checkpoint:
        try:
            seq_text, want = checkpoint.split(":", 1)
            seq = int(seq_text)
        except ValueError:
            errors.append("Checkpoint must be SEQ:SHA256")
        else:
            if len(lines) < seq:
                errors.append(f"Ledger has {len(lines)} rows but checkpoint is at row {seq} (truncated)")
            elif hashlib.sha256(lines[seq - 1]).hexdigest() != want:
                errors.append(f"Row {seq} does not match the checkpoint hash")
    return {
        "verifier": VERSION,
        "checkpoint": checkpoint,
        "ledger_sha256": hashlib.sha256(raw).hexdigest(),
        "trusted_key_hex": trusted_key_hex,
        "rows_checked": len(lines),
        "valid": not errors,
        "errors": errors,
        "limits": LIMITS,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--trusted-key-hex", required=True)
    parser.add_argument("--checkpoint", help="SEQ:SHA256 of a row you saved earlier")
    args = parser.parse_args(argv)
    result = verify(args.ledger, args.trusted_key_hex.strip(), args.checkpoint)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
