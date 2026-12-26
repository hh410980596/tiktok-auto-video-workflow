# AGENTS.md

This repository is a documentation-first **three-station agent workflow** for TikTok Shop Vietnam short videos.

## If the user asks you to run the workflow

1. Read `docs/workflow-playbook.md` in full, then `docs/quickstart.md`.
2. Confirm the user is assigning exactly one station (`工位 1 / 2 / 3`) for this session and obey its boundary.
3. Do not handle more than one station in a session. Do not jump from station 1 to station 2 to station 3 in one conversation.
4. Respect the handoff files and the manual gates: get the user's confirmation at each gate before writing final handoffs, exporting, or rendering.
5. Never move, rename or overwrite `<RAW_MEDIA_ROOT>` source footage. Never print hundreds of lines of CSV / ffprobe JSON into the conversation.
6. Never hard-code API keys. Never commit client media or private product data.
7. If `shared_scripts/` is empty, generate only the current station's scripts following `docs/script-contract.md`; run `python -m py_compile` first.

## If the user asks you to improve this repository

Follow `CONTRIBUTING.md`. Keep the documentation and template changes consistent with the manual. Do not add real footage, secrets, or fake benchmark claims.
