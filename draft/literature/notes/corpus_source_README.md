# Splight Boomerang Literature Corpus

## Corpus status

- Acquisition date: 2026-09-08; supplement: 2026-09-10
- Records: 21
- Valid PDFs: 21
- Abstract-only TXT: 0
- Metadata-only TXT: 0
- Local project PDFs copied: 5
- Open versions downloaded: 13
- User-supplied PDFs: 3

Every PDF passed the following checks:

1. the first five bytes are `%PDF-`;
2. Poppler `pdfinfo` or `pypdf` can read a positive page count;
3. text can be extracted from the first two pages;
4. representative first pages from the original four methodological groups were rendered and visually checked; the supplementary #21 was additionally checked through full-text extraction and its key method/DDT pages.

## Inventory

| # | Local file | Format/pages | Acquisition source | Status |
|---:|---|---:|---|---|
| 1 | `01_Splight_A_Lightweight_Block_Cipher_for_Resource-Constrained_Embedded_Devices.pdf` | PDF/14 | Existing project PDF | Verified |
| 2 | `02_The_Boomerang_Attack.pdf` | PDF/15 | User supplied | Verified |
| 3 | `03_Boomerang_Connectivity_Table.pdf` | PDF/32 | <https://eprint.iacr.org/2018/161.pdf> | Verified |
| 4 | `04_Boomerang_Connectivity_Table_Revisited.pdf` | PDF/24 | <https://eprint.iacr.org/2019/146.pdf> | Verified |
| 5 | `05_Boomerang_Switch_in_Multiple_Rounds.pdf` | PDF/28 | <https://d-nb.info/1206672064/34> | Verified |
| 6 | `06_Feistel_Boomerang_Connectivity_Table.pdf` | PDF/32 | ToSC article 8568 | Verified |
| 7 | `07_Catching_the_Fastest_Boomerangs.pdf` | PDF/26 | <https://eprint.iacr.org/2021/020.pdf> | Verified |
| 8 | `08_Improved_Rectangle_Attacks_on_SKINNY_and_CRAFT.pdf` | PDF/56 | <https://eprint.iacr.org/2020/1317.pdf> | Verified |
| 9 | `09_Automated_Search_Oriented_to_Key_Recovery.pdf` | PDF/43 | <https://eprint.iacr.org/2021/656.pdf> | Verified |
| 10 | `10_Throwing_Boomerangs_into_Feistel_Structures.pdf` | PDF/33 | Existing project PDF | Verified |
| 11 | `11_Automatic_Search_of_Rectangle_Attacks_on_Feistel_Ciphers.pdf` | PDF/28 | ToSC article 9716 | Verified |
| 12 | `12_Key_Guessing_Strategies_for_Linear_Key-Schedule_Algorithms.pdf` | PDF/59 | <https://eprint.iacr.org/2021/856.pdf> | Verified |
| 13 | `13_Revisiting_Related-Key_Boomerang_Attacks_on_AES.pdf` | PDF/23 | <https://eprint.iacr.org/2022/725.pdf> | Verified |
| 14 | `14_Probabilistic_Extensions_One-Step_Framework.pdf` | PDF/38 | <https://eprint.iacr.org/2024/344.pdf> | Verified |
| 15 | `15_Optimizing_Rectangle_and_Boomerang_Attacks.pdf` | PDF/61 | <https://eprint.iacr.org/2024/1197.pdf> | Verified |
| 16 | `16_Improved_Search_of_Boomerang_Distinguishers_for_Generalized_Feistel.pdf` | PDF/27 | Existing project PDF | Verified |
| 17 | `17_Improved_Method_to_Search_for_Boomerang_Distinguishers.pdf` | PDF/25 | User supplied | Verified |
| 18 | `18_AutoDiVer.pdf` | PDF/43 | <https://eprint.iacr.org/2025/185.pdf> | Verified |
| 19 | `19_Improved_Search_Models_of_Boomerang_Distinguishers_LILLIPUT.pdf` | PDF/14 | Existing project PDF | Verified |
| 20 | `20_Related-Key_Boomerang_Attacks_on_HALFLOOP.pdf` | PDF/15 | Existing project PDF | Verified |
| 21 | `21_Practical_weak-key_attack_against_full-round_Loong.pdf` | PDF/21 | User supplied | Verified; close-read |

## Reading priority for Splight

1. Target and Feistel search core: #1, #6, #10, #11, #16, #19.
2. Probability and switch modeling: #3, #4, #5, #7.
3. Key-recovery-oriented search: #8, #9, #12, #14, #15.
4. Related-key feasibility and nonlinear key schedules: #13, #18, #19, #20.
5. Key-conditioned double-S-box and weak-key modeling: #21, then #18 for key-condition verification.
