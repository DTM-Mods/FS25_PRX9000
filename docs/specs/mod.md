# Mod package (MOD)
What modDesc.xml tells the game about the mod, how the descriptions and the README tie to the store data, and what
the built zip contains. The mod adds three silo extensions (PRX9000, PRX8000, PRX6000) and one script that brings
the fill types they store.

## modDesc
- **MOD-010** The mod list shows the title "Pro X (PRX) Silo Extensions Pro Edition" (German "Pro X (PRX)
  Silo-Erweiterungen Pro Edition") and the author "DTM Mods, PropaineX".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_prx9000.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod adds exactly three store items, in this order: `prx9000.xml`, `prx8000.xml`, `prx6000.xml`.
- **MOD-060** modDesc loads one script, `scripts/PRXFillTypes.lua`, as an extra source file. It lists no fill types,
  fill type categories, specializations, placeable types, input bindings or actions of its own: the game never
  reads `prx_fillTypes.xml` by itself, only the script does (FILL-002). Its only texts are the 31 fill type titles
  (FILL-024), in modDesc.xml itself, with no l10n folder.

## Description
- **MOD-100** The English and the German description start with GIANTS' placeable template for each silo, PRX9000,
  PRX8000 and PRX6000 in this order: the shop name on its own line, then category, price and monthly upkeep, with an
  empty line between the silos.
- **MOD-110** The template's figures match the store data: English "Silo Extensions", "$450,000", "$360,000",
  "$270,000" and "Monthly upkeep: $100", "$80", "$60"; German "Siloerweiterungen", "450.000 €", "360.000 €",
  "270.000 €" and "100 €", "80 €", "60 €". The upkeep figure is the store item's `dailyUpkeep` (STORE-040).
- **MOD-120** Both descriptions give each silo's capacity as its storage capacity in the placeable XML (English
  "PRX9000: 10,000,000 L", "PRX8000: 8,000,000 L", "PRX6000: 6,000,000 L"; German with dots) and its wall height
  (32 m, 25.6 m, 19.2 m; German 32 m, 25,6 m, 19,2 m), and say all three are 18 m wide.
- **MOD-130** Both descriptions end with the changelog of the current version: its first line is "Changelog
  <version>:" with the version in modDesc.xml.
- **MOD-140** No modder name (PropaineX, Fennell) appears in the descriptions or in the texts of the placeable XML
  files; the author field is the only place.

## README
- **MOD-150** The README's table lists PRX9000, PRX8000 and PRX6000 with the walls, capacity and price of the
  description: capacity and price match the storage capacity and the store price of each placeable XML, and the
  wall heights match the description's.
- **MOD-160** The README says the silos are all 18 m wide and are in the shop under Buildings > Silo Extensions
  (STORE-070).
- **MOD-170** The README's tagline gives the largest capacity, "up to 10,000,000 L", the PRX9000's storage
  capacity (SILO-030).
- **MOD-175** The README's "Patch notes" section shows the current version: its first entry's heading starts with
  the version in modDesc.xml, its points are those of that version in `PATCH_NOTES.md`, and it links to
  `PATCH_NOTES.md` for the full history.

## ModHub page
- **MOD-180** The ModHub upload page `modhub/README.md` gives the English and German title of modDesc.xml and the
  English and German description of modDesc.xml without its changelog, word for word, and names the author of
  modDesc.xml.
- **MOD-190** The ModHub page's Version field is the version in modDesc.xml, its four numbers each in a code span
  (`` `1` `7` `3` `5` `` for 1.7.3.5).

## Patch notes and developer notes
- **MOD-230** `PATCH_NOTES.md` lists the versions newest first, and its first version heading is the version in
  modDesc.xml.
- **MOD-240** Wherever `PATCH_NOTES.md` or the README count the fill types the mod brings ("N fill types"), N is
  31, the number `prx_fillTypes.xml` defines (FILL-020); the 71 (later 75) crops and products the silos take
  (FILL-100) are counted as crops and products, not as the mod's fill types.
- **MOD-250** `docs/concrete-pad-parallax.md` agrees with the patch notes of 1.7.2.0: the build was checked in the
  running game on 2026-11-14; it doesn't call the build untested.

## The zip
- **MOD-200** The build's zip is named `FS25_PRX9000.zip`: build.yml sets no `zip-name`, so the build uses the
  repository's name, and the README's installation text names that file.
- **MOD-210** Every file that modDesc, the three placeable XML files and the three i3d files load from the mod (not
  from `$data`) exists and goes into the zip: the script, `prx_fillTypes.xml`, the placeable XML files, the models
  and their `.shapes` files, the shop images, the icon and every texture.
- **MOD-220** The seven machinery textures that are copies of others (`bolt_normal`, `dark_normal`, `rubber_normal`,
  `yellow_normal`, `dark_specular`, `rubber_specular`, `yellow_specular`) are left out of the zip by `.modignore`,
  and no model loads them: the models use `blue_normal.dds` and `blue_specular.dds` in their place.
