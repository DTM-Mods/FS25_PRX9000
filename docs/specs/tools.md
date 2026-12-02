# Texture tools (TOOLS)
The Python tools in `tools/` that made and check the mod's textures. They are not shipped (`tools/` never goes into
the zip) and need Pillow, except the concrete check, which needs only Python.

## Concrete normal-map check
- **TOOLS-001** `python tools/verify_concrete_normal.py` checks the shipped `textures/prx9000_concrete_normal.dds`
  (or the file given as its argument) and passes it: BC1 (DXT1), no alpha flags, power-of-two sides, the full mip
  chain and the exact data length; it prints "PASS" with the file name and the number of mip levels.
- **TOOLS-002** It fails on a normal map that is BC3 or any format other than BC1, has alpha flags in its pixel
  format, lacks mip levels, is cut short or has extra data, or uses BC1's transparent color in any block.

## PNG to DDS
- **TOOLS-010** `tools/png_to_dds.py` writes a DDS with the full mip chain down to 1x1 and marks the mip chain in
  the header (mipmap count flag, complex and mipmap caps).
- **TOOLS-011** A PNG whose name ends in `_normal` (in any case) and that has neither an alpha channel nor a
  transparent color becomes BC1 (DXT1) without alpha flags, so it can't turn on parallax by accident; a normal map
  with an alpha channel or a transparent color stays BC3 (DXT5) and keeps its alpha (its height data), even when
  that alpha is all opaque.
- **TOOLS-012** Every other texture becomes BC3 (DXT5).
- **TOOLS-013** With `--normal-rgb` any PNG, whatever its name, becomes BC1 when its alpha is all opaque (or it has
  none); one whose alpha isn't all opaque is refused with an error instead of losing its height data.

## Strip normal alpha
- **TOOLS-020** `tools/strip_normal_alpha.py` turns a BC3 normal map whose alpha is all opaque into BC1 (pixel
  format flags without alpha) with exactly the same decoded colors in every mip level.
- **TOOLS-021** It refuses, with an error, a source that isn't BC3, a normal map whose alpha isn't all opaque, and a
  broken DDS (no DDS header, a format other than DXT1 or DXT5, more mip levels than the size allows, data cut short
  or extra data).
