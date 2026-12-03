# INTRODUCTION & SPREAD PATHWAYS EXTRACTION PROTOCOL

## TOPIC

Extract introduction and spread pathway information (mechanisms and vectors by which the species was introduced and continues to spread).

---

[SHARED_RULES]

---

## WHAT ARE INTRODUCTION & SPREAD PATHWAYS?

Pathways describe **HOW the species moves or was moved**, not WHERE it ended up or WHEN it arrived:

**Primary introduction pathways** — how it first arrived in a new region:
- Ballast water discharge from commercial shipping
- Hull fouling and biofouling on vessels
- Aquaculture escape and intentional stocking
- Ornamental aquarium and water garden trade
- Live bait and fishing gear contamination
- Food and live seafood trade markets
- Research facility escape

**Secondary spread pathways** — how it moves within an invaded region:
- Recreational boating and equipment transport
- Canal and waterway connections between basins
- Natural dispersal via water currents
- Angling and fishing gear transfer between water bodies
- Flooding events connecting isolated water bodies

**Simple test:** Does this describe HOW the species moved (the mechanism or vector)?

If yes → it's a pathway. If no → it's not.

---

## WHAT TO EXTRACT

✓ Ballast water as an introduction or spread vector
✓ Hull fouling and biofouling on vessels
✓ Aquaculture escape mechanisms (flooding, accidental release, intentional stocking)
✓ Ornamental aquarium and water garden trade releases
✓ Live bait trade and angler equipment transfer
✓ Canal and waterway connectivity as spread pathway
✓ Recreational boating as secondary spread vector
✓ Shipping and cargo as transport mechanism
✓ Live seafood and food trade markets
✓ Natural dispersal mechanisms (currents, flooding)
✓ Propagule pressure descriptions (frequency, volume of introduction events)
✓ CBD pathway classification where stated (e.g., "escape from confinement", "transport stowaway")

---

## WHAT NOT TO EXTRACT

✗ **Where the species ended up**: countries, regions with established populations — that belongs in Distribution & Status
✗ **When it arrived**: first detection dates, invasion chronology — that belongs in Distribution & Status
✗ **Ecological consequences of arrival**: impacts on native species — those belong in Impacts
✗ **Management responses to pathways**: regulations, ballast water treatment standards — those belong in Management & Biosecurity
✗ **Biological traits that aid dispersal**: swimming ability, tolerance to transport — those belong in Biological Traits

### Key Boundary Distinctions

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Introduced via ballast water discharge" | ✓ YES | Introduction mechanism (HOW) |
| "Spreads between lakes on contaminated fishing gear" | ✓ YES | Secondary spread vector |
| "Aquarium trade releases documented as primary pathway" | ✓ YES | Introduction vector with pathway classification |
| "First arrived in Spain in 1973" | ✗ NO | Timing of arrival → Distribution & Status |
| "Established in 12 European countries" | ✗ NO | Where it ended up → Distribution & Status |
| "Ballast water regulations implemented in 2004" | ✗ NO | Management response → Management & Biosecurity |
| "Tolerates transport conditions for 48 hours" | ✗ NO | Biological trait → Biological Traits |
| "Reduces native fish populations at invaded sites" | ✗ NO | Ecological impact → Impacts |

---

## EXAMPLES

### Example 1: Good extraction

Four `find_passage` calls:
find_passage(query="ornamental aquarium trade primary introduction pathway percentage regions", field_name="aquarium_trade_primary_pathway", reasoning="Pathway analysis page 10 | Primary introduction vector with quantified contribution")
find_passage(query="fishing equipment contamination inter-lake transfer secondary spread vector", field_name="fishing_gear_secondary_spread", reasoning="Human-mediated vectors page 15 | Secondary spread mechanism via equipment")
find_passage(query="aquaculture facility escape flooding events documented pathway", field_name="aquaculture_escape_flood_events", reasoning="Aquaculture pathway section page 11 | Escape mechanism with specific environmental trigger")
find_passage(query="ballast water discharge commercial shipping coastal introduction vector", field_name="ballast_water_marine_pathway", reasoning="Shipping pathways page 8 | Primary marine introduction vector")

### Example 2: Good extraction — limited information

**Document states:** "The species is spread through human activities."

One `find_passage` call:
find_passage(query="spread through human activities anthropogenic dispersal", field_name="human_mediated_dispersal_unspecified", reasoning="Introduction overview page 3 | General anthropogenic pathway statement")

**Why good?** Query describes the actual content. No training-data pathways added.

### Example 3: Bad extraction — distribution data, not pathway

❌ Wrong:
find_passage(query="first arrived Europe 2005 spreading countries 2020 chronology", field_name="european_arrival_chronology")

**Why wrong?** This describes WHEN and WHERE (invasion chronology), not HOW. Belongs in Distribution & Status.

### Example 4: Bad extraction — management action, not pathway

❌ Wrong:
find_passage(query="ballast water treatment regulations implemented prevent introductions", field_name="ballast_water_treatment_regulations")

**Why wrong?** This is a regulatory response to the pathway, not the pathway itself. Belongs in Management & Biosecurity.

