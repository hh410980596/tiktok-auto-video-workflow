# Changelog

## [0.3.0] - 2026-12-26

### Changed

- Repositioned the repository from a Vietnam-only workflow to a TikTok-wide video-editing workflow.
- Renamed the GitHub repository to `tiktok-auto-video-workflow`.
- Added [docs/market-adaptation.md](docs/market-adaptation.md): what to replace when changing market, language or category.
- Generalized README / README.en / playbook / quickstart / safety / templates; Vietnam and children skincare are now clearly labelled as the worked example.
- No script logic changes; only wording in `scripts/check_env.py` and the font downloader user agent.

## [0.2.0] - 2026-12-26

### Added

- 11 core Python scripts in `shared_scripts/`, selected from the author's WorkBuddy export:
  `index_media.py`, `make_sheets.py`, `fine_sheet.py`, `export_clip.py`, `tts_vi.py`,
  `tighten_audio.py`, `export_jianying.py`, `render_viral.py`, `qa_summary.py`,
  `make_cover.py`, `version_ledger.py`.
- [docs/scripts.md](docs/scripts.md): script inventory, minimal job_spec shape, verification scope and known gaps.
- [requirements.txt](requirements.txt) for the bundled scripts.
- macOS smoke tests on a synthetic 4s clip (index, sheets, clip export, TTS, draft/final render, QA, cover, ledger, Jianying draft).

### Changed

- README / quickstart / script contract now describe the included scripts instead of claiming `shared_scripts/` is empty.
- `shared_scripts/README.md` rewritten for the new status.

### Notes

- Documented limits: `render_viral.py` outputs 30fps, does not apply `speed` / `crop_x` / `crop_y` / grading;
  `export_jianying.py` supports only Jianying 5.9; `tts_vi.py` does not auto-select accent from `dialect`.
- Not published: batch-specific helper scripts and `.tmp` scripts that contain competitor handles / IDs,
  internal batch data or hard-coded old-batch paths.
- `tighten_audio.py` Whisper transcription was not re-run; no real-footage end-to-end test was performed.

## [0.1.0] - 2026-12-26

### Added

- Initial public release of the TikTok Shop Vietnam three-station AI video workflow.
- [docs/workflow-playbook.md](docs/workflow-playbook.md): source-of-truth playbook.
- [docs/quickstart.md](docs/quickstart.md): environment check, installs and startup prompts.
- [docs/script-contract.md](docs/script-contract.md): minimal CLI contract for shared scripts.
- [docs/safety-and-compliance.md](docs/safety-and-compliance.md): compliance and safety notes.
- Handoff templates for shot requirements, A/B scripts, media list, reshoot list, product profile, slang bank and version ledger.
- `scripts/check_env.py` (read-only environment check) and `scripts/fetch_fonts.py` (Be Vietnam Pro downloader).
- CONTRIBUTING, SECURITY, issue templates and pull request template.

### Notes

- Repository is a documentation and template release — pipeline scripts are not bundled.
- Adapted from the author's original workflow document (revision 11, exported 2026-12-26).
