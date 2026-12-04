"""Offline checks of the mod's data against docs/specs (MOD, STORE, SILO, FILL data): modDesc.xml, the three
placeable XML files, their i3d models, prx_fillTypes.xml, the images, README.md and the build settings.
Standard library only.
Usage: python tests/test_data.py        exit code 0 = all passed"""
import fnmatch
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


SILOS = ["prx9000", "prx8000", "prx6000"]
CAPACITY = {"prx9000": 10000000, "prx8000": 8000000, "prx6000": 6000000}
PRICE = {"prx9000": 450000, "prx8000": 360000, "prx6000": 270000}
UPKEEP = {"prx9000": 100, "prx8000": 80, "prx6000": 60}
WALL = {"prx9000": "32", "prx8000": "25.6", "prx6000": "19.2"}
TEST_HEIGHT = {"prx9000": 44.0, "prx8000": 38.0, "prx6000": 32.0}
ROOF_FILL = {"prx9000": 34.91, "prx8000": 28.51, "prx6000": 22.11}
CONVEYOR = {"prx9000": 36.71, "prx8000": 30.31, "prx6000": 23.91}

MD = ET.parse(path("modDesc.xml")).getroot()
XML = {s: ET.parse(path(s + ".xml")).getroot() for s in SILOS}
I3D = {s: ET.parse(path("models", s + ".i3d")).getroot() for s in SILOS}
FT = ET.parse(path("prx_fillTypes.xml")).getroot()


def modignore():
    pats = []
    for line in read(".modignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            pats.append(line)
    return pats


IGNORED = modignore()


def shipped(rel):
    """True when the file exists and the build doesn't leave it out (.modignore)."""
    rel = rel.replace("\\", "/")
    return os.path.isfile(path(rel)) and not any(fnmatch.fnmatch(rel, p) for p in IGNORED)


def dds(rel):
    """(width, height, mipmaps, fourcc, dxgi format or None) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(148)
    assert head[:4] == b"DDS ", rel
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    dxgi = int.from_bytes(head[128:132], "little") if fourcc == b"DX10" else None
    return w, h, mips, fourcc, dxgi


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


def scene_top(s):
    return list(I3D[s].find("Scene"))


def by_name(s):
    return {n.get("name"): n for n in I3D[s].find("Scene").iter() if n.get("name")}


def vec(node, attr="translation"):
    return tuple(float(x) for x in (node.get(attr) or "0 0 0").split())


def i3d_files(s):
    """Files an i3d loads from the mod, relative to the mod's root."""
    out = []
    for f in I3D[s].iter("File"):
        fn = f.get("filename")
        if not fn.startswith("$"):
            out.append(os.path.normpath(os.path.join("models", fn)).replace("\\", "/"))
    return out


# ------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "Pro X (PRX) Silo Extensions Pro Edition", "MOD-010 the English mod list title")
    check(de(MD.find("title")) == "Pro X (PRX) Silo-Erweiterungen Pro Edition", "MOD-010 the German mod list title")
    check(MD.findtext("author") == "DTM Mods, PropaineX", "MOD-010 the author is 'DTM Mods, PropaineX'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_prx9000.dds", "MOD-040 the mod icon is icon_prx9000.dds")
    check(shipped(icon) and dds(icon)[:4] == (512, 512, 0, b"DXT1"), "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["prx9000.xml", "prx8000.xml", "prx6000.xml"],
          "MOD-050 exactly three store items: prx9000.xml, prx8000.xml, prx6000.xml (got %s)" % items)
    sources = [e.get("filename") for e in MD.iter("sourceFile")]
    check(sources == ["scripts/PRXFillTypes.lua"], "MOD-060 modDesc loads only scripts/PRXFillTypes.lua (%s)" % sources)
    for tag in ("fillTypes", "fillTypeCategories", "specializations", "placeableSpecializations", "placeableTypes",
                "vehicleTypes", "inputBinding", "actions"):
        check(MD.find(tag) is None, "MOD-060 modDesc has no <%s>" % tag)
    names = [t.get("name") for t in MD.findall("l10n/text")]
    check(len(names) == 31 and all(n.startswith("prx_fillType_") for n in names) and len(MD.findall("l10n")) == 1,
          "MOD-060 modDesc's only texts are the 31 fill type titles (%d)" % len(names))
    check(MD.find("l10n").get("filenamePrefix") is None, "MOD-060 the texts are in modDesc itself, not in l10n files")
    check("prx_fillTypes" not in read("modDesc.xml"), "MOD-060 modDesc doesn't name prx_fillTypes.xml")
    check(not os.path.isdir(path("translations")) and not os.path.isdir(path("l10n")), "MOD-060 no l10n folder")


def template(text, lang):
    blocks = text.strip().split("\n\n")
    return [b.strip().splitlines() for b in blocks[:3]]


def test_description():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    names = [XML[s].findtext("storeData/name") for s in SILOS]
    exp_en, exp_de = [], []
    for s, name in zip(SILOS, names):
        price = int(XML[s].findtext("storeData/price"))
        upkeep = int(XML[s].findtext("storeData/dailyUpkeep"))
        check(XML[s].findtext("storeData/category") == "siloExtensions", "MOD-110 %s store category" % s)
        exp_en.append([name, "Category: Silo Extensions", "Price: ${:,}".format(price),
                       "Monthly upkeep: ${:,}".format(upkeep)])
        exp_de.append([name, "Kategorie: Siloerweiterungen", "Preis: {:,} €".format(price).replace(",", "."),
                       "Monatliche Unterhaltskosten: {:,} €".format(upkeep).replace(",", ".")])
    got_en, got_de = template(d_en, "en"), template(d_de, "de")
    check([b[0] for b in got_en] == names and [b[0] for b in got_de] == names,
          "MOD-100 both descriptions start with PRX9000, PRX8000, PRX6000 in order, one block each")
    check([[l.split(":")[0] for l in b[1:]] for b in got_en] == [["Category", "Price", "Monthly upkeep"]] * 3,
          "MOD-100 the English template lines are category, price, monthly upkeep")
    check([[l.split(":")[0] for l in b[1:]] for b in got_de]
          == [["Kategorie", "Preis", "Monatliche Unterhaltskosten"]] * 3,
          "MOD-100 the German template lines are Kategorie, Preis, Monatliche Unterhaltskosten")
    check(got_en == exp_en, "MOD-110 the English template figures match the store data (%s)" % got_en)
    check(got_de == exp_de, "MOD-110 the German template figures match the store data (%s)" % got_de)
    check([PRICE[s] for s in SILOS] == [int(XML[s].findtext("storeData/price")) for s in SILOS]
          and [UPKEEP[s] for s in SILOS] == [int(XML[s].findtext("storeData/dailyUpkeep")) for s in SILOS],
          "MOD-110 the store data behind the template: 450000/360000/270000, upkeep 100/80/60")
    for s in SILOS:
        cap = int(XML[s].find("siloExtension/storage").get("capacity"))
        line_en = "%s: {:,} L, %s m walls".format(cap) % (s.upper(), WALL[s])
        line_de = "%s: %s L, %s m Wandhöhe" % (s.upper(), "{:,}".format(cap).replace(",", "."),
                                               WALL[s].replace(".", ","))
        check(line_en in d_en.splitlines(), "MOD-120 the English description says '%s'" % line_en)
        check(line_de in d_de.splitlines(), "MOD-120 the German description says '%s'" % line_de)
    check("All 18 m wide." in d_en and "Alle 18 m breit." in d_de, "MOD-120 both descriptions say 18 m wide")
    version = MD.findtext("version")
    for lang, text in (("en", d_en), ("de", d_de)):
        last = text.strip().split("\n\n")[-1]
        check(last.startswith("Changelog %s:" % version),
              "MOD-130 the %s description ends with the changelog of %s" % (lang, version))


def test_no_modder_names():
    texts = [en(MD.find("description")), de(MD.find("description")), en(MD.find("title")), de(MD.find("title"))]
    for s in SILOS:
        texts += [el.text or "" for el in XML[s].iter()]
        texts += [v for el in XML[s].iter() for v in el.attrib.values()]
    for name in ("PropaineX", "Propainex", "Fennell"):
        check(not any(name.lower() in t.lower() for t in texts),
              "MOD-140 no '%s' in the descriptions or the placeable XML texts" % name)


def test_readme():
    readme = read("README.md")
    d_en = en(MD.find("description"))
    for s in SILOS:
        cap = int(XML[s].find("siloExtension/storage").get("capacity"))
        price = int(XML[s].findtext("storeData/price"))
        row = "| %s | %s m | {:,} L | ${:,} |".format(cap, price) % (s.upper(), WALL[s])
        check(row in readme, "MOD-150 the README table row '%s' matches the XML" % row)
        check("%s: {:,} L, %s m walls".format(cap) % (s.upper(), WALL[s]) in d_en,
              "MOD-150 the README walls of %s match the description" % s)
    check("All 18 m wide" in readme, "MOD-160 the README says all 18 m wide")
    check("Shop: Buildings > Silo Extensions" in readme, "MOD-160 the README names Buildings > Silo Extensions")
    biggest = max(int(XML[s].find("siloExtension/storage").get("capacity")) for s in SILOS)
    check(biggest == CAPACITY["prx9000"] and "Silo extensions up to {:,} L".format(biggest) in readme,
          "MOD-170 the README tagline gives the largest capacity, {:,} L".format(biggest))


def modhub_block(text, heading):
    """The text of the ```text block under '## <heading>' of modhub/README.md, or None."""
    m = re.search(r"^## %s\n```text\n(.*?)\n```" % re.escape(heading), text, re.M | re.S)
    return m.group(1) if m else None


def test_modhub_page():
    page = read("modhub/README.md").replace("\r\n", "\n")
    for lang, getter in (("English", en), ("German", de)):
        desc = getter(MD.find("description")).strip()
        without_changelog = desc.split("\n\nChangelog ")[0]
        check(without_changelog != desc, "setup: the %s description has a changelog" % lang)
        check(modhub_block(page, "Description " + lang) == without_changelog,
              "MOD-180 the ModHub page's %s description is modDesc's without the changelog" % lang)
        title = getter(MD.find("title"))
        check(modhub_block(page, "Title " + lang) == title and "| Title %s | %s |" % (lang, title) in page,
              "MOD-180 the ModHub page gives modDesc's %s title" % lang)
    check("| Author | %s |" % MD.findtext("author") in page, "MOD-180 the ModHub page names modDesc's author")
    version = MD.findtext("version").strip()
    field = " ".join("`%s`" % n for n in version.split("."))
    check("| Version | %s |" % field in page, "MOD-190 the ModHub page's Version field is modDesc's %s" % version)


def version_sections(text, level):
    """[(version, body)] of the version headings ('## 1.7.3.5 ...' at the given level) in file order."""
    text = text.replace("\r\n", "\n")
    marks = list(re.finditer(r"^%s (\d+(?:\.\d+){3})\b.*$" % ("#" * level), text, re.M))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.end():end].split("\n## ")[0].split("\n[Full patch history]")[0]
        out.append((m.group(1), body.strip()))
    return out


def vkey(v):
    return tuple(int(n) for n in v.split("."))


def test_patch_notes():
    version = MD.findtext("version").strip()
    notes = read("PATCH_NOTES.md")
    sections = version_sections(notes, 2)
    check(len(sections) > 20 and sections[0][0] == version,
          "MOD-230 PATCH_NOTES.md starts with modDesc's version %s (%s)" % (version, sections[:1]))
    order = [vkey(v) for v, _ in sections]
    check(order == sorted(order, reverse=True) and len(set(order)) == len(order),
          "MOD-230 PATCH_NOTES.md lists its versions newest first, each once")

    readme = read("README.md")
    part = readme.replace("\r\n", "\n").split("\n## Patch notes\n")
    check(len(part) == 2, "MOD-175 the README has a Patch notes section")
    entries = version_sections("## Patch notes\n" + part[-1], 3)
    check(bool(entries) and entries[0][0] == version,
          "MOD-175 the README's first patch notes entry is modDesc's version %s (%s)" % (version, entries[:1]))
    own = dict(sections)
    check(bool(entries) and entries[0][1] == own.get(version),
          "MOD-175 the README's entry has the points of %s in PATCH_NOTES.md" % version)
    check("[Full patch history](PATCH_NOTES.md)" in part[-1], "MOD-175 the README links to PATCH_NOTES.md")

    defined = len(FT.findall("fillTypes/fillType"))
    for name, text in (("PATCH_NOTES.md", notes), ("README.md", readme)):
        counts = [int(n) for n in re.findall(r"\b(\d+) fill types\b", text)]
        check(defined == 31 and all(n == defined for n in counts),
              "MOD-240 %s counts the mod's fill types as %d (%s)" % (name, defined, counts))
    check(re.search(r"\b31 fill types of their own and store 71 crops and products\b", own.get("1.7.0.0", "")),
          "MOD-240 the 1.7.0.0 notes count 31 own fill types and 71 crops and products")

    doc = read("docs/concrete-pad-parallax.md")
    check("checked in the running game on 2026-11-14" in doc.replace("\n", " ")
          and "untested" not in doc.lower(),
          "MOD-250 the concrete notes say 1.7.2.0 was checked in the running game on 2026-11-14")
    check("Checked in the running game on 2026-11-14" in own.get("1.7.2.0", ""),
          "MOD-250 the 1.7.2.0 patch notes say it was checked in the running game on 2026-11-14")


def test_zip():
    build = read(".github/workflows/build.yml")
    check(re.search(r"^\s*zip-name:", build, re.M) is None, "MOD-200 build.yml sets no zip-name")
    check("Download `FS25_PRX9000.zip`" in read("README.md"), "MOD-200 the README names FS25_PRX9000.zip")
    check(os.path.basename(PROJ) == "FS25_PRX9000", "MOD-200 the repository folder (the zip's name) is FS25_PRX9000")
    loaded = [MD.findtext("iconFilename")] + [e.get("filename") for e in MD.iter("sourceFile")]
    loaded += [e.get("xmlFilename") for e in MD.iter("storeItem")] + ["prx_fillTypes.xml"]
    for s in SILOS:
        st = XML[s].find("storeData")
        loaded += [st.findtext("image"), XML[s].findtext("base/filename")]
        shapes = I3D[s].find("Shapes").get("externalShapesFile")
        loaded.append("models/" + shapes)
        loaded += i3d_files(s)
    check(len(loaded) > 60, "MOD-210 the list of loaded files is complete (%d)" % len(loaded))
    missing = sorted(set(f for f in loaded if not shipped(f)))
    check(not missing, "MOD-210 every file the mod loads is shipped (missing: %s)" % missing)
    copies = ["bolt_normal", "dark_normal", "rubber_normal", "yellow_normal", "dark_specular", "rubber_specular",
              "yellow_specular"]
    used = set(f for s in SILOS for f in i3d_files(s))
    for c in copies:
        rel = "textures/machinery/%s.dds" % c
        check(os.path.isfile(path(rel)) and not shipped(rel), "MOD-220 %s is in the repo but left out" % rel)
        check(rel not in used, "MOD-220 no model loads %s" % rel)
    for keep in ("blue_normal", "blue_specular"):
        check("textures/machinery/%s.dds" % keep in used and shipped("textures/machinery/%s.dds" % keep),
              "MOD-220 the models use %s.dds" % keep)


# ------------------------------------------------------------------------------------------------------ STORE
def test_store():
    for s in SILOS:
        st = XML[s].find("storeData")
        num = s[3:]
        check(st.findtext("name") == "Pro X %s (PRX%s)" % (num, num), "STORE-010 %s shop name" % s)
        fn = [f.text for f in st.findall("functions/function")]
        check(fn == ["$l10n_function_siloExtension"], "STORE-020 %s function line is the game's silo text" % s)
        check(int(st.findtext("price")) == PRICE[s], "STORE-030 %s price is %d" % (s, PRICE[s]))
        check(int(st.findtext("dailyUpkeep")) == UPKEEP[s], "STORE-040 %s upkeep is %d" % (s, UPKEEP[s]))
        check(st.findtext("lifetime") == "1000", "STORE-050 %s lifetime is 1000" % s)
        check(st.findtext("brand") == "NONE" and st.findtext("species") == "PLACEABLE"
              and st.findtext("category") == "siloExtensions" and st.findtext("rotation") == "0",
              "STORE-060 %s: brand NONE, species PLACEABLE, category siloExtensions, rotation 0" % s)
        check(st.findtext("brush/type") == "placeable" and st.findtext("brush/category") == "buildings"
              and st.findtext("brush/tab") == "siloExtensions",
              "STORE-070 %s is under Buildings > Silo Extensions" % s)
        img = st.findtext("image")
        check(img == "store_%s.dds" % s, "STORE-100 %s has its own shop image" % s)
        w, h, mips, fourcc, dxgi = dds(img)
        check((w, h, fourcc, dxgi) == (512, 512, b"DX10", 98) and mips <= 1,
              "STORE-100 %s is 512x512 BC7 without mipmaps (%s)" % (img, (w, h, mips, fourcc, dxgi)))


# ------------------------------------------------------------------------------------------------------ SILO
def test_placeable():
    for s in SILOS:
        x = XML[s]
        check(x.get("type") == "siloExtension", "SILO-010 %s is of type siloExtension" % s)
        check(x.findtext("base/filename") == "models/%s.i3d" % s, "SILO-010 %s uses models/%s.i3d" % (s, s))
        st = x.findall("siloExtension/storage")
        check(len(st) == 1 and st[0].get("node") == "storage" and st[0].get("isExtension") == "true"
              and st[0].get("fillTypeCategories") == "PRXSILO" and st[0].get("fillTypes") is None,
              "SILO-020 %s has one extension storage on node storage taking PRXSILO" % s)
        check(len(st) == 1 and int(st[0].get("capacity")) == CAPACITY[s],
              "SILO-030 %s holds %d L" % (s, CAPACITY[s]))
        pl = x.find("placement")
        check(pl.get("useRandomYRotation") == "false" and pl.get("useManualYRotation") == "true",
              "SILO-100 %s: manual rotation on, random rotation off" % s)
        check(pl.find("sounds/place").get("template") == "siloImp", "SILO-100 %s plays siloImp when placed" % s)


def area(s, start, *others):
    n = by_name(s)
    return (vec(n[start]),) + tuple(vec(n[o]) for o in others)


def test_areas():
    for s in SILOS:
        x = XML[s]
        ta = x.findall("placement/testAreas/testArea")
        check(len(ta) == 1 and ta[0].get("startNode") == "testAreaStart01" and ta[0].get("endNode") == "testAreaEnd01",
              "SILO-110 %s has one test area" % s)
        start, end = area(s, "testAreaStart01", "testAreaEnd01")
        check(start == (-18, 0, -12) and end == (30, TEST_HEIGHT[s], 24),
              "SILO-110 %s test area 30 x 24 m from (-18,0,-12), %g m high (%s %s)" % (s, TEST_HEIGHT[s], start, end))
        ca = x.findall("clearAreas/clearArea")
        check(len(ca) == 1 and ca[0].attrib == {"startNode": "clearAreaStart01", "widthNode": "clearAreaWidth01",
                                                "heightNode": "clearAreaHeight01"}, "SILO-120 %s one clear area" % s)
        check(area(s, "clearAreaStart01", "clearAreaWidth01", "clearAreaHeight01") == ((-18, 0, -12), (0, 0, 24),
                                                                                      (30, 0, 0)),
              "SILO-120 %s clear area 30 x 24 m from (-18,0,-12)" % s)
        lv = x.find("leveling")
        check(lv.attrib == {"requireLeveling": "true", "maxSmoothDistance": "1", "maxSlope": "75",
                            "maxEdgeAngle": "30"}, "SILO-130 %s leveling values" % s)
        la = lv.findall("levelAreas/levelArea")
        check(len(la) == 1 and la[0].get("groundType") == "asphalt" and la[0].get("startNode") == "levelAreaStart01"
              and la[0].get("widthNode") == "levelAreaWidth01" and la[0].get("heightNode") == "levelAreaHeight01",
              "SILO-130 %s one level area painted asphalt" % s)
        check(area(s, "levelAreaStart01", "levelAreaWidth01", "levelAreaHeight01") == ((-18.5, 0, -12.5), (0, 0, 25),
                                                                                      (31, 0, 0)),
              "SILO-130 %s level area 31 x 25 m from (-18.5,0,-12.5)" % s)
        tip = x.findall("tipOcclusionUpdateAreas/tipOcclusionUpdateArea")
        ai = x.findall("ai/updateAreas/updateArea")
        pair = {"startNode": "tipOcclusionUpdateAreaStart01", "endNode": "tipOcclusionUpdateAreaEnd01"}
        check(len(tip) == 1 and tip[0].attrib == pair and len(ai) == 1 and ai[0].attrib == pair,
              "SILO-140 %s tip occlusion and AI update use the same square" % s)
        check(area(s, "tipOcclusionUpdateAreaStart01", "tipOcclusionUpdateAreaEnd01") == ((-10.5, 0, -10.5),
                                                                                          (21, 0, 21)),
              "SILO-140 %s the square is 21 x 21 m from (-10.5,0,-10.5)" % s)
        ia = x.find("indoorAreas")
        check(ia is not None and len(list(ia)) == 0, "SILO-140 %s has no indoor areas" % s)


NODE_ATTRS = ("node", "startNode", "endNode", "widthNode", "heightNode")


def test_mappings():
    for s in SILOS:
        maps = {m.get("id"): m.get("node") for m in XML[s].iter("i3dMapping")}
        used = sorted(set(v for el in XML[s].iter() if el.tag != "i3dMapping"
                          for k, v in el.attrib.items() if k in NODE_ATTRS))
        missing = [u for u in used if u not in maps]
        check(len(used) == 11 and not missing, "SILO-200 %s: every node has an i3d mapping (%s)" % (s, missing))
        top = scene_top(s)
        wrong = []
        for name, p in maps.items():
            comp, rest = p.split(">")
            node = top[int(comp)] if int(comp) < len(top) else None
            for i in (rest.split("|") if rest else []):
                kids = list(node) if node is not None else []
                node = kids[int(i)] if int(i) < len(kids) else None
            if node is None or node.get("name") != name:
                wrong.append(name)
        check(len(maps) == 11 and not wrong, "SILO-200 %s: all 11 i3d mappings point to their node (%s)" % (s, wrong))


def layout(s):
    """The node tree as (depth, tag, name) without the transforms the sizes change."""
    out = []

    def walk(n, d):
        for c in n:
            out.append((d, c.tag, c.get("name") if d > 0 else "<root>"))
            walk(c, d + 1)
    walk(I3D[s].find("Scene"), 0)
    return out


def test_models():
    base = layout("prx9000")
    names = [n for _, _, n in base]
    for want in ("storage", "crown", "machinery", "pad", "roof", "steel", "wall", "collision", "tipCollision"):
        check(want in names, "SILO-210 the models have the node %s" % want)
    n = by_name("prx9000")
    check([c.get("name") for c in n["visuals"]] == ["crown", "machinery", "pad", "roof", "steel", "wall"],
          "SILO-210 visuals are crown, machinery, pad, roof, steel, wall")
    check([c.get("name") for c in n["siloExtension"]] == ["storage"], "SILO-210 siloExtension/storage")
    for s in SILOS:
        check(layout(s) == base, "SILO-210 %s has the same nodes in the same order as prx9000" % s)
        check(I3D[s].get("name") == s and scene_top(s)[0].get("name") == s, "SILO-210 %s has its own name" % s)
        check(I3D[s].find("Shapes").get("externalShapesFile") == s + ".i3d.shapes",
              "SILO-210 %s loads its own shapes file" % s)
    # everything except the test area end, the roof fill and the conveyor is the same in all three
    def flat(s):
        rows = []
        for el in I3D[s].iter():
            if el.get("name") in ("testAreaEnd01", "roofFill01", "conveyor01"):
                a = dict(el.attrib)
                a.pop("translation", None)
                rows.append((el.tag, tuple(sorted(a.items()))))
            elif el.tag not in ("i3D", "Shapes") and not (el.tag == "TransformGroup" and el.get("name") == s):
                rows.append((el.tag, tuple(sorted(el.attrib.items()))))
        return rows
    for s in ("prx8000", "prx6000"):
        check(flat(s) == flat("prx9000"), "SILO-210 %s differs from prx9000 only in name, shapes and heights" % s)
    for s in SILOS:
        m = by_name(s)
        check([c.get("name") for c in m["machinery"]] == ["aerationBlower01", "bucketElevator01", "conveyor01",
                                                          "roofFill01"], "SILO-220 %s machinery parts" % s)
        check(vec(m["aerationBlower01"]) == (5.162, 0, 7.372) and vec(m["aerationBlower01"], "rotation") == (0, -55, 0),
              "SILO-220 %s aeration blower at (5.162,0,7.372) turned -55" % s)
        check(vec(m["bucketElevator01"]) == (-10.87, 0, 0), "SILO-220 %s bucket elevator at (-10.87,0,0)" % s)
        check(vec(m["roofFill01"]) == (0, ROOF_FILL[s], 0), "SILO-220 %s roof fill at %g m" % (s, ROOF_FILL[s]))
        check(vec(m["conveyor01"]) == (0, CONVEYOR[s], 0), "SILO-220 %s conveyor at %g m" % (s, CONVEYOR[s]))
    walls = [float(WALL[s]) for s in SILOS]
    for key in ("roofFill01", "conveyor01"):
        ys = [vec(by_name(s)[key])[1] for s in SILOS]
        check(abs((ys[0] - ys[1]) - (walls[0] - walls[1])) < 1e-6 and abs((ys[1] - ys[2]) - (walls[1] - walls[2])) < 1e-6
              and abs(ys[0] - ys[1] - 6.4) < 1e-6, "SILO-220 %s steps down 6.4 m per size, as the walls do" % key)


def materials(s):
    return {m.get("materialId"): m for m in I3D[s].iter("Material")}


def test_collisions_and_materials():
    for s in SILOS:
        n = by_name(s)
        check([c.get("name") for c in n["collisions"]] == ["collision", "tipCollision"], "SILO-230 %s collisions" % s)
        col, tip = n["collision"], n["tipCollision"]
        check(col.get("static") == "true" and col.get("nonRenderable") == "true"
              and col.get("collisionFilterGroup") == "0x1034" and col.get("collisionFilterMask") == "0xfffffbff",
              "SILO-230 %s static invisible collision 0x1034/0xfffffbff" % s)
        check(tip.get("static") == "true" and tip.get("nonRenderable") == "true"
              and tip.get("collisionFilterGroup") == "0x8" and tip.get("collisionFilterMask") == "0x1",
              "SILO-230 %s static invisible tip collision 0x8/0x1" % s)
        mats = materials(s)
        files = {f.get("fileId"): f.get("filename") for f in I3D[s].iter("File")}
        shader = [k for k, v in files.items() if v == "$data/shaders/buildingShader.xml"]
        check(len(shader) == 1, "SILO-240 %s loads the game's building shader" % s)
        visuals = [sh for sh in n["visuals"].iter("Shape")]
        check(len(visuals) == 9, "SILO-240 %s has 9 visible parts" % s)
        for sh in visuals:
            for mid in sh.get("materialIds").split(","):
                m = mats[mid]
                if sh.get("name") == "steel":
                    check(m.get("customShaderId") is None and len(list(m)) == 0,
                          "SILO-240 %s steel has a plain material without textures" % s)
                else:
                    check(shader and m.get("customShaderId") == shader[0]
                          and [c.tag for c in m] == ["Texture", "Normalmap", "Glossmap"],
                          "SILO-240 %s %s uses the building shader with diffuse, normal and gloss maps" % (s, sh.get("name")))
        pad = mats[n["pad"].get("materialIds")]
        normal = files[pad.find("Normalmap").get("fileId")]
        check(normal == "../textures/prx9000_concrete_normal.dds",
              "SILO-250 %s pad uses textures/prx9000_concrete_normal.dds" % s)
        textures = [f for f in i3d_files(s) if f.endswith(".dds")]
        check(len(textures) == 20, "SILO-260 %s loads 20 textures" % s)
        for t in textures:
            w, h, mips, fourcc, _ = dds(t)
            check(fourcc == b"DXT1" and w & (w - 1) == 0 and h & (h - 1) == 0 and mips == max(w, h).bit_length(),
                  "SILO-260 %s is power-of-two DXT1 with its full mip chain (%s)" % (t, (w, h, mips, fourcc)))
    w, h, mips, fourcc, _ = dds("textures/prx9000_concrete_normal.dds")
    check(fourcc == b"DXT1", "SILO-250 the concrete normal map is BC1 (DXT1)")
    with open(path("textures", "prx9000_concrete_normal.dds"), "rb") as fh:
        pf_flags = int.from_bytes(fh.read(84)[80:84], "little")
    check(pf_flags == 0x4, "SILO-250 the concrete normal map has no alpha flags in its pixel format (0x%x)" % pf_flags)


# ------------------------------------------------------------------------------------------------------ FILL
GERMAN = {}


def spec_table():
    rows = []
    for line in read("docs/specs/filltypes.md").splitlines():
        m = re.match(r"^\| `([A-Z_]+)` \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (yes|no) \| (.+?) \|$", line)
        if m:
            g = m.groups()
            GERMAN[g[0]] = g[2]
            rows.append(g[:2] + g[3:])
    return rows


def spec_looks():
    """{fill type: (HUD icon, fill plane)} from the second table of filltypes.md."""
    looks = {}
    for line in read("docs/specs/filltypes.md").splitlines():
        m = re.match(r"^\| [a-z ]+ \| `(hud_fill_\w+)` \| `(\w+)` \| ([A-Z_, ]+) \|$", line)
        if m:
            for name in m.group(3).split(","):
                looks.setdefault(name.strip(), []).append((m.group(1), m.group(2)))
    return looks


def spec_category():
    text = read("docs/specs/filltypes.md")
    block = text.split("## The PRXSILO category")[1].split("```")[1]
    return block.split()


PALLETS = {"fillablePallet": "$data/objects/pallets/fillablePallet/fillablePallet.xml",
           "stonePallet": "$data/objects/pallets/stonePallet/stonePallet.xml",
           "bigBagPallet_lime": "$data/objects/bigBagPallet/lime/bigBagPallet_lime.xml"}


def l10n_texts():
    """{text name: (English, German)} from modDesc.xml's l10n block."""
    return {t.get("name"): (t.findtext("en"), t.findtext("de")) for t in MD.findall("l10n/text")}


def title_of(f, lang_index):
    """The title a fill type shows in a language: its $l10n_ text from modDesc, or the raw attribute."""
    title = f.get("title") or ""
    if title.startswith("$l10n_"):
        return l10n_texts().get(title[len("$l10n_"):], (None, None))[lang_index]
    return title


def test_filltypes():
    types = FT.findall("fillTypes/fillType")
    rows = spec_table()
    check(len(rows) == 31 and len(types) == 31, "FILL-020 31 fill types in the file and the spec (%d, %d)"
          % (len(types), len(rows)))
    got = []
    for f in types:
        ph = f.find("physics")
        pal = f.find("pallet")
        pname = "-"
        if pal is not None:
            pname = [k for k, v in PALLETS.items() if v == pal.get("filename")]
            pname = pname[0] if pname else pal.get("filename")
        got.append((f.get("name"), title_of(f, 0), f.find("economy").get("pricePerLiter"), ph.get("massPerLiter"),
                    ph.get("maxPhysicalSurfaceAngle"), "yes" if f.get("isBaleType") == "true" else "no", pname))
    for want, have in zip(rows, got):
        check(want == have, "FILL-020 %s is as in the table: %s (file: %s)" % (want[0], want, have))
    check([r[0] for r in rows] == [g[0] for g in got], "FILL-020 the fill types are in the table's order")
    texts = l10n_texts()
    for f in types:
        name = f.get("name")
        want_key = "prx_fillType_" + name.lower()
        check(f.get("title") == "$l10n_" + want_key and want_key in texts,
              "FILL-024 %s's title is the mod's text $l10n_%s (%s)" % (name, want_key, f.get("title")))
        en_de = texts.get(want_key, (None, None))
        check(en_de[1] == GERMAN.get(name) and en_de[1] and en_de[1] != "",
              "FILL-024 %s is '%s' in German (%s)" % (name, GERMAN.get(name), en_de[1]))
        check(en_de[0] and en_de[0] == title_of(f, 0), "FILL-024 %s has an English text" % name)
    check(len(GERMAN) == 31, "FILL-024 the table gives a German title for each of the 31 (%d)" % len(GERMAN))
    for f in types:
        name = f.get("name")
        check(f.get("isBulkType") == "true" and f.get("showOnPriceTable") == "false"
              and f.get("unitShort") == "$l10n_unit_literShort",
              "FILL-021 %s is a bulk type in liters, not on the price table" % name)
        if f.get("isBaleType") is not None:
            check(f.get("isBaleType") == "true", "FILL-020 %s isBaleType is true or absent" % name)
        factors = f.find("economy/factors")
        check(factors is None or len(list(factors)) == 0, "FILL-021 %s has no seasonal price factors" % name)
        paths = [v for el in f.iter() for k, v in el.attrib.items() if "/" in v or v.endswith((".png", ".dds", ".xml"))]
        check(paths and all(p.startswith(("$data/", "$dataS/")) for p in paths),
              "FILL-022 %s uses only the game's files (%s)" % (name, [p for p in paths if not p.startswith("$")]))
        pal = f.find("pallet")
        if pal is not None:
            check(pal.get("filename") in PALLETS.values(), "FILL-022 %s pallet is a game pallet" % name)
    looks = spec_looks()
    check(sorted(looks) == sorted(f.get("name") for f in types) and all(len(v) == 1 for v in looks.values()),
          "FILL-023 the look table names each of the 31 fill types once (%d)" % len(looks))
    for f in types:
        name = f.get("name")
        icon, plane = looks.get(name, [("?", "?")])[0]
        tex = f.find("textures")
        got = (f.find("image").get("hud") if f.find("image") is not None else None,
               {k: v for k, v in (tex.attrib.items() if tex is not None else []) if v.startswith("$")})
        want = ("$dataS/menu/hud/fillTypes/%s.png" % icon,
                {"diffuse": "$data/fillPlanes/%s_diffuse.png" % plane, "normal": "$data/fillPlanes/%s_normal.png" % plane,
                 "height": "$data/fillPlanes/%s_height.png" % plane,
                 "displacement": "$data/fillPlanes/%s_displacement.png" % plane,
                 "distance": "$data/fillPlanes/distance/%sDistance_diffuse.png" % plane})
        check(got == want, "FILL-023 %s has the HUD icon %s and the fill plane %s (%s)" % (name, icon, plane, got))
    cats = FT.findall("fillTypeCategories/fillTypeCategory")
    check(len(cats) == 1 and cats[0].get("name") == "PRXSILO", "FILL-100 the file defines one category, PRXSILO")
    members = cats[0].text.split() if cats else []
    check(len(members) == 75 and len(set(members)) == 75, "FILL-100 PRXSILO lists 75 fill types once each (%d)"
          % len(members))
    check(members == spec_category(), "FILL-100 PRXSILO lists the spec's fill types in its order")
    own = [f.get("name") for f in types]
    check(all(o in members for o in own) and len([m for m in members if m not in own]) == 44,
          "FILL-100 the category holds the mod's 31 and 44 others")
    check("BANANA" in members and "COFFEECHERRIES" in members and "BANANA" not in own and "COFFEECHERRIES" not in own,
          "FILL-102 BANANA and COFFEECHERRIES are listed but not defined by the mod")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_data: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
