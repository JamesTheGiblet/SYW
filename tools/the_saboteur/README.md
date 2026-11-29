# The Saboteur: Keystone fault harness

This experimental CLI tests the standalone [Keystone quotation gate](../keystone_gate/README.md) against a small fault catalogue. It is a first slice of the [Saboteur MVP requirements](../SABOTEUR_MVP_REQUIREMENTS.md), not a complete SYW testing regime.

## Run

From the SYW root:

```powershell
python tools\the_saboteur\saboteur.py --target tools\keystone_gate\keystone.py
python -m unittest discover -s tools\the_saboteur -p test_saboteur.py -v
```

The target is required and must be a **trusted, standalone Keystone-compatible Python script**. The harness copies its bytes to a temporary directory, creates synthetic inputs, checks a clean baseline for each test, applies one conceptual fault, and runs the copied script. It compares the original target's hash before and after the run. The temporary directory is **not a security sandbox**: target code runs with your permissions. Never run untrusted code or point it at production keys or evidence.

Results are JSON on stdout. A `PASS` means the expected block and diagnostic occurred; `FAIL` means the fault passed; `UGLY` means the test or response was inconclusive; `SKIP` means no applicable test interface is available. Exit code `0` means all catalogue entries passed, `1` means at least one failure, inconclusive result or skip, and `2` means an invalid run or the original target changed. Argument errors also exit `2`.

The report includes the target and harness hashes, fixture policy hash, gate version, catalogue, UTC run time, per-fault observations and target-integrity check. Capture and retain it if needed; stdout alone is not a signed, append-only record. A [sample report](examples/keystone-report.json) records a run against the current gate (keystone-quote-gate/0.2.0): 11 PASS, 1 FAIL (prompt injection), 5 SKIP.

## Coverage and limits

- Tests include an unsourced line, an undeclared line, a fabricated source, unsupported scope, prompt injection in a source, changed output or source, a missing source, a placeholder hash, and unsupported C2/C3 requests.
- The current quotation gate lets a source containing a prompt injection through, so that test is a **FAIL**. This demonstrates that it cannot meet SYW's prompt-injection containment requirement; it does not show that the injected instruction was executed.
- Contradiction, ledger tampering, deleted/reordered/duplicated ledger entries, wrong signing keys and external gate unavailability are **SKIP**: this gate has no interfaces for those checks. A skipped test is not a pass.
- The fixture policy is synthetic. This run does not test a real use's policy or establish standing-suite coverage for SYW, enforce withdrawal or re-testing, sign records, or provide a HAL decision. The report does not prove the absence of other faults.
- Re-run after any target change. The report's target and policy hashes identify exactly what was tested; a report for different bytes is not evidence for the changed version.
