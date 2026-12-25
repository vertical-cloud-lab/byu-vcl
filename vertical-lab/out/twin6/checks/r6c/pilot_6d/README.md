# Round 6d's pilot, as it ran (twin tree `895a2d7`, commit `afdedc4`, PR 427, 2026-12-09)

Moved here by round 6e (2026-12-09), whose pilot (`../pilot.py`, the same script with round 6e's runs: the two
sizings of the consumables and the switch `cold`) writes `../pilot.jsonl`, `../pilot.md`, `../pilot_rows.jsonl.xz` and
`../pilot_summary.json`. These are round 6d's own files, unchanged, with copies of the two scripts as they were
(`pilot.py`, `pilot_table.py`): notes section 15 reads from them, and round 6e's planning rates for the consumables
(`twin/round6c.py` `CONS_USE`) come from `pilot_rows.jsonl.xz` here (`../../r6e/cons_use.py`). Everything is
simulated.
