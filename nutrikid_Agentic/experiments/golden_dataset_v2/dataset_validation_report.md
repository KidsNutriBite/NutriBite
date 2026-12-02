# Static validation

Validated the serialized candidate JSON against the Draft 2020-12 schema embedded in dataset_manifest.json using jsonschema. Validated every authored clinical-hold record against the same record schema. Checked 80 unique case IDs, 80 unique normalized question texts and 80 distinct scoped information-need labels. Reviewed related families separately in exposure_and_overlap_report.md. Distinct labels alone do not establish distinct information needs.

| Check | Result |
|---|---|
| Authored records passing structural checks | 80, including 30 clinical holds |
| Complete catalog JSON/CSV parity | 80 rows, IDs, wording and answers match |
| Required facts and references | Populated on every authored record |
| Age bounds | All proposed populations lie within 0–120 months; newborn day-level precision retained in age_group |
| Canonical ID check | Every direct, supporting and examined inappropriate ID resolves in both the 558-source corpus and indexed metadata |
| Evidence spans | All 276 required-fact direct mappings matched the raw source and indexed parent at their stored character offsets |
| Primary qrels | Equal the union of directly supported required-fact source IDs, with no duplicates within case |
| Original traceability | All 49 accounted for, eight original null lists preserved, unmodified original annotations retained in the historical CSV |
| Cohorts and clinical separation | Clinical holds explicitly marked in the complete JSON/CSV and repeated in the pending manifest; all QLoRA statuses pending; no approved or verified held-out records |
| Inventory reconciliation | 51 Codex rows including six original rejects, 65 Antigravity candidates and its five explicit negative controls screened |
| Experimental work | No retrieval runs, model inference, judges or metric changes |

## Unresolved items

The clinical holds and their individual reasons are serialized in excluded_and_pending_cases.json. Particularly important are the child energy discrepancy, the adult protein qualifier and incompatible child-protein passage, timing/frequency of complementary feeding, allergy interpretation, ORS quantities, growth formulae, and lack of storage conditions. Structured DB evidence and external claims do not fill a textual gap. Parent passages are short enough to store intact as exact spans. Passage existence does not entail every paraphrase by itself. A qualified reviewer has not approved clinical validity. A second annotator must verify entailment, all alternative canonical sources and the decisions on hard negatives; exhaustive qrels cannot be established by these checks. Read the selection CSV for unresolved but unauthored topics. Manual validation of topic overlap and comparison to actual QLoRA data remain open.
