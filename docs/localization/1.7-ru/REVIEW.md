# Russian localization review for Hardcore SK 1.7

Review branch **codex/hsk-russian-localization-1.7** includes [HSK Alpha d3e6faa251](https://github.com/HardcoreSK/Hardcore-SK/commit/d3e6faa251c49eb01b1899fa4203d7c437e8980e). The earlier Androids, Childhood Backstories, HSK Autosort and WVC Work Modes fixes already exist in d3e6faa251. [Russian PDF report](hsk-russian-localization-1.7-dark.pdf)

## What changed against Alpha

**9,346 English-to-Russian entries** cover 7,081 distinct source strings. **112 corrections to existing Russian entries** include 34 templates from mod XML with 38 restored numbered arguments. These counts describe the branch.

| Mutually exclusive group | Entries | Evidence |
| --- | ---: | --- |
| English to Russian | 9,346 | 2,922 keyed and 6,384 definition/list entries in the supplement, 17 late fields, 5 generation rules, 18 Wooden Weapon Recycling entries |
| Restored numbered arguments | 34 | Among migrated mod strings, 30 templates regained one argument and 4 regained two |
| Other mod Russian corrections | 39 | 28 Rimatomics, 8 Need Bar Overflow, 3 object and resource name templates |
| Guarded Russian replacements | 39 | [KeyedCorrections.json](../../../Compatibility/KeyedCorrections.json) |
| Excluded from the translation count | 197 | 91 missing source values, 105 other results without Cyrillic, one mixed-language late field |
| **Total** | **9,655** | 9,520 addon XML entries + 135 compatibility strings |

Count one key, field, list element or replacement per entry. Match English source records containing Latin letters and no Russian letters to results containing Russian letters. Include names, units and generation rules. Count distinct inputs by exact source string. This measures translation pairs, not unique sentences or the number of English strings visible in any one save.

[Compatibility rules](../../../Compatibility/DefInjectionRepairs.json) cover 3,989 translation field entries for inactive definitions, 255 obsolete fields and 27 duplicates. These 4,271 configured cases are separate from translated strings and do not measure runtime hits. The 135 compatibility strings include 112 guarded Russian fixes, 17 English late fields, 5 English rules and one mixed-language field.

## Runtime corrections against Alpha

The addon applies all 73 mod corrections in memory. All 19 original mod files now match Alpha byte for byte. It also suppresses the obsolete Mosquito.tools.head.label binding without changing Core SK. The new Work Tab translations are used as supplied by Alpha.

| Mod | Modified Russian entries |
| --- | ---: |
| Rimatomics | 30 |
| Need Bar Overflow | 24 |
| Combat Extended | 6 |
| Planning Extended | 5 |
| Dubs Bad Hygiene | 3 |
| Layered Atmosphere and Orbit | 2 |
| Core SK | 1 |
| Rename Everything! | 1 |
| Rimefeller | 1 |

## Examples added by the supplement

| Package | Key | English source | Russian |
| --- | --- | --- | --- |
| Vanilla Expanded Framework | VEF_ControlledBlinking.label | controlled blinking | управляемая телепортация |
| Vanilla Vehicles Expanded | VVE_Acceleration.label | acceleration | ускорение |
| Vehicle Framework | DisassembleVehicle.label | Disassemble Vehicle | Разобрать транспорт |
| Prepare Landing (Continued) | PrepareLandingShortcuts.description | Shortcuts for the PrepareLanding Mod. | Горячие клавиши мода PrepareLanding. |
| Prepare Landing (Continued) | PLCOORDWIN_OriginPoint | Origin Point [0°, 0°] | Начало координат [0°, 0°] |
| Stratum | SolarWeb-Stratum-BuildCustomRoof.reportString | installing roof. | установка крыши. |
| Core | Human.hediffGivers.37.letterLabel | Bipolar disorder | Биполярное расстройство |
| Dubs Bad Hygiene | BladderRateD.tip | How fast bladder need decreases | Как быстро наполняется мочевой пузырь |
| TD Find Lib - Continued | Category_devmode.label | Dev/Cheat options | Параметры разработчика и читы |
| TD Find Lib - Continued | Query_CanDesignate.label | can designate | можно отдать приказ |
| HSK | MalariaBite.deathMessage | {0} has been bitten to death. | {0} был искусан до смерти. |
| Core SK | HerbalTea.ingestible.ingestCommandString | Take {0} | Принять {0} |
| Core SK | SK_AlcoholHigh_BadQuality.labelNoun | drunkenness | опьянение |
| Vanilla Vehicles Expanded | VVE_Nauticals.symbolPacks.0.adjective | nautical | морской |

## Package breakdown

The addon XML contains 9,324 English-to-Russian entries including 18 Wooden translations. Of the remaining 9,306, 8,090 match 105 package IDs. The other 1,216 entries lack a unique package attribution. The 22 late or rule translations and 18 recycling translations are counted separately.

| Package | ID | English-to-Russian entries |
| --- | --- | ---: |
| Core SK | `skyarkhangel.hsk` | 1262 |
| HSK more content | `arpomo6.hmc.project` | 1114 |
| Vanilla Expanded Framework | `oskarpotocki.vanillafactionsexpanded.core` | 887 |
| Vanilla Vehicles Expanded | `oskarpotocki.vanillavehiclesexpanded` | 760 |
| Vehicle Framework | `smashphil.vehicleframework` | 693 |
| Combat Extended | `ceteam.combatextended` | 642 |
| Vanilla Vehicles Expanded - Tier 3 | `oskarpotocki.vanillavehiclesexpandedtier3` | 464 |
| Prepare Landing (Continued) | `m00nl1ght.unofficialupdates.preparelanding` | 291 |
| Stratum | `solarweb.stratum` | 178 |
| Cybernetic Organism and Neural Network | `doug.conn` | 173 |
| Core | `ludeon.rimworld` | 158 |
| Dubs Bad Hygiene | `dubwise.dubsbadhygiene` | 106 |
| Anomaly | `ludeon.rimworld.anomaly` | 90 |
| TD Find Lib - Continued | `memegoddess.tdfindlib` | 88 |
| HSK kebab tweaks | `kebabebak.hsk.kebab.tweaks` | 75 |
| Map Preview | `m00nl1ght.mappreview` | 72 |
| Odyssey | `ludeon.rimworld.odyssey` | 72 |
| Dubs Mint Menus | `dubwise.dubsmintmenus` | 67 |
| Rimatomics++ | `nachotoast.rimatomicsplusplus` | 67 |
| Toggleable Overlays | `owlchemist.toggleableoverlays` | 57 |
| Character Editor | `void.charactereditor` | 56 |
| Allow Tool | `unlimitedhugs.allowtool` | 50 |
| RimThemesLite | `skyarkhangel.rimthemeslite` | 48 |
| Rimatomics | `dubwise.rimatomics` | 43 |
| Adaptive Storage Framework | `adaptive.storage.framework` | 40 |
| Skynet | `skyarkhangel.skynet` | 39 |
| HMC bizarre materials | `arpomo6.hmc.bizmat` | 35 |
| HSK Vehicles Bridge | `blakil.hsk.vehiclesbridge` | 29 |
| Locks | `avius.locks` | 27 |
| Defensive Positions | `unlimitedhugs.defensivepositions` | 24 |
| Cybranian - Diseases+ | `dimonsever000.diseasesplus.specific` | 22 |
| Biotech | `ludeon.rimworld.biotech` | 19 |
| Androids | `chjees.androids` | 18 |
| Core SK - Mods Module | `hsk.module.mods` | 16 |
| Rimefeller | `dubwise.rimefeller` | 16 |
| Time Bombs | `glucocorticoid.timebombs` | 16 |
| While You Are Nearby | `puremj.mjrimmods.whileyouarenearby` | 16 |
| HSK More Balance: Economy and Resources | `linya.hskmorebalance.core` | 14 |
| Follow Me | `fluffy.followme` | 13 |
| Quarry | `ogliss.thewhitecrayon.quarry` | 13 |
| Geological Landforms | `m00nl1ght.geologicallandforms` | 11 |
| WVC - Work Modes | `wvc.sergkart.biotech.moremechanoidsworkmodes` | 11 |
| Backup Power (Updated) | `mersid.backuppowerupdated` | 10 |
| Cybranian - Events Lite | `dimonsever000.events.specific` | 10 |
| Numbers | `mehni.numbers` | 9 |
| SeedsPlease | `notfood.seedsplease` | 9 |
| Craftable Serum HSK | `elldar.craftableserum` | 8 |
| Colonists Are Not Zergling | `grimoireofalice.colonistsarenotzergling` | 7 |
| Core SK - DLC Module | `skyarkhangel.hsk.dlc` | 7 |
| Minerals | `zacharyfoster.minerals` | 7 |
| Raid Extension | `sr.modrimworld.raidextension` | 6 |
| RT_Fuse_SK | `ratys.rtfuse` | 6 |
| Set Up Camp | `alias.setupcamp` | 6 |
| Animal Tab | `fluffy.animaltab` | 5 |
| Common Sense | `avilmask.commonsense` | 5 |
| Factional War | `sr.modrimworld.factionalwarcontinued` | 5 |
| Scattered Flames | `owlchemist.scatteredflames` | 5 |
| Snap Out! | `weilbyte.snapout` | 5 |
| Camera+ | `brrainz.cameraplus` | 4 |
| Humanoid Alien Races | `erdelf.humanoidalienraces` | 4 |
| Settlement Threats (HSK) | `rimmodding.settlementthreats` | 4 |
| Simple sidearms | `petetimessix.simplesidearms` | 4 |
| Tech Advancing | `ghxx.techadvancing` | 4 |
| AssortedTweaks | `thelonetec.assortedtweaks` | 3 |
| Dynamic Trade Interface | `zeracronius.dynamictradeinterface` | 3 |
| Ideology | `ludeon.rimworld.ideology` | 3 |
| Misc. Training (no Task) | `haplo.miscellaneous.trainingnotask` | 3 |
| Moonlight | `owlchemist.moonlight` | 3 |
| Need Bar Overflow | `amch.needbaroverflow` | 3 |
| Outfit Stands Plus | `khamenman.outfitstandsplus` | 3 |
| Better Workbench Management | `falconne.bwm` | 2 |
| Clothing Sorter | `mlie.clothingsorter` | 2 |
| Darkest night SK | `skyarkhangel.darkestnight` | 2 |
| HSK Autosort and Mod Assistant | `dimonsever000.modindicator.specific` | 2 |
| HSK More Balance: Quests and Events | `linya.hskmorebalance.quests` | 2 |
| HSK More Info | `glucocorticoid.hskmoreinfo` | 2 |
| HugsLib | `unlimitedhugs.hugslib` | 2 |
| Layered Atmosphere and Orbit | `mrhydralisk.layeredatmosphereorbit` | 2 |
| Medical Tab | `memegoddess.medicaltab` | 2 |
| Research Tree SK | `qwerty19106.researchtreesk` | 2 |
| RT_SolarFlareShield_SK | `ratys.rtsolarflareshield` | 2 |
| Useful Marks | `andromeda.usefulmarks` | 2 |
| [KV] More Trait Slots [1.4] | `moretraitslots.kv.rw` | 1 |
| [sbz] Fridge | `sbz.neatstoragefridge` | 1 |
| Animals are fun! | `colossalfossil.animalsarefuncontinued` | 1 |
| Childhood Backstories | `zylle.childboodbackstories` | 1 |
| Choose Your Medicine | `kopp.chooseyourmedicine` | 1 |
| Combat Extended - Extended Loadout | `pirateby.ce.extendedloadout` | 1 |
| Ctrl F - Continued | `memegoddess.ctrlf` | 1 |
| Custom Prisoner Interactions | `mlie.customprisonerinteractions` | 1 |
| Cybranian - Elderhood Backstory | `dimonsever000.elderhoodbackstory` | 1 |
| Cybranian - Faction Interface | `dimonsever000.factioninterface.specific` | 1 |
| Cybranian - Ideology Virtues | `dimonsever000.ideologyvirtues` | 1 |
| Cybranian - Social Interface | `dimonsever000.socialinterface.specific` | 1 |
| Favourites! | `xeonovadan.rimworldfavourites` | 1 |
| Haul Explicitly Reborn | `likeafox.haulexplicitly` | 1 |
| HSK kebab limits | `kebabebak.hsk.kebab.limits` | 1 |
| ModDiff | `name.krypt.rimworld.moddiff` | 1 |
| Non uno Pinata (don't drop items) | `avilmask.nonunopinata` | 1 |
| Rename Everything! | `mlie.xndrenameeverything` | 1 |
| Roo's Painting Expansion | `rooboid.paintings.ex` | 1 |
| RPG Style Inventory Revamped | `sandy.rpgstyleinventory.avilmask.revamped` | 1 |
| Survival Tools Lite | `skyarkhangel.survivaltoolslite` | 1 |
| Vehicles CE Overhaul | `blakil.vehiclesceoverhaul` | 1 |
| World Map Beautification Project | `zal.wmbp` | 1 |

## Review files

- [All 112 Russian corrections and one suppressed binding](RATIONALE.ru.md)
- [Russian supplement](../../../Mods/Local-HSK-Russian-Supplement)
- [Wooden Weapon Recycling](../../../Mods/HSK-WoodenWeaponRecycling)
- [External Settlement Threats suggestions](settlement-threats-reviewed-strings.json) are excluded from the branch totals.

## Addon validation on d3e6faa251

Validation results for the standalone package are recorded in ADDON-VALIDATION.md. The test uses original Alpha files and enables the addon in a copied Russian profile. The installed game profile and existing saves are not used for gameplay validation.

[Download the ready-to-install addon ZIP](downloads/HSK-Russian-Addon.zip). [SHA-256 checksum](downloads/HSK-Russian-Addon.zip.sha256). The source revision is recorded in build-manifest.json inside the archive.
