<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/patch-notes.jpg" alt="Patch notes" width="100%">
</p>

# Patch notes

## 1.7.3.5

- Fixed: the 31 fill types the mod adds (lentils, tobacco, clover hay, ...) showed their English names in every language; they are now texts of the mod, in English and German.
- Fixed: the mod's hook on the game's fill type loading (FillTypeManager.loadMapData) now passes the game's own result on instead of dropping it.

## 1.7.3.4

- Description in GIANTS' ModHub layout (category, price, upkeep or hotkeys at the top).
- Shop images without mipmaps, as ModHub wants.

## 1.7.3.3

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

## 1.7.3.2
- Meets the GIANTS ModHub checks (TestRunner): textures, icon and modDesc brought up to date.

## 1.7.3.1 - 2026-11-13 - Author name

- The author now shows as **DTM Mods, PropaineX** in the mod list.

## 1.7.3.0 - 2026-11-11 - Onions, bananas and coffee

- PRX9000, PRX8000 and PRX6000 now also store onions (clean and dirty), bananas and coffee cherries. The silo crop list matches the Fed Mods silos again (75 crops).
- Bananas and coffee cherries come with the Beans & Alpacas DLC; on maps without them they're simply skipped.
- Checked in the running game (2026-11-14).

## 1.7.2.0 - 2026-11-11 - Concrete stays attached to the foundation

- Fixed the concrete foundation texture sliding as you walk or turn around PRX9000, PRX8000 and PRX6000. An unused texture channel was enabling a depth effect on the flat concrete.
- Preserved the improved concrete appearance from 1.7.1.0, including its surface detail and corrected edge scale. Silo models, storage capacities and prices are unchanged.
- Updated the texture conversion tools to prevent RGB normal maps from accidentally enabling this effect again.
- Validation: confirmed in GIANTS Editor 10.0.14 with matched camera renders; all normal-map RGB pixels and all 12 mip levels are preserved. Checked in the running game on 2026-11-14.

## 1.7.1.0
- Fixed: the concrete foundation pad shimmered and crawled as you walked up to it, as if the texture were sliding across it. Its surface relief was random pixel noise; it is now smooth, real-looking concrete.
- Fixed: the edge of the pad showed a smeared beige band. It is now textured as concrete at true scale, matching the top.

## 1.7.0.0
- The silos now bring their own fill types (71 in total), so they add capacity for every crop and product without needing the Fed Mods pack. Types that already exist in the game or another mod are left untouched.

## 1.6.1.0
- Fixed: placed next to a Fed silo, the extension only added capacity for 10 grains.

## 1.6.0.2
- Shop pictures on a charcoal background.

## 1.6.0.1
- New shop icon with the updated silos.

## 1.6.0.0
- Fixes from the first in-game test on all three silos: new flat galvanized roof with molded ribs (no more blue patches), solid elevator hopper, bolts and lifting rings no longer float, elevator set closer to the silo wall.

## 1.5.1.0
- New shop icon showing all three silos together.

## 1.5.0.0
- More detailed machinery: aeration blower, bucket elevator, conveyor and roof fill.

## 1.4.0.0
- Machinery kits added to all three silos.

## 1.3.0.0
- New corrugated wall look, with stiffening ribs up to half height.

## 1.2.1.0
- Walls, roof and concrete pad use the game's building shader, with new textures.

## 1.2.0.0
- Roof vent next to the top of the ladder.

## 1.1.0.0
- Two more sizes: PRX8000 (8 million L, $360,000) and PRX6000 (6 million L, $270,000), beside the PRX9000 (10 million L, $450,000).

## 1.0.0.0
- First release: PRX9000 silo extension, 18 m wide, 32 m tall, 10 million liters.
