# Fill types (FILL)
The script `scripts/PRXFillTypes.lua` and the file it reads, `prx_fillTypes.xml`. The silos store everything a Fed
Mods silo takes, including crops that only other maps and mods have. So the mod brings those fill types itself, but
adds only the ones the game, the map or another mod hasn't defined: their versions always win. Then it builds the
category `PRXSILO` that the silos' storages take (SILO-020).

## Loading
- **FILL-001** The script hooks the game's loading of a map's fill types (`FillTypeManager.loadMapData`) by
  appending to it: every time the game loads them, its own function runs first, with the same arguments, and then
  the script adds the mod's fill types to the same fill type manager.
- **FILL-002** It reads `prx_fillTypes.xml` from the folder the mod was loaded from, with the game's fill type schema
  (`FillTypeManager.xmlSchema`).
- **FILL-003** If that file can't be loaded, it logs the error "PRX: could not load prx_fillTypes.xml" and adds no
  fill type and no category.
- **FILL-004** When it is done it closes the file and logs "PRX: added N fill types that weren't already in the
  game", N being the number of fill types it added.

## The mod's fill types
- **FILL-010** Every fill type of the file whose name the game, the map or another mod hasn't defined yet is loaded
  with the mod's folder and name (so its paths resolve and it belongs to the mod), added and finalized, in the
  file's order.
- **FILL-011** A fill type whose name already exists is skipped: the existing one stays as it is, isn't loaded again
  and isn't counted.
- **FILL-012** A fill type entry without a name is skipped.
- **FILL-013** A fill type that fails to load, or that the manager doesn't add, isn't finalized and isn't counted;
  the ones after it still load.
- **FILL-020** The file defines these 31 fill types, in this order, with the English title (written into the file,
  so every language shows it in English), price per liter, mass per liter, maximum surface angle, bale type and
  pallet in the first table below.
- **FILL-021** All 31 are bulk types counted in liters (`$l10n_unit_literShort`), aren't shown on the price table,
  and have no seasonal price factors.
- **FILL-022** Every image, texture and pallet they use is the game's own (a `$data` or `$dataS` path): fillable
  pallets, stone pallets (shells, gravel) and the lime big bag pallet (sand). The mod ships none of them.
- **FILL-023** Each fill type looks like one of the game's fill types: it has that type's HUD icon
  (`$dataS/menu/hud/fillTypes/<icon>.png`) and its five fill plane textures (`$data/fillPlanes/<plane>_diffuse`,
  `_normal`, `_height`, `_displacement` and `distance/<plane>Distance_diffuse`), as in the second table below.

| Name | Title | Price per liter | Mass per liter | Max surface angle | Bale | Pallet |
|------|-------|-----------------|----------------|-------------------|------|--------|
| `LENTILS` | Lentils | 0.800 | 0.70 | 15 | no | fillablePallet |
| `TOBACCO` | Tobacco | 0.900 | 0.07 | 50 | yes | - |
| `FIELDGRASS` | Field Grass | 0.050 | 0.30 | 50 | yes | - |
| `BUCKWHEAT` | Buckwheat | 0.550 | 0.85 | 15 | no | fillablePallet |
| `MUSTARD` | Mustard | 0.700 | 0.60 | 15 | no | fillablePallet |
| `POPPY` | Poppy | 1.100 | 0.60 | 15 | no | fillablePallet |
| `LAVENDER` | Lavender | 0.600 | 0.07 | 50 | yes | - |
| `DRYCLOVER_WINDROW` | Clover Hay | 0.070 | 0.07 | 50 | yes | - |
| `CLOVER_WINDROW` | Clover | 0.050 | 0.30 | 50 | yes | - |
| `DRYCLOVER` | Dry Clover | 0.070 | 0.07 | 50 | yes | - |
| `DRYALFALFA_WINDROW` | Alfalfa Hay | 0.080 | 0.07 | 50 | yes | - |
| `DRYALFALFA` | Dry Alfalfa | 0.080 | 0.07 | 50 | yes | - |
| `ALFALFA_WINDROW` | Alfalfa | 0.060 | 0.30 | 50 | yes | - |
| `ALFALFA` | Alfalfa Grass | 0.060 | 0.30 | 50 | yes | - |
| `FLAX_WINDROW` | Flax Straw | 0.050 | 0.06 | 50 | yes | - |
| `SOYBEANSTRAW` | Soybean Straw | 0.040 | 0.06 | 50 | yes | - |
| `HEMP_WINDROW` | Hemp Straw | 0.060 | 0.06 | 50 | yes | - |
| `HEMP` | Hemp | 0.750 | 0.60 | 15 | no | fillablePallet |
| `SHELL` | Shells | 0.030 | 1.6 | 35 | no | stonePallet |
| `COMPOST` | Compost | 0.040 | 0.7 | 30 | no | - |
| `SAND` | Sand | 0.030 | 1.2 | 15 | no | bigBagPallet_lime |
| `GRAVEL` | Gravel | 0.040 | 1.6 | 35 | no | stonePallet |
| `DIRT` | Dirt | 0.020 | 0.7 | 30 | no | - |
| `BEANS` | Beans | 0.700 | 0.70 | 15 | no | fillablePallet |
| `PEAS` | Field Peas | 0.600 | 0.70 | 15 | no | fillablePallet |
| `LINSEED` | Linseed | 0.800 | 0.60 | 15 | no | fillablePallet |
| `SPELT` | Spelt | 0.400 | 0.78 | 15 | no | fillablePallet |
| `RYE` | Rye | 0.310 | 0.68 | 15 | no | fillablePallet |
| `TRITICALE` | Triticale | 0.320 | 0.78 | 15 | no | fillablePallet |
| `SUMMERWHEAT` | Summer Wheat | 0.340 | 0.78 | 15 | no | fillablePallet |
| `SUMMERBARLEY` | Summer Barley | 0.310 | 0.68 | 15 | no | fillablePallet |

The look of each fill type (FILL-023):

| Looks like | HUD icon | Fill plane | Fill types |
|------------|----------|------------|------------|
| soybeans | `hud_fill_soyBean` | `soybean` | LENTILS, BEANS, PEAS |
| hay | `hud_fill_dryGrass_windrow` | `hay` | TOBACCO, LAVENDER, DRYCLOVER_WINDROW, DRYCLOVER, DRYALFALFA_WINDROW, DRYALFALFA |
| grass | `hud_fill_grass_windrow` | `grass` | FIELDGRASS, CLOVER_WINDROW, ALFALFA_WINDROW, ALFALFA |
| sorghum | `hud_fill_sorghum` | `sorghum` | BUCKWHEAT |
| canola | `hud_fill_canola` | `canola` | MUSTARD, POPPY, HEMP, LINSEED |
| straw | `hud_fill_straw` | `straw` | FLAX_WINDROW, SOYBEANSTRAW, HEMP_WINDROW |
| stones | `hud_fill_stone` | `stone` | SHELL, GRAVEL |
| manure | `hud_fill_manure` | `manure` | COMPOST, DIRT |
| lime | `hud_fill_lime` | `lime` | SAND |
| wheat | `hud_fill_wheat` | `wheat` | SPELT, TRITICALE, SUMMERWHEAT |
| barley | `hud_fill_barley` | `barley` | RYE, SUMMERBARLEY |

## The PRXSILO category
- **FILL-100** The file defines one category, `PRXSILO`, with the 75 fill types below, in this order: the mod's 31
  and 44 of the game, its DLC and other mods, everything a Fed Mods silo takes.
- **FILL-101** The script creates the category `PRXSILO` (not as a base game category) and puts into it, in the
  list's order, every listed fill type that exists by then: the mod's own and those of the game, the map, the DLC
  and other mods.
- **FILL-102** A listed fill type that doesn't exist on the map is skipped without an error: bananas and coffee
  cherries (`BANANA`, `COFFEECHERRIES`) come with the Beans & Alpacas DLC and are only stored where it is installed.
  The mod defines neither of them.
- **FILL-103** If the manager doesn't create the category (no index), no fill type is put into it and the script
  still closes the file and logs its count.

```
LENTILS TOBACCO FIELDGRASS BUCKWHEAT MUSTARD POPPY LAVENDER DRYCLOVER_WINDROW CLOVER_WINDROW DRYCLOVER
DRYALFALFA_WINDROW DRYALFALFA ALFALFA_WINDROW ALFALFA FLAX_WINDROW SOYBEANSTRAW HEMP_WINDROW HEMP STONE SHELL
COMPOST SAND GRAVEL DIRT BEANS PEAS LINSEED SPELT RYE TRITICALE SUMMERWHEAT SUMMERBARLEY WHEAT BARLEY OAT CANOLA
SORGHUM SUNFLOWER SOYBEAN MAIZE SUGARBEET RICE RICELONGGRAIN GREENBEAN PEA SPINACH OLIVE SUGARCANE FORAGE_MIXING
PIGFOOD MINERAL_FEED SEEDS FERTILIZER LIME MANURE SNOW ROADSALT GRASS_WINDROW DRYGRASS_WINDROW STRAW CHAFF SILAGE
FORAGE COTTON WOODCHIPS SUGARBEET_CUT GRAPE BEETROOT CARROT PARSNIP POTATO ONION ONION_DIRTY BANANA COFFEECHERRIES
```

## Multiplayer
- **FILL-200** The script runs the same way on the server and on every client (it has no server or client check),
  from the same mod files, so every machine ends up with the same fill types. It sends no network events, adds no
  keys, actions or console commands, and writes nothing to the savegame.
- **FILL-210** On a map without lentils, a PRX extension next to a farm silo takes lentils, and a game with the Fed
  Mods silos keeps the Fed versions of the shared fill types. [manual]
