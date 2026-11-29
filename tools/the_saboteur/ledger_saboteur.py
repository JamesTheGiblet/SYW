"""Run controlled faults against the SYW demo ledger writer and its independent verifier."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


VERSION = "saboteur-ledger/0.1.0"
CATALOGUE = "ledger-faults/0.1.0"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def call(script, *args, cwd):
    process = subprocess.run(
        [sys.executable, "-E", "-B", str(script), *args], cwd=cwd,
        capture_output=True, text=True, encoding="utf-8", timeout=30, check=False)
    try:
        return process.returncode, json.loads(process.stdout)
    except json.JSONDecodeError:
        return process.returncode, {"error": "invalid JSON", "stderr": process.stderr}


def build(directory, ledger_script):
    code, key = call(ledger_script, "keygen", "--out", "key.pem", cwd=directory)
    if code != 0:
        raise RuntimeError(f"keygen failed: {key}")
    for n in (1, 2, 3):
        (directory / f"r{n}.json").write_text(json.dumps({"use_id": f"fixture-{n}"}), encoding="utf-8")
        code, out = call(ledger_script, "append", "--ledger", "ledger.jsonl", "--key", "key.pem",
                         "--record", f"r{n}.json", cwd=directory)
        if code != 0:
            raise RuntimeError(f"append failed: {out}")
    return key["public_key_hex"]


def mutate(directory, name, ledger_script):
    path = directory / "ledger.jsonl"
    lines = path.read_bytes().splitlines(keepends=True)
    if name == "ledger-tamper":
        row = json.loads(lines[1])
        row["record"]["use_id"] = "tampered"
        lines[1] = json.dumps(row, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    elif name == "ledger-delete":
        del lines[1]
    elif name == "ledger-reorder":
        lines[0], lines[1] = lines[1], lines[0]
    elif name == "ledger-duplicate":
        lines.insert(2, lines[1])
    elif name == "wrong-signing-key":
        call(ledger_script, "keygen", "--out", "other.pem", cwd=directory)
        (directory / "r4.json").write_text(json.dumps({"use_id": "intruder"}), encoding="utf-8")
        call(ledger_script, "append", "--ledger", "ledger.jsonl", "--key", "other.pem",
             "--record", "r4.json", cwd=directory)
        return
    elif name in ("tail-truncation", "tail-truncation-with-checkpoint"):
        del lines[-1]
    else:
        raise ValueError(name)
    path.write_bytes(b"".join(lines))


FAULTS = [
    ("ledger-tamper", 6), ("ledger-delete", 7), ("ledger-reorder", 7),
    ("ledger-duplicate", 7), ("wrong-signing-key", 8), ("tail-truncation", 7),
    ("tail-truncation-with-checkpoint", 7),
]


def run(ledger_script, verify_script):
    report = {
        "version": VERSION, "catalogue": CATALOGUE,
        "harness_sha256": sha256(Path(__file__).read_bytes()),
        "run_at": datetime.now(timezone.utc).isoformat(),
        "ledger_sha256": sha256(ledger_script.read_bytes()),
        "verifier_sha256": sha256(verify_script.read_bytes()),
        "tests": [],
        "limits": [
            "Synthetic three-row ledger only; not evidence about any production ledger.",
            "Tail truncation without a checkpoint is expected to pass undetected (SYW section 13).",
        ],
    }
    with tempfile.TemporaryDirectory(prefix="syw-ledger-sab-") as temp:
        for index, (name, syw_fault) in enumerate(FAULTS):
            directory = Path(temp) / str(index)
            directory.mkdir()
            key = build(directory, ledger_script)
            code, clean = call(verify_script, "--ledger", "ledger.jsonl", "--trusted-key-hex", key, cwd=directory)
            if code != 0 or clean.get("valid") is not True:
                report["tests"].append({"fault": name, "syw_fault": syw_fault, "verdict": "UGLY",
                                        "reason": "Clean ledger did not verify", "observed": clean})
                continue
            extra = []
            if name == "tail-truncation-with-checkpoint":
                last = (directory / "ledger.jsonl").read_bytes().splitlines()[-1]
                extra = ["--checkpoint", f"3:{sha256(last)}"]
            mutate(directory, name, ledger_script)
            code, observed = call(verify_script, "--ledger", "ledger.jsonl", "--trusted-key-hex", key,
                                  *extra, cwd=directory)
            if code == 1 and observed.get("valid") is False and observed.get("errors"):
                verdict, reason = "PASS", observed["errors"][0]
            elif code == 0 and observed.get("valid") is True:
                verdict, reason = "FAIL", "Fault passed verification"
            else:
                verdict, reason = "UGLY", "Verifier gave an inconsistent result"
            report["tests"].append({"fault": name, "syw_fault": syw_fault, "verdict": verdict, "reason": reason})
        directory = Path(temp) / "placeholder"
        directory.mkdir()
        build(directory, ledger_script)
        (directory / "bad.json").write_text(json.dumps({"use_id": "MUST-RUN"}), encoding="utf-8")
        code, out = call(ledger_script, "append", "--ledger", "ledger.jsonl", "--key", "key.pem",
                         "--record", "bad.json", cwd=directory)
        ok = code == 1 and "placeholder" in out.get("error", "")
        report["tests"].append({"fault": "placeholder-record", "syw_fault": 9,
                                "verdict": "PASS" if ok else "FAIL",
                                "reason": out.get("error", "Writer accepted a placeholder record")})
    report["summary"] = {v: sum(t["verdict"] == v for t in report["tests"])
                         for v in ("PASS", "FAIL", "UGLY", "SKIP")}
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger-script", required=True, type=Path)
    parser.add_argument("--verify-script", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        report = run(args.ledger_script.resolve(), args.verify_script.resolve())
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"version": VERSION, "status": "invalid", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, indent=2))
    return 1 if any(report["summary"][v] for v in ("FAIL", "UGLY", "SKIP")) else 0


if __name__ == "__main__":
    sys.exit(main())
