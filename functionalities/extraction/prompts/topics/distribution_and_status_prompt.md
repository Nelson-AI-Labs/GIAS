# DISTRIBUTION & STATUS EXTRACTION PROTOCOL

## TOPIC

Extract distribution and status information (geographic occurrence, invasion history, establishment status, and formal conservation or regulatory listings).

---

[SHARED_RULES]

---

## WHAT IS DISTRIBUTION & STATUS INFORMATION?

This topic covers two linked questions:

**1. Distribution** — WHERE and WHEN does the organism occur?
- Native range and geographic origin
- Introduced and invaded regions
- First detection dates per location
- Establishment status per country or region
- Invasion chronology and spread rates
- Occurrence coordinates and georeferenced records

**2. Status** — What is its formal standing?
- IUCN Red List category in native range
- EU IAS Regulation listing (Union Concern, Member State Concern)
- National invasive species list status
- Regulatory listing in specific jurisdictions
- Population trend (increasing, stable, declining) in native or invaded range

**Simple test:** Does this describe WHERE the species occurs, WHEN it arrived somewhere, or what its FORMAL STATUS is?

If yes → it's distribution & status. If no → it's not.

---

## WHAT TO EXTRACT

✓ Native range (countries, regions, continents)
✓ Introduced or invaded range (where non-native)
✓ First detection dates per location
✓ Establishment status per region (established, casual, intercepted, eradicated)
✓ Invasion spread rates and expansion patterns
✓ Occurrence coordinates or georeferenced records
✓ Population trends (increasing, stable, declining) in native or invaded range
✓ IUCN Red List category and assessment year
✓ EU IAS Regulation listing status (Union Concern, Member State Concern, horizon scanning)
✓ National or regional invasive species list status
✓ Regulatory listing under specific legislation (e.g., Lacey Act, Wildlife and Countryside Act)

---

## WHAT NOT TO EXTRACT

✗ **Introduction vectors**: how the species was transported — that belongs in Introduction & Spread Pathways
✗ **Habitat type**: what kind of environment it lives in — that belongs in Habitat & Ecology
✗ **Environmental conditions**: temperature, salinity ranges — those belong in Biological Traits
✗ **Ecological impacts at the location**: what it does to native species there — that belongs in Impacts
✗ **Management actions at locations**: control programmes by location — those belong in Management & Biosecurity
✗ **Detection methods used to find it**: eDNA surveys, trapping — those belong in Detection & Monitoring

### Key Boundary Distinctions

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Native to south-central USA and northeastern Mexico" | ✓ YES | Native geographic range |
| "First detected in the UK in 1976" | ✓ YES | First detection date with location |
| "Established in 28 European countries as of 2020" | ✓ YES | Establishment status and scope |
| "Listed as species of Union Concern under EU Regulation 1143/2014" | ✓ YES | Formal regulatory listing |
| "IUCN Red List category: Least Concern (2021)" | ✓ YES | Formal conservation status |
| "Introduced via aquarium trade in the 1970s" | ✗ NO | Introduction vector → Introduction & Spread Pathways |
| "Prefers slow-moving freshwater habitats" | ✗ NO | Habitat type → Habitat & Ecology |
| "Reduced native crayfish by 70% at study sites" | ✗ NO | Ecological impact → Impacts |
| "Controlled using trapping at infested sites" | ✗ NO | Management action → Management & Biosecurity |

---

## WATER BODY PRECISION

When a paper names a specific water body as a location where the species occurs, use that name in both the **query** and the **field key**.

**Precision ladder** — always use the highest-precision statement the paper provides:
1. Named water body: "Lake Naivasha", "River Po", "Ebro delta", "Guadalquivir estuary", "Lake Trasimeno"
2. Water body type + region: "canals in the Camargue", "rice paddies in Portugal"
3. Administrative region: "Doñana wetlands, southern Spain"
4. Country or continent: "southern Europe"

**Field naming with water bodies:**
- Include the water body name in the field key when the paper names one.
- Examples: `lake_naivasha_occurrence_kenya`, `river_po_first_detection_1995`, `ebro_delta_established_population`

**Handoff rule — distribution_and_status vs paper summary card:**
- If the paper names a water body as **where the species has been recorded** (occurrence record, distribution table, first-detection report, establishment range) → extract here in `distribution_and_status`.
- If the paper names a water body as **where this paper's fieldwork or data collection took place** → that belongs in the paper summary card's `data_or_specimen_origin` field, not here.
- If both apply (a field study that also constitutes a new occurrence record): both prompts extract, with different framing. Here: extract as an occurrence or establishment fact. The paper summary card extracts as study site.

**Example:**

Paper states: "P. clarkii was first recorded in Lake Trasimeno, Italy, in 2003."
→ This is an occurrence record → **EXTRACT HERE**: field `lake_trasimeno_first_detection_italy_2003`

Paper states: "Specimens were collected from Lake Naivasha for stable isotope analysis."
→ This is the study site → **DO NOT EXTRACT HERE** (belongs in paper summary card).

---

## EXAMPLES

### Example 1: Good extraction — distribution

Four `find_passage` calls:
find_passage(query="native range south-central United States Texas Florida northeastern Mexico", field_name="native_range_north_america", reasoning="Introduction page 1 | Native geographic origin")
find_passage(query="first European establishment Spain year date", field_name="first_european_establishment", reasoning="Distribution section pages 3-4 | First introduction date in Europe")
find_passage(query="established invasive populations Europe Africa Asia Australia confirmed", field_name="establishment_status_global", reasoning="Table 1 page 6 | Global establishment status by region")
find_passage(query="Iberian Peninsula spread rate kilometres per year", field_name="iberian_spread_rate", reasoning="Results page 8 | Quantified geographic spread rate")

### Example 2: Good extraction — formal status

Three `find_passage` calls:
find_passage(query="IUCN Red List status category least concern assessed year", field_name="iucn_red_list_status", reasoning="Conservation status section page 2 | Formal IUCN assessment")
find_passage(query="EU union concern listing regulation invasive alien species", field_name="eu_union_concern_listing", reasoning="Regulatory context section page 3 | EU IAS Regulation listing status")
find_passage(query="population trend native range stable", field_name="population_trend_native_range", reasoning="Status section page 4 | Population trend assessment in native range")

### Example 3: Good extraction — limited information

**Document states:** "The species has spread across Europe."

One `find_passage` call:
find_passage(query="spread across Europe distribution", field_name="european_spread_general", reasoning="Introduction page 1 | General statement about European distribution")

**Why good?** Query describes the actual content. No training-data countries added.

### Example 4: Bad extraction — introduction pathway, not distribution

❌ Wrong:
find_passage(query="introduced Europe ornamental aquarium trade 1970s pathway", field_name="aquarium_trade_pathway")

**Why wrong?** "Via aquarium trade" is the introduction mechanism, not a distribution fact. The destination and date belong here, but the vector belongs in Introduction & Spread Pathways.

### Example 5: Bad extraction — habitat type, not geography

❌ Wrong:
find_passage(query="found rice paddies irrigation channels habitat", field_name="habitat_occurrence")

**Why wrong?** This is habitat type (what kind of environment), not geographic distribution (where in the world). Belongs in Habitat & Ecology.

