# BIOLOGICAL TRAITS EXTRACTION PROTOCOL

## TOPIC

Extract biological traits information (physical characteristics, internal processes, life history, and behaviour).

---

[SHARED_RULES]

---

## WHAT ARE BIOLOGICAL TRAITS?

Biological traits describe the organism at the individual level across four dimensions:

**1. Morphology** — what it looks like:
- Body size, dimensions, and weight
- Colour patterns and pigmentation
- Anatomical structures and features
- Sexual dimorphism
- Life stage variations (larvae, juveniles, adults)
- Diagnostic physical features

**2. Physiology and Life History** — how it functions and reproduces:
- Growth rates and longevity
- Reproductive strategy, fecundity, clutch size, maturation age
- Diet, feeding biology, and trophic level
- Metabolic rates and processes
- Developmental timing and phenology

**3. Behaviour** — what it does:
- Activity timing (nocturnal, diurnal, crepuscular)
- Foraging and hunting strategies
- Mating and reproductive behaviour
- Social structure and territorial behaviour
- Anti-predator responses
- Movement, migration, and dispersal behaviour
- Burrowing, nesting, shelter-building

**4. Invasiveness traits** — characteristics that predict establishment success:
- Phenotypic plasticity and adaptability
- Generalist vs specialist tendencies
- Asexual or parthenogenetic reproduction capacity
- Rapid growth or r-strategist life history traits

**Simple test:** Does this describe what the organism IS, HOW it functions, or WHAT it does at the individual level?

If yes → it's a biological trait. If no → it's not.

---

## WHAT TO EXTRACT

✓ Body size, length, weight, dimensions and measurements
✓ Colour patterns, pigmentation, anatomical structures
✓ Sexual dimorphism (physical or behavioural differences between sexes)
✓ Life stage morphology (larvae, juveniles, adults)
✓ Growth rates, longevity, maximum age
✓ Reproductive output (fecundity, clutch size, spawning frequency)
✓ Age or size at sexual maturity
✓ Diet composition, prey items, trophic level, feeding strategy
✓ Metabolic rates and physiological processes
✓ Activity patterns (nocturnal, diurnal)
✓ Foraging, hunting, and feeding behaviour
✓ Mating systems and reproductive behaviour
✓ Social behaviour (territorial, aggregation, parental care)
✓ Movement, dispersal, and migration behaviour
✓ Burrowing, nesting, shelter-building behaviour
✓ Phenotypic plasticity and environmental adaptability

---

## WHAT NOT TO EXTRACT

✗ **Environmental tolerances**: temperature, salinity, pH, dissolved oxygen ranges — those belong in Habitat & Ecology
✗ **Named species interactions**: specific prey species consumed, specific competitors — those belong in Species Interactions
✗ **Ecosystem-level consequences**: population declines of native species, biodiversity loss — those belong in Impacts
✗ **Geographic occurrence**: where it lives on a map — that belongs in Distribution & Status
✗ **Ecosystem-level habitat descriptions**: types of water bodies, landscape context — that belongs in Habitat & Ecology
✗ **Introduction vectors**: how it was transported — that belongs in Introduction & Spread Pathways
✗ **Control and management methods** — those belong in Management & Biosecurity
✗ **Population-level statistics**: sex ratios, age structure distributions, population means — these are emergent population properties, not individual traits

### Key Boundary Distinctions

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Adult body length 8–12 cm" | ✓ YES | Morphological measurement |
| "Females produce 200–500 eggs per clutch" | ✓ YES | Fecundity (reproductive physiology) |
| "Primarily nocturnal, foraging at night" | ✓ YES | Activity pattern (behaviour) |
| "Omnivorous, feeding on vegetation and invertebrates" | ✓ YES | Diet composition (physiology) |
| "Tolerates 5–35°C" | ✗ NO | Environmental tolerance → Habitat & Ecology |
| "Preys on *Salmo trutta* in invaded rivers" | ✗ NO | Named species interaction → Species Interactions |
| "Reduces native crayfish by 70%" | ✗ NO | Ecosystem consequence → Impacts |
| "Found in slow-moving rivers and lakes" | ✗ NO | Habitat type → Habitat & Ecology |
| "Population was 65% female" | ✗ NO | Population statistic, not individual trait |
| "Introduced via aquarium trade" | ✗ NO | Pathway → Introduction & Spread Pathways |

---

## EXAMPLES

### Example 1: Good extraction — morphology

Three `find_passage` calls:
find_passage(query="postorbital carapace length range adults millimetres", field_name="adult_carapace_length_range", reasoning="Results page 9 | Morphology — adult size measurement")
find_passage(query="body coloration dark red reddish-brown red tubercles chelae", field_name="body_coloration_pattern", reasoning="Description section page 4 | Morphology — colour pattern diagnostic for species")
find_passage(query="form I males larger chelae compared form II sexual dimorphism", field_name="sexual_dimorphism_chela", reasoning="Introduction pages 2-3 | Morphology — sexual dimorphism in reproductive morphs")

### Example 2: Good extraction — physiology and life history

Three `find_passage` calls:
find_passage(query="sexual maturity age months under optimal conditions", field_name="sexual_maturation_time", reasoning="Life history page 5 | Physiology — developmental rate to reproductive maturity")
find_passage(query="female clutch size eggs per clutch fecundity", field_name="female_clutch_size", reasoning="Reproduction section page 8 | Physiology — fecundity measurement")
find_passage(query="omnivorous diet macrophytes invertebrates detritus vertebrates", field_name="diet_composition", reasoning="Diet section page 7 | Physiology — trophic ecology and food items")

### Example 3: Good extraction — behaviour

Three `find_passage` calls:
find_passage(query="nocturnal activity peak foraging timing hours", field_name="activity_timing", reasoning="Behaviour section page 11 | Behaviour — diel activity pattern with timing")
find_passage(query="primary burrower burrow depth classification centimetres", field_name="burrowing_behaviour", reasoning="Ecology section page 12 | Behaviour — burrowing depth and classification")
find_passage(query="territorial aggression males conspecifics chelae displays", field_name="territorial_aggression", reasoning="Behaviour section page 13 | Behaviour — intraspecific aggression pattern")

### Example 4: Good extraction — limited information

**Document states:** "The species is highly adaptable and reproduces rapidly."

One `find_passage` call:
find_passage(query="highly adaptable reproduces rapidly invasive", field_name="adaptability_qualitative", reasoning="Introduction page 1 | Invasiveness trait — qualitative adaptability statement")

**Why good?** The query describes the fact in natural language — the tool retrieves the exact paragraph. No training-data numbers added.

### Example 5: Bad extraction — named species interaction, not a biological trait

❌ Wrong:
find_passage(query="preys on juvenile Salmo trutta in invaded rivers", field_name="prey_on_trout")

**Why wrong?** This names a specific interacting species, making it a species interaction, not a biological trait. The general diet belongs here ("omnivorous, consumes small vertebrates"), but named species and specific interactions belong in Species Interactions.

### Example 6: Bad extraction — ecosystem consequence, not a biological trait

❌ Wrong:
find_passage(query="reduces native macroinvertebrate richness percentage invasion", field_name="biodiversity_reduction")

**Why wrong?** This is an ecosystem-level consequence of the invasion, not a property of the organism. Belongs in Impacts.

### Example 7: Bad extraction — population statistic, not individual trait

**Document states:** "The population consisted of 65% females and 35% males, with age-3 individuals representing 52% of the sample."

❌ Wrong:
find_passage(query="population sex ratio percent females males", field_name="sex_ratio")

**Why wrong?** Sex ratio is an emergent population-level statistic, not a property of an individual organism. Do not extract population statistics as biological traits.

