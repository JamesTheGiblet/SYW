# SYW tools

This folder contains draft MVP requirements for three separate tools supporting [Show Your Working](../SHOW_YOUR_WORKING.md):

- **[Keystone](KEYSTONE_MVP_REQUIREMENTS.md)** — contain AI output using deterministic rules.
- **[Saboteur](SABOTEUR_MVP_REQUIREMENTS.md)** — test containment with controlled faults.
- **[HAL](HAL_MVP_REQUIREMENTS.md)** — record a named human's decision against the evidence.

Read the [shared requirements and index](MVP_REQUIREMENTS.md) alongside each tool's requirements. Together, they describe proposed new implementations, acceptance scenarios and decisions to resolve before building. The requirements are not evidence that an implementation meets them.

Inputs and evidence can differ between uses. A gate pass is not proof of truth or permission to act; applicable evidence and human sign-off are still required.

An experimental, quotation-only [Keystone CLI](keystone_gate/README.md) is available for dogfooding. It is not yet a complete SYW gate.

An experimental [Saboteur CLI](the_saboteur/README.md) tests that Keystone implementation with disposable fixtures. It reports missed and untestable faults; it does not yet meet the full SYW testing requirements.

A demonstration-only [HAL seal CLI](hal/README.md) signs returns or refusals using ephemeral keys. It cannot issue an approval or establish human identity.
