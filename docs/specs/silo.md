# Silo extensions (SILO)
The three placeables, `prx9000.xml`, `prx8000.xml` and `prx6000.xml`, and their models in `models/`. Each is a silo
extension of the game's own type: placed near a silo of the farm, it adds its storage to that silo. They differ only
in size: storage capacity, wall height and the height of the roof machinery.

## Storage
- **SILO-010** Each store item is a placeable of the game's type `siloExtension`, built from its own model
  (`models/prx9000.i3d`, `models/prx8000.i3d`, `models/prx6000.i3d`).
- **SILO-020** Each has one storage, on the model's node `storage`, marked as an extension (`isExtension="true"`),
  that takes the fill type category `PRXSILO` (FILL-100).
- **SILO-030** The storage holds 10,000,000 L (PRX9000), 8,000,000 L (PRX8000) and 6,000,000 L (PRX6000).
- **SILO-040** Placed near one of the farm's silos, the extension adds its capacity for every `PRXSILO` fill type to
  that silo's storage. [manual]

## Placement
- **SILO-100** The player turns the silo by hand while placing it (manual Y rotation on, random Y rotation off);
  placing plays the game's `siloImp` sound.
- **SILO-110** The space it needs (test area) is 30 m by 24 m, from (-18, 0, -12) of the model's origin, and 44 m
  (PRX9000), 38 m (PRX8000) or 32 m (PRX6000) high.
- **SILO-120** Placing it clears a 30 m by 24 m area from (-18, 0, -12), the same ground as the test area.
- **SILO-130** It needs leveled ground (maximum smooth distance 1, maximum slope 75, maximum edge angle 30) over a
  31 m by 25 m area from (-18.5, 0, -12.5), which gets the ground type `asphalt`.
- **SILO-140** Tip occlusion and the AI's map are updated over the same 21 m by 21 m square from (-10.5, 0, -10.5);
  it has no indoor areas.

## Model
- **SILO-200** Every node the placeable XML names has an i3d mapping, and every one of the 11 i3d mappings points to
  the node of the same name in the model.
- **SILO-210** The three models have the same nodes in the same order: the area nodes, `siloExtension/storage`,
  `visuals` (crown, machinery, pad, roof, steel, wall) and `collisions`. Each loads its own `.shapes` file and has
  its own name; they differ only in the test area height (SILO-110) and the roof machinery height (SILO-220).
- **SILO-220** Every silo carries the same machinery: an aeration blower at (5.162, 0, 7.372) turned -55 degrees, a
  bucket elevator at (-10.87, 0, 0), and on top the roof fill and the conveyor. The roof fill sits at 34.91 m,
  28.51 m and 22.11 m and the conveyor at 36.71 m, 30.31 m and 23.91 m (PRX9000, PRX8000, PRX6000): 6.4 m lower per
  size, the difference between the wall heights 32 m, 25.6 m and 19.2 m.
- **SILO-230** Each has a static, invisible collision (`collision`, collision filter group `0x1034`, mask
  `0xfffffbff`) and a static, invisible tip collision (`tipCollision`, group `0x8`, mask `0x1`).
- **SILO-240** The wall, roof, concrete pad, crown and machinery use the game's building shader
  (`$data/shaders/buildingShader.xml`) with a diffuse, a normal and a gloss map each; the `steel` part has a plain
  material without textures.
- **SILO-250** All three models use the one concrete normal map `textures/prx9000_concrete_normal.dds`, which is BC1
  (DXT1) without alpha, so the game turns on no parallax effect on the flat pad (the fix of 1.7.2.0; checked by
  TOOLS-001).
- **SILO-260** Every texture the models load is a DXT1 `.dds` with power-of-two sides and its full mip chain.
- **SILO-270** The silos are 18 m wide, with walls of 32 m (PRX9000), 25.6 m (PRX8000) and 19.2 m (PRX6000):
  corrugated galvanized steel with vertical ribs, ring seams every 3.2 m, a flat-topped roof and a caged ladder,
  standing on a weathered concrete pad. [manual]
- **SILO-280** The concrete pad's texture stays on the pad while the player walks or turns around it. [manual]
