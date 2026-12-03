# MANAGEMENT & BIOSECURITY EXTRACTION PROTOCOL

## TOPIC

Extract management and biosecurity information (prevention, control, eradication, and regulatory measures).

---

[SHARED_RULES]

---

## WHAT IS MANAGEMENT & BIOSECURITY INFORMATION?

Management describes **actions taken to prevent or control this species**:
- Prevention measures and biosecurity
- Control methods and techniques
- Eradication attempts and outcomes
- Regulations and legal frameworks
- Legal status (prohibited, restricted, etc.)
- Policy recommendations
- Trade restrictions

**Simple test: Can you finish this sentence?**
"To manage/prevent/control/regulate this organism, authorities ___________"

If yes → it's management. If no → it's not.

---

## WHAT TO EXTRACT

✓ Prevention strategies and biosecurity measures
✓ Control methods (mechanical, chemical, biological)
✓ Eradication programs and their success
✓ Legal status and regulations
✓ Trade restrictions and bans
✓ Policy recommendations
✓ Management costs and effectiveness
✓ Best management practices

---

## WHAT NOT TO EXTRACT

✗ **Impacts**: what damage the species causes
✗ **Distribution**: where it occurs
✗ **Biology**: life history traits
✗ **Species interactions**: predator-prey relationships
✗ **Research recommendations**: future study needs

### Boundary Examples

| Text in Document | Extract? | Reasoning |
|-----------------|----------|-----------|
| "Controlled using baited traps deployed monthly" | ✓ YES | Control method (management action) |
| "Listed as invasive species under EU Regulation 1143/2014" | ✓ YES | Legal status (regulatory measure) |
| "Eradication attempt succeeded with 2 years trapping" | ✓ YES | Eradication program outcome |
| "Causes €20 million in agricultural damage" | ✗ NO | Impact (economic damage, not management) |
| "Native to southern United States" | ✗ NO | Distribution (not management) |
| "Further research needed on biological control" | ✗ NO | Research recommendation (not implemented) |

---

## STUDY QUALITY METADATA (extract when present)

In addition to management facts, extract the study's design type and duration IF stated — these are used for evidence quality tagging in the final report.

- `study_design_type` — extract if the study describes: BACI (before-after-control-impact), CI (control-impact), BA (before-after), or IO (impact-only / observational). Also accept: "field trial", "field experiment", "replicated treatment", "case study", "systematic review", "meta-analysis".
- `study_duration` — extract if the study states how long monitoring or intervention was conducted (e.g. "2 years", "36 months", "multi-year").

Use `find_passage` for these exactly as for other fields:
- `field_name: "study_design_type"` — query for the methods section describing experimental design
- `field_name: "study_duration"` — query for the timeframe of the study or monitoring period

If not stated, make no call for these fields.

---

## EXAMPLES

### Example 1: Good extraction

Five `find_passage` calls:
find_passage(query="EU regulation invasive alien species union concern regulatory listing", field_name="eu_regulation_invasive_alien_species_listing", reasoning="Introduction page 1 | Legal status under EU regulatory framework")
find_passage(query="baited traps deployed population reduction percentage period", field_name="mechanical_control_swedish_funnel_traps", reasoning="Management section page 16 | Control method and quantified effectiveness")
find_passage(query="eradication success localised populations trapping pond drainage", field_name="eradication_success_small_populations", reasoning="Results page 12 | Eradication outcomes and success factors")
find_passage(query="education campaigns aquarium owners reduced introductions percentage", field_name="prevention_education_campaign_effectiveness", reasoning="Prevention strategies section page 14 | Quantified effectiveness of public awareness outreach")
find_passage(query="annual control costs per hectare invaded wetland euros", field_name="annual_management_cost_per_hectare", reasoning="Cost-benefit analysis page 18 | Financial requirements for management")

### Example 2: Good extraction (limited information)

**Document states:** "The species is subject to control measures in several European countries."

One `find_passage` call:
find_passage(query="control measures several European countries", field_name="control_measures_europe_unspecified", reasoning="Management overview page 2 | General statement about control efforts without specifics")

**Why good?** The query describes the actual content. No training-data methods added.

### Example 3: Bad extraction (impact, not management)

❌ Wrong:
find_passage(query="burrows damage irrigation systems crop losses", field_name="agricultural_damage")
**Why bad?** This is an impact (damage caused), not a management action. Belongs in Impacts category.

### Example 4: Bad extraction (research recommendation, not implemented)

❌ Wrong:
find_passage(query="further studies needed biological control natural predators", field_name="biological_control_research")
**Why bad?** This is a research recommendation for future work, not an implemented management measure.

