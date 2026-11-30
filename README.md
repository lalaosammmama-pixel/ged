# Automatic Quests v1.1.2 — Click Before Frames port

This project rebuilds the customized Click Before Frames input-buffer mod for Geometry Dash 2.2091 / Geode 6.1.0 (Windows x64).

Upstream source snapshot: raresdalas1009/-predictive-input-buffer, tag `qol` (commit 535984cd0431078f8acfeaefbd382316b7272891). The upstream tag's metadata says v2.76.0; the customized installed package supplied for reference says v2.76.2. This is a source rebuild from the closest public snapshot, not a claim of binary-identical v2.76.2 source.

The build reapplies the requested UI/audio customizations:
- Remove the in-level Click Before Frames watermark.
- Remove the in-level AUTO INPUTS ON label.
- Remove the Buffer button from the pause menu (F7 settings shortcut remains).
- Remove the save-ding sound and setting.
- Keep the input prediction and other gameplay logic.

Installed-mod identity: Automatic Quests v1.1.2 by glow12, ID glow12.autoquests, with the supplied Auto Claim icon.

A successful GitHub Actions run uploads the compiled Windows `.geode` package.
