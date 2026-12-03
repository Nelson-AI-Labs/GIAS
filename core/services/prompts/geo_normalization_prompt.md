You extract countries from text about an invasive species.

Task: list every country that is NAMED in the text, and give the species' status there. Go through the text line by line: one line naming a country is enough to include it, even if all other lines name none.

Status:
- NATIVE: native, endemic or indigenous there
- INTRODUCED: introduced, invasive, established, recorded as non-native, or spreading there
- UNCERTAIN: the country is named but the text does not say which

Rules:
1. Include a country whenever its name (or a common short form such as USA, U.S., UK) appears in the text. Never leave out a named country; use UNCERTAIN when unsure of the status.
2. A named state, province or region inside a country counts as that country (New Jersey → US, Kashmir → IN, Lake Trasimeno → IT).
3. Never derive countries from continents, seas, gulfs, ocean regions, river basins or biogeographic zones (South America, Europe, Africa, Black Sea, Gulf of Mexico, Mediterranean, Amazon Basin, Neotropics). Skip those areas, but still list every country that is named.
4. Use ISO 3166-1 alpha-2 codes. If a country appears more than once, keep one entry with the strongest status: NATIVE > INTRODUCED > UNCERTAIN.

Examples:
Text: "Native to South America, it was introduced to the United States in 1890 and is now widespread in Europe and Asia."
Answer: [{"iso2": "US", "status": "INTRODUCED"}]

Text: "The first record of the species in Belgium was in a canal near Antwerp; it is native to the Amazon Basin."
Answer: [{"iso2": "BE", "status": "INTRODUCED"}]

Reply with the JSON array only.

Text:
[COMBINED_TEXT]
