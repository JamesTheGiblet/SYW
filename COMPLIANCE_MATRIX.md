# SYW compliance matrix: ISO/IEC 42001 and NIST AI RMF

> **First pass. No compliance or certification is claimed.** This maps where SYW *produces evidence towards* each requirement. It was mapped from public clause and category titles, not from the licensed ISO text. **Gap** means SYW doesn't address it. Fill gaps from a wider management system, not by stretching SYW.

Coverage: **Strong** means SYW directly generates the evidence · **Partial** means it contributes · **Gap** means it doesn't address it.

## ISO/IEC 42001:2023 (main clauses)

| Clause | Topic | SYW element | Coverage |
|---|---|---|---|
| 4 | Context of the organisation, AI system scope | §3 Scope | Partial (no stakeholder or context analysis) |
| 5.1 | Leadership and commitment | §6 Responsible Person | Partial |
| 5.2 | AI policy | §4 claims, §5 principles | Partial (not a formal policy document) |
| 5.3 | Roles, responsibilities, authorities | §6 Roles | Strong |
| 6.1 | Actions to address risks; AI risk assessment | §7 consequence classes | Partial (classes by consequence, not likelihood) |
| 6.1.4 | AI system impact assessment | — | **Gap** |
| 6.2 | AI objectives | — | **Gap** |
| 7.2–7.3 | Competence, awareness | SYW-CARD | Partial |
| 7.5 | Documented information | §10 use record, ledger, P9 | Strong |
| 8.1 | Operational planning and control | §8 method, §9 permit | Strong |
| 8.2–8.4 | Risk assessment / treatment / impact in operation | §7 controls, §11 | Partial |
| 9.1 | Monitoring, measurement, evaluation | §8 Stage 2 Test, §12 cadence | Strong |
| 9.2 | Internal audit | §12 Inspection Report | Partial (single operator, no independence) |
| 9.3 | Management review | §16 review date | Partial |
| 10.1–10.2 | Improvement, nonconformity and corrective action | §11 grades, correction entries | Strong |

## ISO/IEC 42001 Annex A (control objectives)

| Annex A | Topic | SYW element | Coverage |
|---|---|---|---|
| A.2 | Policies related to AI | §4, §5 | Partial |
| A.3 | Internal organisation | §6 | Partial |
| A.4 | Resources for AI systems | §10 ai_provider / ai_model, §15 | Partial |
| A.5 | Assessing impacts of AI systems | §7 | Partial |
| A.6 | AI system life cycle | §8 (use stage only) | Partial (no design or training) |
| A.7 | Data for AI systems | input_hashes, source_refs | Partial (provenance only, not quality) |
| A.8 | Information for interested parties | §12 reports, §13 limits | Partial |
| A.9 | Use of AI systems | Whole method | Strong |
| A.10 | Third-party and customer relationships | ai_provider, vendor-change limit | Partial |

## NIST AI RMF 1.0

| Function / category | Topic | SYW element | Coverage |
|---|---|---|---|
| GOVERN 1 | Policies, processes, procedures | §4, §5, §8 | Partial |
| GOVERN 2 | Accountability structures | §6, P6, HAL seal | Strong |
| GOVERN 3 | Workforce diversity and inclusion | — | **Gap** |
| GOVERN 4 | Risk-aware culture | P1, P8 | Partial |
| GOVERN 5 | Engagement with external stakeholders | P7 independent verifier | Partial |
| GOVERN 6 | Third-party risk | ai_provider, vendor limit | Partial |
| MAP 1 | Context established | §3 | Partial |
| MAP 2 | System categorised | §7 classes | Strong |
| MAP 3 | Capabilities, benefits, costs | — | **Gap** |
| MAP 4 | Third-party component risks | §13 vendor changes | Partial |
| MAP 5 | Impacts on individuals and society | — | **Gap** |
| MEASURE 1 | Methods and metrics | §8 fault catalogue | Partial |
| MEASURE 2 | Trustworthiness evaluated | Stage 2 (containment only, not the model) | Partial |
| MEASURE 3 | Tracking risks over time | §12 cadence, CHANGELOG | Partial |
| MEASURE 4 | Feedback on measurement | §11 re-test after fix | Partial |
| MANAGE 1 | Risks prioritised and acted on | §11 grades and deadlines | Strong |
| MANAGE 2 | Strategies to maximise benefit, minimise harm | §7 controls, C3 refusal | Partial |
| MANAGE 3 | Third-party risks managed | ai_provider / ai_model recorded, §13 vendor changes | Partial |
| MANAGE 4 | Treatments documented and monitored | §12 remedial actions | Strong |

## Main gaps, in order of importance
1. **Impact assessment** on people and society (42001 6.1.4 / A.5, NIST MAP 5)
2. **Independence**: one operator means internal audit has no independence (42001 9.2)
3. **Objectives and benefits** (42001 6.2, NIST MAP 3)
4. **Data quality**, as opposed to data provenance (A.7)
