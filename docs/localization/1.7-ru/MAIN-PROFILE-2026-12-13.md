# Main-profile runtime verification — 2026-12-13

## Scope

RimWorld 1.7.5028 rev893 / HSK 1.7.12114, main default user profile, Russian language, 183 active mods. `local.hsk.russian.supplement` was last. A fresh `-quicktest` map was generated. Existing saves were not loaded or overwritten. Mod configuration hash and existing save names, sizes and modification times remained unchanged.

## Fixed

- **136 effective translation bindings:** 128 seed label/description fields now use `SeedsPlease.SeedDef`; eight alien race label/description fields now use `AlienRace.ThingDef_AlienRace`. Parent `ThingDef` injections were overwritten by later subtype packages. All moved XML values are unchanged. [Every affected key](../../post-cards/README.md#inherited-types).
- Added Harmony's Workshop dependency link to `About.xml`, removing its missing-download-link warning.
- Regenerated catalog paths and review documentation. Translation counts and wording did not change. The existing PDF's before/after text remains applicable; this report covers the new runtime binding correction.

## Runtime results

| Check | Result |
| --- | ---: |
| Effective text checks | 9,650 |
| Matches after newline normalization | 9,615 |
| Expected recipe descriptions with appended Russian product lists | 35 |
| Unexpected mismatches, missing values or inspection exceptions | 0 |
| Previously shadowed fields now effective | 136 / 136 |
| General load errors | 0 |
| DefInjected translation errors | 0 |
| Missing keyed translations | 0 |
| Argument-count warnings retained in language report | 406 |

A temporary diagnostic assembly read actual loaded definitions and keyed values inside the game. It was removed after testing and is not included in releases. Runtime assertions are not counts of new translations.

## Log comparison and visible checks

The fixed main-profile run logged the same **10 ERROR messages** as a separate startup baseline with the addon disabled: eight missing Vulkan SDK layer JSON paths and two HSK More Balance `PatchOperationFindMod(Stratum)` failures. **No additional ERROR messages** appeared during the observed fixed run. The baseline covered startup, not the same generated map; warning differences are not evidence of addon regressions. Existing HSK pack warnings remain outside this addon's fixes.

The actual game UI was inspected: Russian research tree, Life Lessons lesson plans, subject list and self-study instructions. The fresh map advanced from 06:00 to 12:00 while colonists moved. Generated screenshots of the map, research tree and learning screen, raw logs, runtime values and diagnostic source were retained locally under `Reports/HSK-Russian-Localization/2026-12-13-main-profile`.

## Limits

This verifies startup, effective localization and a short fresh-map session on the stated main profile. It does not establish long-campaign stability or every optional mod combination. Save/reload was not verified. The automated visual helper stopped before its proficiency-tree step because colonists had not spawned at that frame; manual visual checks followed. Its planned 5,000-tick completion was not reached or claimed. This diagnostic failure was caught and is not shipped addon behavior. The game log is not warning-free; 406 language argument-count warnings remain.
