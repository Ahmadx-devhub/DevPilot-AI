# Changelog

## v1.1

- Proposed corrected code is visible immediately below the diagnosis.
- Native clipboard copy, exact Python file download and load-into-editor action.
- Explain fix panel displays the Fixer Agent's rationale and change list.
- Review feedback and refinement instruction in the same report.
- Generate follow-up fix starts a consented Live Groq workflow from the previous patch. It keeps the original expected behavior and saves a separate child report.
- More focused editor/report layout, code panel, action hierarchy and compact header.
- Prompt changes prioritize the requested contract, avoid unrelated refactoring and distinguish actual defects from optional enhancements.
- Existing v1.0 SQLite reports remain compatible.
- New tests cover direct-code display, loading proposals, follow-up transport, consent, preserved requirements and session linkage.

No credentials required for the offline demo. Live Groq requests and real Docker execution remain opt-in.
