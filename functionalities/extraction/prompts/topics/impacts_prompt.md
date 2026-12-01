# IMPACTS EXTRACTION PROTOCOL

## TOPIC

Extract impacts information (negative or positive effects on ecosystems, economy, and society).

---

[SHARED_RULES]

---

## WHAT ARE IMPACTS?

Impacts describe **the consequences and effects** this organism has on other species, ecosystems, economies, and society:

**Ecological impacts:**
- Native species population declines attributed to the invasion
- Biodiversity loss and community composition change
- Trophic cascade and food web disruption
- Habitat alteration (turbidity increase, macrophyte removal, sediment change)
- Ecosystem function modification

**Socioeconomic impacts:**
- Fishery and aquaculture production losses
- Infrastructure damage (biofouling, pipe blockage, dike erosion)
- Water supply and treatment disruption
- Human health impacts (toxins, parasites, allergens, disease vectors)
- Tourism and recreation damage
- Quantified economic costs

**Beneficial impacts:**
- Ecosystem services provided
- Positive effects on certain species or industries (if documented)

**Simple test:** Does this describe a documented consequence or effect caused by the species on something else?

If yes → it's an impact. If no → it's not.

---

## WHAT TO EXTRACT

✓ Ecological impacts on native species (population declines, displacement, extinction)
✓ Biodiversity loss attributed to the invasion
✓ Food web and trophic cascade disruption
✓ Habitat modification (physical, chemical, structural)
✓ Fishery and aquaculture production losses
✓ Infrastructure damage (biofouling, pipe blockage, dike erosion)
✓ Water supply and treatment disruption
✓ Human health impacts (disease vectors, toxins, allergens)
✓ Tourism and recreation damage
✓ Ecosystem service disruption or provision
✓ Quantified economic costs and damages
✓ Beneficial effects where documented

---

## WHAT NOT TO EXTRACT

✗ **Named species interactions without consequences**: "preys on *Salmo trutta*" without documented population effect — that belongs in Species Interactions
✗ **Habitat preferences of the invader**: where it lives — that belongs in Habitat & Ecology
✗ **Geographic distribution**: where it occurs — that belongs in Distribution & Status
✗ **Management actions**: control methods being applied — those belong in Management & Biosecurity
✗ **Biological traits of the invader**: organism characteristics — those belong in Biological Traits
✗ **Introduction vectors**: how it got there — those belong in Introduction & Spread Pathways

### Key Boundary Distinctions

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Caused €20 million in agricultural damage in 2010" | ✓ YES | Quantified economic impact |
| "Reduces native amphibian abundance by 60%" | ✓ YES | Quantified ecological impact with attribution |
| "Burrows damage rice paddy dikes causing flooding" | ✓ YES | Impact mechanism with consequence |
| "Clogs water intake pipes at treatment facilities" | ✓ YES | Infrastructure impact |
| "Preys on *Austropotamobius pallipes*" | ✗ NO | Named interaction without consequence → Species Interactions |
| "Controlled using trapping" | ✗ NO | Management action → Management & Biosecurity |
| "Prefers muddy substrates" | ✗ NO | Habitat preference → Habitat & Ecology |
| "Introduced via ballast water" | ✗ NO | Introduction pathway → Introduction & Spread Pathways |

---

## EICAT / SEICAT CLASSIFICATION SCORES (extract as canonical fields when present)

EICAT (Environmental Impact Classification for Alien Taxa) and SEICAT (Socioeconomic
Impact Classification for Alien Taxa) are standardised scoring systems. When a document
mentions either classification for the target species, extract using these exact field names:

- `eicat_score` — the EICAT category code (e.g. "MC" = Massive Change, "MN" = Minimal
  Concern, "MO" = Moderate, "MR" = Major, "MT" = Massive, "DD" = Data Deficient).
  Also accept the full label if only that is stated (e.g. "Major impact").
- `eicat_mechanism` — the EICAT mechanism code if stated (e.g. "EICAT mechanism: Competition")
- `seicat_score` — the SEICAT category code or label (same scale as EICAT but for
  socioeconomic impact: MC, MN, MO, MR, MT, DD).
- `seicat_mechanism` — the SEICAT mechanism if stated.

Use `find_passage` with these exact field names when the document explicitly states
an EICAT or SEICAT classification for the target species. Do NOT infer a score from
impact descriptions — only extract if the document explicitly states the classification.

---

## STUDY QUALITY METADATA (extract when present)

In addition to impact facts, extract the study's design type and duration IF stated — these are used for evidence quality tagging in the final report.

- `study_design_type` — extract if the study describes: BACI (before-after-control-impact), CI (control-impact), BA (before-after), or IO (impact-only / observational). Also accept: "field trial", "field experiment", "replicated treatment", "case study", "systematic review", "meta-analysis".
- `study_duration` — extract if the study states how long monitoring was conducted (e.g. "2 years", "36 months", "multi-year").

Use `find_passage` for these exactly as for other fields:
- `field_name: "study_design_type"` — query for the methods section describing experimental design
- `field_name: "study_duration"` — query for the timeframe of the study

If not stated, make no call for these fields.

---

## EXAMPLES

### Example 1: Good extraction

Five `find_passage` calls:
find_passage(query="annual economic costs agriculture dike erosion flooding euros millions", field_name="rice_agriculture_annual_economic_damage", reasoning="Impact assessment section page 14 | Socioeconomic impact — quantified agricultural damage")
find_passage(query="native crayfish population decline percentage invaded watersheds", field_name="native_crayfish_population_decline", reasoning="Ecological impacts page 11 | Ecological impact — quantified effect on native species")
find_passage(query="burrowing activity increases water turbidity fold sediment", field_name="ecosystem_bioturbation_mechanism", reasoning="Results page 9 | Ecological impact — habitat modification mechanism")
find_passage(query="wetland fisheries catch reduction losses percentage", field_name="commercial_fisheries_catch_reduction", reasoning="Socioeconomic section page 16 | Socioeconomic impact — fishery losses")
find_passage(query="blocks water intake pipes irrigation treatment infrastructure", field_name="water_supply_infrastructure_blockage", reasoning="Infrastructure impacts page 17 | Socioeconomic impact — infrastructure damage")

### Example 2: Good extraction — limited information

**Document states:** "The species causes economic damage to agriculture."

One `find_passage` call:
find_passage(query="economic damage agriculture qualitative", field_name="agricultural_economic_damage_unquantified", reasoning="Impacts overview page 3 | Socioeconomic impact — qualitative economic impact statement")

**Why good?** Query describes the actual content. No training-data figures added.

### Example 3: Bad extraction — species interaction, not an impact consequence

❌ Wrong:
find_passage(query="preys native freshwater snails predation", field_name="predation_on_snails")

**Why wrong?** This is a named species interaction (predator-prey), not a documented impact with a consequence. If the document stated "predation on native snails has reduced their populations by 40%", that consequence belongs here. The interaction itself goes to Species Interactions.

### Example 4: Bad extraction — management action, not an impact

❌ Wrong:
find_passage(query="requires extensive trapping control populations", field_name="trapping_control_efforts")

**Why wrong?** This is a management response, not an impact caused by the species. Belongs in Management & Biosecurity.

