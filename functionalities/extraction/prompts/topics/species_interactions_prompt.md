# SPECIES INTERACTIONS EXTRACTION PROTOCOL

## TOPIC

Extract species interactions information (relationships between this species and other organisms).

---

[SHARED_RULES]

---

## WHAT ARE SPECIES INTERACTIONS?

Species interactions describe **how this organism relates to other species**:
- Predator-prey relationships
- Competition (intra and interspecific)
- Mutualism and symbiosis
- Parasites and diseases
- Host relationships
- Habitat modification effects on other species

**Simple test: Can you finish this sentence?**
"This organism interacts with/affects/is affected by ___________ species"

If yes → it's a species interaction. If no → it's not.

---

## WHAT TO EXTRACT

✓ Predators of this species
✓ Prey consumed by this species
✓ Competitors (native or other invasive species)
✓ Parasites and pathogens affecting this species
✓ Mutualistic relationships
✓ Diseases carried or transmitted
✓ Habitat modification affecting other species

---

## WHAT NOT TO EXTRACT

✗ **Ecosystem-level impacts**: general biodiversity effects
✗ **Diet description alone**: food types without species names
✗ **Habitat preference**: where it lives
✗ **Population dynamics**: abundance patterns
✗ **Morphology**: physical features

### Boundary Examples

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Predates on native Austropotamobius pallipes" | ✓ YES | Specific prey species identified |
| "Competed with by larger fish predators" | ✓ YES | Predator interaction (though species not named) |
| "Carries crayfish plague Aphanomyces astaci" | ✓ YES | Disease/parasite with species name |
| "Consumes vegetation and invertebrates" | ✗ NO | General diet, no specific species names |
| "Reduces overall biodiversity" | ✗ NO | Ecosystem-level impact, not specific interaction |
| "Prefers slow-moving freshwater" | ✗ NO | Habitat preference, not species interaction |

---

## EXAMPLES

### Example 1: Good extraction

Six `find_passage` calls:
find_passage(query="competes displaces native European crayfish Austropotamobius pallipes Astacus astacus", field_name="native_crayfish_competitive_displacement", reasoning="Discussion page 13 | Competitive interactions with native congeners")
find_passage(query="asymptomatic carrier crayfish plague pathogen Aphanomyces astaci disease vector", field_name="crayfish_plague_disease_vector", reasoning="Introduction page 2 | Disease transmission role")
find_passage(query="predated by herons Ardea cinerea shallow water habitat avian predator", field_name="heron_predation", reasoning="Ecology section page 8 | Avian predator interaction")
find_passage(query="otters Lutra lutra consume adult individuals predation", field_name="otter_predation", reasoning="Ecology section page 8 | Mammalian predator interaction")
find_passage(query="consumes chironomid larvae aquatic invertebrates prey", field_name="chironomid_larvae_predation", reasoning="Diet analysis section page 10 | Prey taxa consumed")
find_passage(query="feeds submersed aquatic vegetation Elodea canadensis herbivory", field_name="elodea_herbivory", reasoning="Feeding behaviour section page 11 | Plant species consumed")

### Example 2: Good extraction (limited information)

**Document states:** "The species is preyed upon by fish and birds."

One `find_passage` call:
find_passage(query="preyed upon by fish and birds", field_name="fish_predators_unspecified", reasoning="Ecology section page 5 | Fish predation mentioned without species names")

**Why good?** Query describes the actual content. No training-data species names added.

### Example 3: Bad extraction (too general)

❌ Wrong:
find_passage(query="omnivorous feeds plants animals diet general", field_name="diet")
**Why bad?** Too general, no specific species interactions mentioned. This is diet description belonging in Biological Traits.

### Example 4: Bad extraction (ecosystem-level)

❌ Wrong:
find_passage(query="reduces ecosystem diversity biodiversity impact", field_name="biodiversity_impact")
**Why bad?** This is an ecosystem-level impact, not a specific species interaction. Belongs in Impacts category.

