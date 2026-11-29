"""Demonstration append-only SYW ledger: hash-chained, Ed25519-signed JSON lines.

Stand-in for ChronoSCRIBE. Rows are only ever appended; nothing here edits or removes one.
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


VERSION = "syw-ledger-demo/0.1.0"
GENESIS = "0" * 64
PLACEHOLDERS = ("MUST-RUN", "COMPUTE-ON-FREEZE")


class LedgerError(ValueError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def contains_placeholder(value):
    if isinstance(value, str):
        return any(p in value for p in PLACEHOLDERS)
    if isinstance(value, dict):
        return any(contains_placeholder(k) or contains_placeholder(v) for k, v in value.items())
    if isinstance(value, list):
        return any(contains_placeholder(v) for v in value)
    return False


def load_key(path):
    try:
        key = serialization.load_pem_private_key(Path(path).read_bytes(), password=None)
    except (OSError, ValueError, TypeError) as exc:
        raise LedgerError(f"Cannot load signing key {path}: {exc}") from exc
    if not isinstance(key, Ed25519PrivateKey):
        raise LedgerError("Signing key must be Ed25519")
    return key


def public_hex(key):
    return key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def keygen(out):
    out = Path(out)
    if out.exists():
        raise LedgerError(f"{out} exists; refusing to overwrite a key")
    key = Ed25519PrivateKey.generate()
    out.write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))
    return public_hex(key)


def last_row(ledger):
    if not ledger.exists():
        return 0, GENESIS
    lines = ledger.read_bytes().splitlines()
    if not lines:
        return 0, GENESIS
    last = lines[-1]
    try:
        seq = json.loads(last)["seq"]
    except (ValueError, KeyError, TypeError) as exc:
        raise LedgerError(f"Last ledger row is unreadable: {exc}") from exc
    return seq, hashlib.sha256(last).hexdigest()


def append(ledger, key_path, record):
    if not isinstance(record, dict) or not record:
        raise LedgerError("Record must be a non-empty JSON object")
    if contains_placeholder(record):
        raise LedgerError("Record contains a placeholder; P4 forbids writing it")
    key = load_key(key_path)
    ledger = Path(ledger)
    seq, prev = last_row(ledger)
    row = {
        "ledger_version": VERSION,
        "seq": seq + 1,
        "prev_sha256": prev,
        "appended_at": datetime.now(timezone.utc).isoformat(),
        "signer": public_hex(key),
        "record": record,
    }
    row["signature"] = key.sign(canonical(row).encode("ascii")).hex()
    with ledger.open("ab") as handle:
        handle.write(canonical(row).encode("ascii") + b"\n")
    return {"appended": True, "seq": row["seq"], "signer": row["signer"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    gen = commands.add_parser("keygen")
    gen.add_argument("--out", required=True, type=Path)
    add = commands.add_parser("append")
    add.add_argument("--ledger", required=True, type=Path)
    add.add_argument("--key", required=True, type=Path)
    add.add_argument("--record", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "keygen":
            result = {"public_key_hex": keygen(args.out)}
        else:
            try:
                record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError) as exc:
                raise LedgerError(f"Cannot read record: {exc}") from exc
            result = append(args.ledger, args.key, record)
    except LedgerError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
