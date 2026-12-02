"""Offline tests of the texture tools in tools/ (docs/specs/tools.md): verify_concrete_normal.py, png_to_dds.py and
strip_normal_alpha.py. Works in memory (no files written); needs Pillow for the converters.
Usage: python tests/test_tools.py        exit code 0 = all passed"""
import io
import os
import random
import struct
import subprocess
import sys

sys.dont_write_bytecode = True

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(PROJ, "tools")
sys.path.insert(0, TOOLS)

from PIL import Image  # noqa: E402

import png_to_dds  # noqa: E402
import strip_normal_alpha  # noqa: E402
import verify_concrete_normal  # noqa: E402

CONCRETE = os.path.join(PROJ, "textures", "prx9000_concrete_normal.dds")
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


class FakePath:
    """What verify() needs of a pathlib.Path, for bytes in memory."""

    def __init__(self, data, name="test_normal.dds"):
        self.data, self.name = data, name

    def read_bytes(self):
        return self.data


class NamedPng(io.BytesIO):
    """A PNG in memory with the .stem png_to_dds.convert() looks at."""

    def __init__(self, image, stem):
        super().__init__()
        image.save(self, "PNG")
        self.seek(0)
        self.stem = stem


def verify_ok(data):
    """True when verify_concrete_normal.verify passes the data, False when it fails it."""
    out = io.StringIO()
    old = sys.stdout
    sys.stdout = out
    try:
        verify_concrete_normal.verify(FakePath(data))
        return True
    except AssertionError:
        return False
    finally:
        sys.stdout = old


def raises(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except ValueError as e:
        return str(e) or True
    return False


def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]


def put(data, off, value):
    b = bytearray(data)
    struct.pack_into("<I", b, off, value)
    return bytes(b)


def noise(size, mode, seed, alpha=None):
    rnd = random.Random(seed)
    img = Image.new(mode, size)
    px = []
    for _ in range(size[0] * size[1]):
        c = (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256))
        if mode == "RGBA":
            c += (255 if alpha is None else alpha,)
        px.append(c)
    img.putdata(px)
    return img


def mips_rgb(data):
    return [im.convert("RGB").tobytes() for im in strip_normal_alpha.mip_images(data)]


# ------------------------------------------------------------------------------------------------ concrete check
def test_verify_concrete():
    with open(CONCRETE, "rb") as fh:
        data = fh.read()
    check(verify_ok(data), "TOOLS-001 the shipped concrete normal map passes")
    run = subprocess.run([sys.executable, "-B", os.path.join(TOOLS, "verify_concrete_normal.py")],
                         capture_output=True, text=True)
    check(run.returncode == 0 and run.stdout.startswith("PASS: prx9000_concrete_normal.dds, BC1/no alpha, all 12 mip "
                                                        "levels complete"),
          "TOOLS-001 with no argument it checks the shipped map and prints PASS (%r)" % run.stdout)
    run = subprocess.run([sys.executable, "-B", os.path.join(TOOLS, "verify_concrete_normal.py"),
                          os.path.join(PROJ, "textures", "prx9000_wall_normal.dds")], capture_output=True, text=True)
    check(run.returncode == 0 and "prx9000_wall_normal.dds" in run.stdout,
          "TOOLS-001 given a path it checks that file (%r)" % run.stdout)
    run = subprocess.run([sys.executable, "-B", os.path.join(TOOLS, "verify_concrete_normal.py"),
                          os.path.join(PROJ, "store_prx9000.dds")], capture_output=True, text=True)
    check(run.returncode != 0, "TOOLS-002 a BC7 file given as the argument fails")
    # TOOLS-002: each broken variant fails
    check(not verify_ok(data[:84] + b"DXT5" + data[88:]), "TOOLS-002 a BC3 (DXT5) normal map fails")
    check(not verify_ok(put(data, 80, 4 | 1)), "TOOLS-002 alpha pixel-format flags fail")
    check(not verify_ok(put(data, 28, u32(data, 28) - 1)), "TOOLS-002 a missing mip level fails")
    check(not verify_ok(data[:-8]), "TOOLS-002 a file cut short fails")
    check(not verify_ok(data + b"\0" * 8), "TOOLS-002 extra data fails")
    check(not verify_ok(put(data, 16, 1536)), "TOOLS-002 sides that aren't powers of two fail")
    check(not verify_ok(b"XXXX" + data[4:]), "TOOLS-002 a file without the DDS header fails")
    # a transparent BC1 block: color0 <= color1 and a selector 3
    transparent = data[:128] + struct.pack("<HHI", 1, 2, 0xFFFFFFFF) + data[136:]
    check(not verify_ok(transparent), "TOOLS-002 a block using BC1's transparent color fails")
    equal = data[:128] + struct.pack("<HHI", 5, 5, 0xFFFFFFFF) + data[136:]
    check(not verify_ok(equal), "TOOLS-002 a block with equal colors using the transparent selector fails")
    opaque3 = data[:128] + struct.pack("<HHI", 1, 2, 0x55555555) + data[136:]
    check(verify_ok(opaque3), "TOOLS-002 a three-color block without the transparent selector still passes")
    swapped = data[:128] + struct.pack("<HHI", 2, 1, 0xFFFFFFFF) + data[136:]
    check(verify_ok(swapped), "TOOLS-002 selector 3 in a four-color block (color0 > color1) passes")


# ------------------------------------------------------------------------------------------------ PNG to DDS
def test_png_to_dds():
    rgb = Image.new("RGB", (16, 8), (128, 128, 255))
    data = png_to_dds.convert(NamedPng(rgb, "pad_normal"))
    check(data[84:88] == b"DXT1", "TOOLS-011 an RGB *_normal PNG becomes BC1 (%r)" % data[84:88])
    check(u32(data, 80) == 4, "TOOLS-011 the BC1 normal map has no alpha flags")
    check(u32(data, 28) == 5, "TOOLS-010 16x8 gets 5 mip levels down to 1x1 (%d)" % u32(data, 28))
    check(u32(data, 8) & 0x20000 and u32(data, 108) & 0x400008 == 0x400008,
          "TOOLS-010 the header has the mipmap count flag and the complex and mipmap caps")
    check(len(data) == 128 + 8 * (4 * 2 + 2 * 1 + 1 + 1 + 1), "TOOLS-010 the data holds every mip level")
    check(verify_ok(data), "TOOLS-010 the converted normal map passes the concrete check")
    upper = png_to_dds.convert(NamedPng(rgb, "Pad_NORMAL"))
    check(upper[84:88] == b"DXT1", "TOOLS-011 the _normal name is matched in any case")

    rgba = Image.new("RGBA", (8, 8), (128, 128, 255, 100))
    data = png_to_dds.convert(NamedPng(rgba, "pad_normal"))
    check(data[84:88] == b"DXT5", "TOOLS-011 a normal map with alpha stays BC3 (%r)" % data[84:88])
    alpha = [im.getchannel("A").getextrema() for im in strip_normal_alpha.mip_images(data)]
    check(len(alpha) == 4 and all(a != (255, 255) for a in alpha), "TOOLS-011 its alpha (height) is kept: %s" % alpha)
    opaque_rgba = Image.new("RGBA", (8, 8), (128, 128, 255, 255))
    data = png_to_dds.convert(NamedPng(opaque_rgba, "pad_normal"))
    check(data[84:88] == b"DXT5", "TOOLS-011 an RGBA normal map without --normal-rgb stays BC3")
    keyed = Image.new("RGB", (8, 8), (128, 128, 255))
    keyed.paste((10, 20, 30), (0, 0, 4, 8))
    keyed_png = io.BytesIO()
    keyed.save(keyed_png, "PNG", transparency=(10, 20, 30))
    keyed_png.seek(0)
    keyed_png.stem = "pad_normal"
    data = png_to_dds.convert(keyed_png)
    alpha = [im.getchannel("A").getextrema() for im in strip_normal_alpha.mip_images(data)]
    check(data[84:88] == b"DXT5" and alpha[0] == (0, 255),
          "TOOLS-011 an RGB normal map with a transparent color stays BC3 and keeps it as alpha (%r, %s)"
          % (data[84:88], alpha[:1]))

    for img, stem in ((rgb, "wall_diffuse"), (rgba, "wall_diffuse"), (rgb, "roof_specular"), (rgb, "normalmap")):
        data = png_to_dds.convert(NamedPng(img, stem))
        check(data[84:88] == b"DXT5" and u32(data, 28) == max(img.size).bit_length(),
              "TOOLS-012 %s (%s) becomes BC3 with its full mip chain" % (stem, img.mode))

    data = png_to_dds.convert(NamedPng(opaque_rgba, "wall_diffuse"), normal_rgb=True)
    check(data[84:88] == b"DXT1" and u32(data, 80) == 4, "TOOLS-013 --normal-rgb turns an opaque alpha into BC1")
    data = png_to_dds.convert(NamedPng(rgb, "wall_diffuse"), normal_rgb=True)
    check(data[84:88] == b"DXT1" and u32(data, 80) == 4,
          "TOOLS-013 --normal-rgb turns any PNG without alpha into BC1, whatever its name")
    err = raises(png_to_dds.convert, NamedPng(rgba, "wall_diffuse"), normal_rgb=True)
    check(bool(err), "TOOLS-013 --normal-rgb refuses a normal map whose alpha isn't all opaque (%r)" % err)
    with open(os.path.join(TOOLS, "png_to_dds.py"), encoding="utf-8") as fh:
        src = fh.read()
    check('add_argument("--normal-rgb", action="store_true"' in src
          and "convert(args.source, normal_rgb=args.normal_rgb)" in src,
          "TOOLS-013 the --normal-rgb option reaches convert()")


# ------------------------------------------------------------------------------------------------ strip normal alpha
def test_strip_normal_alpha():
    src = png_to_dds.convert(NamedPng(noise((32, 16), "RGBA", 7), "noise_diffuse"))
    check(src[84:88] == b"DXT5", "setup: a BC3 source")
    out = strip_normal_alpha.remove_opaque_alpha(src)
    check(out[84:88] == b"DXT1" and u32(out, 80) == 4, "TOOLS-020 the result is BC1 without alpha flags")
    check(u32(out, 28) == u32(src, 28) and len(out) == 128 + (len(src) - 128) // 2,
          "TOOLS-020 every mip level is kept")
    before, after = mips_rgb(src), mips_rgb(out)
    check(len(before) == 6 and before == after, "TOOLS-020 the decoded colors are the same in every mip level")
    check(verify_ok(out), "TOOLS-020 the result passes the concrete check")
    flat = png_to_dds.convert(NamedPng(Image.new("RGBA", (8, 8), (90, 90, 90, 255)), "flat_diffuse"))
    out = strip_normal_alpha.remove_opaque_alpha(flat)
    check(mips_rgb(out) == mips_rgb(flat) and verify_ok(out), "TOOLS-020 a single-color map converts exactly too")

    # a hand-made BC3 file whose color blocks have color0 < color1, color0 == color1 and color0 > color1
    header = bytearray(png_to_dds.convert(NamedPng(Image.new("RGBA", (4, 4), (9, 9, 9, 255)), "h_diffuse"))[:128])
    check(u32(header, 28) == 3, "setup: a 4x4 BC3 header with 3 mip levels")
    opaque_alpha = bytes([255, 255]) + bytes(6)
    blocks = [struct.pack("<HHI", 0x001F, 0xF800, 0x1B1B1B1B), struct.pack("<HHI", 0x7BEF, 0x7BEF, 0xFFFFFFFF),
              struct.pack("<HHI", 0xF800, 0x07E0, 0xE4E4E4E4)]
    crafted = bytes(header) + b"".join(opaque_alpha + b for b in blocks)
    out = strip_normal_alpha.remove_opaque_alpha(crafted)
    check(mips_rgb(out) == mips_rgb(crafted), "TOOLS-020 blocks with color0 < color1 keep their decoded colors")
    check(verify_ok(out), "TOOLS-020 no block of the result uses BC1's transparent color")
    check(struct.unpack_from("<HHI", out, 128) == (0xF800, 0x001F, 0x1B1B1B1B ^ 0x55555555),
          "TOOLS-020 color0 < color1: the colors and their selectors are swapped")
    check(struct.unpack_from("<HHI", out, 136) == (0x7BEF, 0x7BEF, 0), "TOOLS-020 equal colors: selector 0 everywhere")
    check(struct.unpack_from("<HHI", out, 144) == (0xF800, 0x07E0, 0xE4E4E4E4), "TOOLS-020 color0 > color1 stays as is")

    rgb_dds = png_to_dds.convert(NamedPng(Image.new("RGB", (8, 8), (1, 2, 3)), "x_normal"))
    check(bool(raises(strip_normal_alpha.remove_opaque_alpha, rgb_dds)), "TOOLS-021 a BC1 source is refused")
    height = png_to_dds.convert(NamedPng(noise((8, 8), "RGBA", 3, alpha=120), "x_diffuse"))
    check(bool(raises(strip_normal_alpha.remove_opaque_alpha, height)),
          "TOOLS-021 a normal map whose alpha isn't all opaque is refused")
    check(bool(raises(lambda: list(strip_normal_alpha.mip_images(b"XXXX" + src[4:])))),
          "TOOLS-021 data without a DDS header is refused")
    check(bool(raises(lambda: list(strip_normal_alpha.mip_images(src[:84] + b"DXT3" + src[88:])))),
          "TOOLS-021 a format other than DXT1 or DXT5 is refused")
    check(bool(raises(strip_normal_alpha.remove_opaque_alpha, put(src, 28, 7))),
          "TOOLS-021 more mip levels than the size allows are refused")
    check(bool(raises(strip_normal_alpha.remove_opaque_alpha, src[:-16])), "TOOLS-021 data cut short is refused")
    check(bool(raises(strip_normal_alpha.remove_opaque_alpha, src + b"\0" * 16)), "TOOLS-021 extra data is refused")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_tools: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
