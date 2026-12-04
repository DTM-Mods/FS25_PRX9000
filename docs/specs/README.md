# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**SILO-012**~~ Retired in 1.8.0.0, replaced by SILO-031.`); its number is never used
again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, description), the README figures, the ModHub page, the patch notes and what the zip ships | `MOD-` |
| [store.md](store.md) | The shop entries of PRX9000, PRX8000 and PRX6000: name, category, price, upkeep, images | `STORE-` |
| [silo.md](silo.md) | The placeables and their models: storage, placement, leveling, model nodes, collisions, textures | `SILO-` |
| [filltypes.md](filltypes.md) | The script `scripts/PRXFillTypes.lua` and `prx_fillTypes.xml`: the mod's own fill types and the `PRXSILO` category | `FILL-` |
| [tools.md](tools.md) | The texture tools in `tools/` (not shipped): the concrete normal-map check and the DDS converters | `TOOLS-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
