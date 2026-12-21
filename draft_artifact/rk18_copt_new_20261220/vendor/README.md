# Vendored Splight implementation snapshot

- Source repository: https://github.com/RanRanii/Splight_figure_generate
- Source commit: 96bb1dc35b2399042cf381b810700cd6e49aa94c
- Source path: Splight_implement_py/enc.py
- Source Git blob: a3a68821bfabf775f571db79d6895c068bcbb661
- Current vendored file SHA-256: 5308c1fecff2646e096f7a273af11324513f065d9c48d5d74d14b4e6d9f79fa0
- The corrected V-03 run recorded a different historical SHA-256: feeeaf368c0634b606221f00360d9bae7fba6e2ea6a16abbe68115bfe39d8867. The historical file bytes were not found in the connected repositories or prior project records.
- Before V-03-A/B counting, the new runner replays all 2,048 archived corrected-V-03 witnesses, compares all four 22-round key-schedule traces and both projections, and checks that both key-schedule S-box input positions cover all 16 nibble values.
- This is a behavioral regression over the archived witness set, not byte-for-byte source identity or a formal proof of equivalence over all 2^128 master keys.
- The source snapshot is for reproducibility; the original implementation repository is not modified.
