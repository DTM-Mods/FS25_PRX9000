"""Offline tests of scripts/PRXFillTypes.lua (docs/specs/filltypes.md): loads the mod's real script into Lua 5.1
(lupa; another Lua of lupa when 5.1 is missing) with small stubs for the engine globals it touches, then runs
tests/filltypes_scenarios.lua. The stub XMLFile reads the real prx_fillTypes.xml (with ElementTree), so the
scenarios see the shipped fill types and category. Also checks the script's text for FILL-200.
Usage: python tests/test_script.py        (needs: pip install lupa)   exit code 0 = all passed"""
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

try:
    import lupa.lua51 as lupa_rt
except ImportError:  # lupa built without Lua 5.1: the default runtime (5.4/5.5, stricter)
    import lupa as lupa_rt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(PROJ, "scripts", "PRXFillTypes.lua")
SCENARIOS = os.path.join(PROJ, "tests", "filltypes_scenarios.lua")
FILLTYPES = os.path.join(PROJ, "prx_fillTypes.xml")
MOD_DIR = PROJ.replace("\\", "/") + "/"
# GIANTS Lua knows `continue`; same transformation as .github/ci/fs25_mod.py (line numbers stay)
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


STUBS = r'''
SCHEMA = {name = "fillTypeSchema"}
LOGS = {errors = {}, infos = {}}
Logging = {
    error = function(fmt, ...) table.insert(LOGS.errors, string.format(fmt, ...)) end,
    info = function(fmt, ...) table.insert(LOGS.infos, string.format(fmt, ...)) end,
}

-- GIANTS' Utils.appendedFunction: the old function first, then the new one, both with the same arguments
Utils = {}
function Utils.appendedFunction(oldFunc, newFunc)
    if oldFunc ~= nil then
        return function(...)
            oldFunc(...)
            newFunc(...)
        end
    end
    return newFunc
end
-- GIANTS' Utils.overwrittenFunction: the new function gets the old one as superFunc and returns what it returns
function Utils.overwrittenFunction(oldFunc, newFunc)
    return function(self, ...)
        return newFunc(self, oldFunc, ...)
    end
end

GAME_CALLS = {}
GAME_RESULT = true
FillTypeManager = {xmlSchema = SCHEMA}
function FillTypeManager.loadMapData(self, xmlFile, missionInfo, baseDirectory)
    table.insert(GAME_CALLS, {self = self, xmlFile = xmlFile, missionInfo = missionInfo, baseDirectory = baseDirectory,
                              numTypes = #self.list, numCategories = #self.catCalls})
    return GAME_RESULT
end
ORIGINAL_LOAD_MAP_DATA = FillTypeManager.loadMapData

-- XMLFile reads the real file through Python (py_load_xml), or XML_OVERRIDE, or nothing when XML_NIL is set
XML_LOADS, XML_DELETED = {}, 0
XMLFile = {}
function XMLFile.load(name, filename, schema)
    table.insert(XML_LOADS, {name = name, filename = filename, schema = schema})
    if XML_NIL then return nil end
    local doc = XML_OVERRIDE or py_load_xml(filename)
    if doc == nil then return nil end
    local xml = {doc = doc}
    function xml:iterator(path)
        local list
        if path == "map.fillTypes.fillType" then list = self.doc.fillTypes
        elseif path == "map.fillTypeCategories.fillTypeCategory" then list = self.doc.categories
        else error("unexpected iterator path " .. tostring(path)) end
        local i = 0
        return function()
            i = i + 1
            if list[i] ~= nil then return i, string.format("%s(%d)", path, i - 1) end
        end
    end
    function xml:getValue(key)
        local base, idx, attr = string.match(key, "^(.-)%((%d+)%)(.*)$")
        assert(base ~= nil, "unexpected key " .. key)
        idx = tonumber(idx) + 1
        if base == "map.fillTypes.fillType" then
            assert(attr == "#name", "unexpected fill type key " .. key)
            return self.doc.fillTypes[idx].name
        elseif base == "map.fillTypeCategories.fillTypeCategory" then
            local cat = self.doc.categories[idx]
            if attr == "#name" then return cat.name end
            assert(attr == "", "unexpected category key " .. key)
            return cat.names
        end
        error("unexpected key " .. key)
    end
    function xml:delete() XML_DELETED = XML_DELETED + 1 end
    return xml
end

-- FillTypeDesc: loading "reads" the name from the XML; LOAD_FAIL[name] makes the load fail
LOAD_FAIL, ADD_FAIL, CAT_FAIL = {}, {}, false
DESCS = {}
FillTypeDesc = {}
FillTypeDesc.__index = FillTypeDesc
function FillTypeDesc.new()
    local d = setmetatable({finalized = 0, loads = 0}, FillTypeDesc)
    table.insert(DESCS, d)
    return d
end
function FillTypeDesc:loadFromXMLFile(xmlFile, key, baseDirectory, customEnv)
    self.loads = self.loads + 1
    self.name = xmlFile:getValue(key .. "#name")
    self.key, self.baseDirectory, self.customEnv = key, baseDirectory, customEnv
    return not LOAD_FAIL[self.name]
end
function FillTypeDesc:finalize() self.finalized = self.finalized + 1 end

function newManager(existing)
    local m = {byName = {}, list = {}, added = {}, catCalls = {}, categories = {}}
    function m:getFillTypeByName(name) return self.byName[name] end
    function m:register(desc)
        desc.index = #self.list + 1
        self.list[desc.index] = desc
        self.byName[desc.name] = desc
    end
    function m:addFillType(desc)
        if ADD_FAIL[desc.name] then return false end
        self:register(desc)
        table.insert(self.added, desc.name)
        return true
    end
    function m:addFillTypeCategory(name, isBaseType)
        table.insert(self.catCalls, {name = name, isBaseType = isBaseType})
        if CAT_FAIL then return nil end
        local index = #self.categories + 1
        self.categories[index] = {name = name, members = {}}
        return index
    end
    function m:addFillTypeToCategory(fillTypeIndex, categoryIndex)
        table.insert(self.categories[categoryIndex].members, fillTypeIndex)
    end
    for _, name in ipairs(existing or {}) do
        m:register({name = name, original = true})
    end
    return m
end

function reset()
    LOGS = {errors = {}, infos = {}}
    XML_LOADS, XML_DELETED, XML_NIL, XML_OVERRIDE = {}, 0, false, nil
    LOAD_FAIL, ADD_FAIL, CAT_FAIL = {}, {}, false
    DESCS, GAME_CALLS = {}, {}
end

FAILED = {}
CHECKS = 0
function check(ok, msg)
    CHECKS = CHECKS + 1
    if not ok then table.insert(FAILED, msg) end
end
'''


def lua_source(fn):
    with open(fn, encoding="utf-8") as fh:
        return CONTINUE_RE.sub("do end", fh.read())


def xml_doc(lua):
    """Returns the Python function the stub XMLFile.load calls: the parsed file as Lua tables, or None."""
    def load(filename):
        filename = str(filename)
        if not os.path.isfile(filename):
            return None
        root = ET.parse(filename).getroot()
        types = [{"name": f.get("name")} for f in root.findall("fillTypes/fillType")]
        cats = []
        for c in root.findall("fillTypeCategories/fillTypeCategory"):
            names = (c.text or "").split()
            cats.append({"name": c.get("name"), "names": names if names else None})
        return lua.table_from({"fillTypes": types, "categories": cats}, recursive=True)
    return load


def run_scenarios():
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUBS)
    g = lua.globals()
    g.py_load_xml = xml_doc(lua)
    g.g_currentModDirectory = MOD_DIR
    g.g_currentModName = "FS25_PRX9000"
    root = ET.parse(FILLTYPES).getroot()
    g.FILE_TYPES = lua.table_from([f.get("name") for f in root.findall("fillTypes/fillType")])
    cat = root.find("fillTypeCategories/fillTypeCategory")
    g.FILE_CATEGORY = lua.table_from(cat.text.split() if cat is not None else [])
    lua.execute(lua_source(SCRIPT))
    # the script read the mod's folder and name when it loaded; later changes must not matter
    g.g_currentModDirectory = "elsewhere/"
    g.g_currentModName = "otherMod"
    g.MOD_DIR = MOD_DIR
    g.MOD_NAME = "FS25_PRX9000"
    lua.execute(lua_source(SCENARIOS))
    failed = list(g.FAILED.values())
    for msg in failed:
        FAILS.append(msg)
        print("FAIL " + msg)
    COUNT[0] += int(g.CHECKS)
    check(int(g.CHECKS) >= 45, "the Lua scenarios ran (%d checks)" % int(g.CHECKS))


def test_static():
    with open(SCRIPT, encoding="utf-8") as fh:
        src = fh.read()
    code = "\n".join(line.split("--")[0] for line in src.splitlines())
    for word in ("g_server", "g_client", "isServer", "isClient", "getIsServer", "getIsClient", "InitEventClass",
                 "streamWrite", "streamRead", "broadcastEvent", "sendEvent", "addConsoleCommand",
                 "registerActionEvent", "InputAction", "saveToXMLFile", "savegame", "g_messageCenter"):
        check(word not in code, "FILL-200 the script has no %s (same on server and clients; no events, keys, "
                                "console commands or savegame data)" % word)
    check("pcall" not in code, "the script uses no pcall/xpcall")


def main():
    for t in (run_scenarios, test_static):
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_script: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
