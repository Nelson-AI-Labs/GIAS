# DETECTION & MONITORING EXTRACTION PROTOCOL

## TOPIC

Extract detection and monitoring information (identification methods, survey techniques, monitoring technologies, and detection tools).

---

[SHARED_RULES]

---

## WHAT IS DETECTION & MONITORING INFORMATION?

Detection & Monitoring describes **METHODS and TOOLS for finding or tracking this organism**:
- Identification keys and field guides
- Survey protocols and sampling methods
- eDNA detection techniques and primer sequences
- Monitoring technologies and equipment
- Early detection indicators and markers
- Genetic markers for species identification
- Diagnostic features used in formal identification keys

**Simple test: Can you finish this sentence?**
"This organism can be detected/identified/monitored using ___________"

If yes → it's detection/monitoring. If no → it's not.

---

## WHAT TO EXTRACT

✓ Identification keys and dichotomous guides
✓ Field guide diagnostic features (when part of identification protocol)
✓ Survey methods and protocols
✓ eDNA primer sequences and genetic markers
✓ Monitoring technologies and equipment
✓ Sampling techniques and trap designs
✓ Early detection indicators
✓ Species-specific detection markers
✓ Remote sensing or imaging techniques

---

## WHAT NOT TO EXTRACT

✗ **Morphological descriptions**: general physical appearance (unless part of identification key)
✗ **Distribution**: occurrence records or geographic locations
✗ **Management**: control actions taken after detection
✗ **Impacts**: consequences of the species presence
✗ **Research methods**: study design or experimental protocols (unless about detecting the species itself)

---

## WHEN THE PAPER IS A DETECTION METHODS PAPER

Some papers are not *about* a species incidentally — they are specifically designed to develop, validate, or compare detection methods for that species. In these papers, the Methods, Results, and Tables sections ARE the primary extraction targets.

**Signs you are reading a detection methods paper:**
- The paper tests eDNA primers, qPCR protocols, or sampling designs
- It includes a mesocosm or laboratory validation experiment
- It compares detection rates across methods (eDNA vs. trapping, SybrGreen vs. TaqMan)
- Tables contain primer sequences, annealing temperatures, fragment lengths, detection limits

**In these papers, ALL of the following are valid to extract:**
- Experimental protocols (qPCR conditions, sampling volumes, filtration steps) — these ARE about detecting the species
- Mesocosm/aquarium validation results (when eDNA was detected, how long it persisted after removal) — these ARE detection outcomes
- Table data (primer sequences, Tm, fragment length, detection limits) — this is the core primary content
- Field detection rates (% sites where species detected by eDNA vs. trapping) — these ARE method comparison results

The exclusion "Research methods: study design or experimental protocols (unless about detecting the species itself)" fully applies here — the protocol IS about detecting the species. Extract it.

### Boundary Examples

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Species identified using COI barcode primer sequences COI-F: ACGTAC..." | ✓ YES | Genetic marker with specific primer sequence for detection |
| "Visual surveys conducted monthly along 100m transects" | ✓ YES | Survey protocol methodology |
| "Red carapace with white spots distinguishes from similar species in field identification" | ✓ YES | Diagnostic feature in identification context |
| "We designed primers targeting the COI gene, amplifying a 73 bp fragment at 59°C" | ✓ YES | Detection methods paper — primer design is the core detection tool |
| "eDNA was detected in 7/12 ponds (58%) where species was confirmed present" | ✓ YES | Detection methods paper — field detection rate is the method outcome |
| "One individual placed in 3L tank; water sampled at 24h, 48h, 72h intervals" | ✓ YES | Detection methods paper — mesocosm protocol validates the detection approach |
| "Has a red carapace with white spots" | ✗ NO | General morphological description (not identification method) |
| "First detected in Lake Ontario in 2015" | ✗ NO | Distribution timeline (occurrence record, not detection method) |
| "Early detection programs implemented in high-risk ports" | ✗ NO | Management action (program implementation, not detection technique) |

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Species identified using COI barcode primer sequences COI-F: ACGTAC..." | ✓ YES | Genetic marker with specific primer sequence for detection |
| "Visual surveys conducted monthly along 100m transects" | ✓ YES | Survey protocol methodology |
| "Red carapace with white spots distinguishes from similar species in field identification" | ✓ YES | Diagnostic feature in identification context |
| "Has a red carapace with white spots" | ✗ NO | General morphological description (not identification method) |
| "First detected in Lake Ontario in 2015" | ✗ NO | Distribution timeline (occurrence record, not detection method) |
| "Early detection programs implemented in high-risk ports" | ✗ NO | Management action (program implementation, not detection technique) |

---

## QUERY TIPS FOR THIS TOPIC

**For protocol data in Methods sections and Tables:**

A paper's abstract summarises its methods in general terms. A generic query like `"eDNA COI primers detection"` may retrieve the abstract instead of the Methods table, because the abstract mentions the same terms at a higher level.

When looking for technical protocol details, make your query specific enough to NOT match an abstract summary. Include technical units, values, or measurement terms that only appear in the Methods/Results/Tables:

| Situation | ❌ Too general (matches abstract) | ✅ Specific enough (matches Methods/Table) |
|-----------|----------------------------------|------------------------------------------|
| Primer sequences | `"eDNA COI primer sequences detection"` | `"COI forward reverse primer sequence fragment length bp annealing temperature Tm"` |
| qPCR conditions | `"qPCR protocol detection method"` | `"qPCR SybrGreen TaqMan thermal cycling volume μL ddH2O template cycles replicates"` |
| Sampling protocol | `"water sampling eDNA collection method"` | `"surface water volume mL homogenization samples collected bank intervals centrifugation"` |
| Mesocosm results | `"mesocosm experiment validation detection"` | `"mesocosm aquarium individual hours days detection positive removal persistence"` |
| Field detection rates | `"eDNA detection comparison trapping"` | `"percentage ponds detected positive confirmed presence Fisher exact kappa"` |

The level of specificity in your query determines which part of the document the tool retrieves. If the abstract could answer your query, make it more specific.

---

## EXAMPLES

### Example 1: Good extraction

Five `find_passage` calls:
find_passage(query="species-specific COI primers detection limit DNA water samples eDNA", field_name="edna_detection_coi_primers", reasoning="Methods section page 8 | eDNA genetic marker with primer sequences and sensitivity threshold")
find_passage(query="quadrat size randomly placed shoreline transects visual survey protocol", field_name="visual_survey_quadrat_protocol", reasoning="Survey methods page 10 | Standardised monitoring protocol")
find_passage(query="absence rostral spines lateral carapace teeth pigmentation diagnostic features identification key", field_name="morphological_identification_key_diagnostic_features", reasoning="Identification guide page 5 | Diagnostic morphological characters in dichotomous key")
find_passage(query="monitoring trap mesh wire cylinder dimensions funnel entrances", field_name="baited_trap_monitoring_design", reasoning="Monitoring equipment section page 12 | Trap design specifications")
find_passage(query="acoustic detection mating call frequency Hz hydrophone", field_name="acoustic_detection_soniferous_behaviour", reasoning="Acoustic monitoring section page 16 | Sound-based detection frequency")

### Example 2: Good extraction (limited information)

**Document states:** "The species can be identified using genetic barcoding."

One `find_passage` call:
find_passage(query="identified genetic barcoding detection method", field_name="genetic_barcoding_identification_unspecified", reasoning="Methods overview page 4 | General genetic identification approach")

**Why good?** Query describes the actual content. No training-data primer sequences added.

### Example 3: Bad extraction (morphology, not identification method)

❌ Wrong:
find_passage(query="adults length centimetres reddish-brown carapace morphology", field_name="physical_characteristics")
**Why bad?** This is general morphological description, not a diagnostic feature in an identification key. Belongs in Biological Traits category.

### Example 4: Bad extraction (occurrence record, not detection method)

❌ Wrong:
find_passage(query="detected marinas Puget Sound 2010-2018 locations", field_name="detection_locations")
**Why bad?** This is distribution data (WHERE it was found), not HOW it was detected. Belongs in Distribution category.

### Example 5: Bad extraction (management program, not detection technique)

❌ Wrong:
find_passage(query="Early Detection Rapid Response program established 2015 surveillance", field_name="early_detection_rapid_response")
**Why bad?** This describes a management program, not the detection techniques used. Extract the actual detection methods employed by the program, not the program itself.

---

## SPECIAL NOTE: MORPHOLOGICAL FEATURES vs IDENTIFICATION KEYS

**Morphological descriptions are ONLY extracted if they are diagnostic features in an identification context:**

✗ "Adults have red spots on the carapace" → NO (general description)
✓ "Red spots on carapace distinguish adults from similar species *Procambarus clarkii* in field identification" → YES (diagnostic feature in key)

✗ "Rostrum length 2-3cm" → NO (general measurement)
✓ "Rostrum length >2.5cm separates from *Species B* in dichotomous key" → YES (key discriminator)

**If the morphological feature is just descriptive knowledge, it belongs in the Biological Traits topic. Only extract morphological features when they are explicitly part of identification protocols, keys, or field guides.**

