# HABITAT & ECOLOGY EXTRACTION PROTOCOL

## TOPIC

Extract habitat and ecology information (habitat types, environmental requirements, and ecological preferences).

---

[SHARED_RULES]

---

## WHAT IS HABITAT & ECOLOGY INFORMATION?

Habitat & ecology describes **where the organism lives and its environmental needs**:
- Habitat types (freshwater, marine, terrestrial)
- Environmental requirements and tolerances
- Temperature, salinity, pH, depth ranges
- Substrate preferences
- Ecological zone and niche
- Water quality requirements

**Simple test: Can you finish this sentence?**
"This organism lives in/requires/tolerates ___________"

If yes → it's habitat/ecology. If no → it's not.

---

## WHAT TO EXTRACT

✓ Habitat types (rivers, lakes, wetlands, etc.)
✓ Temperature ranges and thermal tolerance
✓ Salinity tolerance and preferences
✓ pH tolerance ranges
✓ Depth ranges
✓ Substrate preferences (mud, sand, rock)
✓ Water flow preferences
✓ Ecological zone (benthic, pelagic, etc.)

---

## WHAT NOT TO EXTRACT

✗ **Geographic locations**: countries or regions
✗ **Species interactions**: predators, prey, competitors
✗ **Impacts on habitat**: ecosystem effects
✗ **Morphological adaptations**: physical features
✗ **Behaviour**: what the organism does

### Boundary Examples

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Inhabits slow-moving freshwater streams and wetlands" | ✓ YES | Habitat type preference |
| "Tolerates water temperatures from 5°C to 30°C" | ✓ YES | Thermal tolerance range |
| "Prefers muddy substrate for burrowing" | ✓ YES | Substrate preference |
| "Found throughout Spain and Portugal" | ✗ NO | Geographic distribution (not habitat type) |
| "Competes with native crayfish" | ✗ NO | Species interaction (not habitat) |
| "Has enlarged chelae for digging" | ✗ NO | Morphological adaptation (not habitat requirement) |

---

## EXAMPLES

### Example 1: Good extraction

Five `find_passage` calls:
find_passage(query="freshwater habitat types rivers streams lakes ponds marshes", field_name="freshwater_habitat_types", reasoning="Introduction page 2 | Aquatic habitat types where species occurs")
find_passage(query="thermal tolerance temperature range Celsius optimal growth", field_name="thermal_tolerance_range", reasoning="Methods section page 6 | Temperature tolerance experimental data")
find_passage(query="salinity tolerance brackish water parts per thousand", field_name="salinity_tolerance_brackish", reasoning="Results page 10 | Osmoregulatory capacity measurement")
find_passage(query="substrate preference soft sediment mud silt detritus burrow", field_name="substrate_preference_soft_sediment", reasoning="Habitat section page 8 | Substrate selection behaviour")
find_passage(query="depth range shallow water metres", field_name="depth_range_shallow_water", reasoning="Distribution section page 7 | Vertical habitat use")

### Example 2: Good extraction (limited information)

**Document states:** "The species inhabits freshwater environments."

One `find_passage` call:
find_passage(query="inhabits freshwater environments habitat", field_name="freshwater_habitat_general", reasoning="Habitat overview page 2 | General aquatic habitat type without specific water body details")

**Why good?** Query describes the actual content. No training-data habitat types added.

### Example 3: Bad extraction (geographic distribution, not habitat type)

❌ Wrong:
find_passage(query="widespread Mediterranean wetlands geographic distribution", field_name="geographic_occurrence")
**Why bad?** This is geographic distribution (where in the world), not habitat type (what kind of environment). Belongs in Distribution category.

### Example 4: Bad extraction (species interaction, not habitat)

❌ Wrong:
find_passage(query="uses burrows escape predators avoidance", field_name="predator_avoidance_strategy")
**Why bad?** This is behaviour and species interaction, not habitat requirement. Belongs in Species Interactions or Biological Traits category.

