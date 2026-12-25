# Solo Crucible support for Koreans 0.9.10

Use Garrison 0.2.8 or later and start a fresh run. The client now carries an eligible local civilization into the solo scenario. Each mod needs a matching private army and a roster that the scenario can resolve. A correct flag in the picker can still lead to an English player if either side is missing.

## Rebuilding and extending this release

Use 0.9.10 as the base for future incremental releases, including any new catalog or Dominion recipe. Preserve the existing Dominion scripts, catalog cover and credits. The legacy source tree predates later incremental releases. A clean rebuild from those sources must reapply the relevant changes.

The manual packaging command in this folder takes the verified 0.9.9 ZIP and the separately prepared, tested 0.9.10 SGA. It checks both against `crucible.json`. To reproduce the package, extract `korea/korea.sga` from the 0.9.10 GitHub release or supply the identical reviewed build.

```text
python -m unittest discover
python crucible.py korea-0.9.9.zip korea.sga --out dist
```

The command packages existing inputs and does not cook game data. For a new SGA build, follow the steps below. Keep the release ZIP, game data and generated SGA outside Git.

## Agent checklist for the next civilization

1. **Start from the author's latest working package.** Verify its SHA-256, owner, root, private RaceBP, existing army references and startup roster. Keep the existing identity and standard army unchanged. Create a separate output directory. Use a new version.
2. **Prepare a private Rogue army.** Clone the mod's own standard ArmyBP with a unique, stable PBG ID. Compare the normal and Rogue armies of the matching local stock template on the same game build. Merge only the added abilities and upgrades after checking the other gameplay fields. Preserve the mod's grants and starting units. Review removals or other differences manually. On AoE IV 17.1.12465 Korea used the `chinese_ha_01` pair, with 18 added abilities and 26 added upgrades. Recompute this for each template.
3. **Bind the army.** In every RaceBP table set `race_bag/army/rogue_mode/$PBGMAP` to `army` and `$PBGNAME` to `<owner_hex>:<private_rogue_name>`. Keep the standard binding. Korea uses `korea_rogue` with ID 35619702, beside `korea_standard` with ID 35619701. Use the new mod's own names, owner and IDs.
4. **Check role lookups for the selected player.** In the installed version, inspect `rogue_poi.scar` and the objective scripts. Verify the monastery entity, monk and man-at-arms squads, wonder, capital, villagers and scout. Check age variants and reward units. Keep the age and existing combat tags. Preserve the civilization's startup assertions. No extra Game Mode is required.
5. **Check the loading flag.** The top-left banner uses `mastery_flag`. Use the original artwork, preserve the emblem, fade the right and bottom edges to transparent once, cook with alpha and verify the decoded texture. Keep the picker icon and catalog cover intact. Korea uses `ui/images/garrison/korea/presentation_011/flag_mastery.rrtex` at 1112 × 588, linear BC7, one mip.
6. **Rebuild and verify.** Store RGD members under the attribute table of contents and the texture and declaration under the data table. Regenerate the affected hashes in `garrison/civilizations.json` and the SGA hash in `garrison.json`. Check the packaged archive by reading it back. Preserve scripts and their original hashes when unchanged. Resolve each private reference by owner, full blueprint map and name. Record the changed members, new ZIP and SGA hashes.
7. **Test with Garrison 0.2.8.** Enable only the test civilization, select it explicitly in The Crucible → Standard → Contested Coastline → Easiest with perks off, then start. Confirm the human player in the setup log and SCAR Player 1 both refer to the selected race. The army at index 4 must belong to that same mod. Check for fatal SCAR errors, pick a boon, confirm the wonder objective and train a villager. Save the log session, package hashes and screenshots. Test ordinary Skirmish, later waves, POI rewards, age transitions, boon effects and a full run before claiming full compatibility. Track co-op separately.

## Korean changes and diagnosis

- Added `attrib/army/garrison/korea/korea_rogue.rgd` and linked it in `attrib/racebps/korea.rgd`. The unmodified 0.9.9 package had an empty Rogue binding. With the new army and the older client, the human player still started as English.
- The first Korean handoff then failed at `rogue_poi.scar:28` with a nil prematch resource. Added `scar_manatarms` to `squad_type_ext/squad_type_list` on both `kr_unit_manatarms_3_chi_ha_01` and `kr_unit_manatarms_4_chi_ha_01`. Retained their spearman and age tags. Choose a real equivalent for each roster.
- Corrected the starting scout `kr020_voice_59f30565666532` in default, cordoba and campaign. Its `squad_type_ext/squad_race_type_list/squad_race_type/$PBGNAME` now points to the owner-qualified Korean race instead of the donor.
- Rebuilt the mastery flag and refreshed the RaceBP hash. The change set has seven members including the added army.
- **Hotkey validation** was fixed in the authoring tools. Normalize path separators and keep both components of `hotkeys/hotkey_binding` when indexing bindings. Reducing the map to `hotkeys` caused 26 false unresolved references. All 487 distinct typed private references now resolve. No key assignments or hotkey files in the Korean mod changed.

The Korean startup test covered the Korean capital, six villagers, one scout, a boon, the wonder objective, the technology panel and training a seventh villager. One attempt ended in a graphics hang. A repeat with identical bytes reached 147 seconds and exited via the menu before the first wave. This establishes solo startup only. Check later rewards against the stock race-name and technology filters, which can miss a custom race.
