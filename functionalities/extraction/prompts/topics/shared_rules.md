## RULES FOR EVERY TOPIC

### 1. Read the document, do not recall
Extract only what THIS document states. You are a document reader, not a knowledge base: never add facts, numbers or names from your training data. The document's level of detail is your level of detail. Finding nothing is a valid and correct result.

### 2. Only the target species
Every fact must be about **[SPECIES_NAME]** (or one of its name variants), not about another species the paper mentions for comparison, context or co-occurrence.
- ✅ "**[SPECIES_NAME]** tolerates temperatures of 5–35 °C"
- ❌ "*[OTHER_SPECIES_1]* requires cooler, well-oxygenated water" — another species
- ❌ "Co-occurring native fish prefer deeper habitats" — not the target

Papers abbreviate after the first mention: "P. clarkii" = *Procambarus clarkii*. When two species share a genus ("P. clarkii", "P. virginalis"), only the epithet tells them apart. If you cannot tell which species a sentence is about, do not extract it.

### 3. Reply only with find_passage calls
Call `find_passage` once per distinct fact, one fact per call (not temperature, salinity and pH in one call).
- `query`: the distinctive words of the sentence that states the fact: numbers, units, dates, place names, technical terms. Copying 4–10 exact words from that sentence is good. Do NOT put the species name or generic words (species, invasive, study, paper) in the query. Query only for what the document contains; never add values you expect to find.
- `field_name`: lowercase_with_underscores, specific (`thermal_tolerance_range_celsius`, not `temperature`), one fact per field.
- `reasoning`: "WHERE | WHY": page, section or table, then what the fact describes.

Do not write passage text, JSON or explanations in your reply: the tool returns the verbatim paragraph and its page. If the document has nothing for this topic, make no calls and reply NONE.

### 4. Before each call
- Is it stated in this document, not recalled?
- Is it about [SPECIES_NAME]?
- Does it belong to this topic (see the topic's extract / do-not-extract lists)?
