# Shop entries (STORE)
How the three silo extensions appear in the shop: name, category, price, upkeep and shop image. The values live in
the `<storeData>` of `prx9000.xml`, `prx8000.xml` and `prx6000.xml`.

## Name and category
- **STORE-010** The shop lists "Pro X 9000 (PRX9000)", "Pro X 8000 (PRX8000)" and "Pro X 6000 (PRX6000)". The names
  are written into the XML, so every language shows them in English.
- **STORE-020** Their function line is the game's silo extension text (`$l10n_function_siloExtension`), which the
  game translates.
- **STORE-030** The prices are 450,000 (PRX9000), 360,000 (PRX8000) and 270,000 (PRX6000).
- **STORE-040** The upkeep (`dailyUpkeep`) is 100 (PRX9000), 80 (PRX8000) and 60 (PRX6000).
- **STORE-050** The lifetime of each is 1000.
- **STORE-060** Each has no brand (`NONE`), the species `PLACEABLE`, the store category `siloExtensions` and the shop
  rotation 0.
- **STORE-070** Each is in the build menu under Buildings > Silo Extensions: brush type `placeable`, category
  `buildings`, tab `siloExtensions`.

## Images
- **STORE-100** Each shows its own shop image, `store_prx9000.dds`, `store_prx8000.dds`, `store_prx6000.dds`:
  512x512, BC7 (a DX10 header, DXGI format 98), without mipmaps, as GIANTS' ModHub guidelines want.
- **STORE-110** The shop images and the mod icon show the silos with their machinery on a charcoal background.
  [manual]
