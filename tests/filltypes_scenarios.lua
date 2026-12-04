-- Scenarios for scripts/PRXFillTypes.lua, run by tests/test_script.py after the stubs and the real script.
-- FILE_TYPES: the fill type names of prx_fillTypes.xml in order; FILE_CATEGORY: the PRXSILO list in order.

local function contains(list, value)
    for _, v in ipairs(list) do if v == value then return true end end
    return false
end

local function join(list) return table.concat(list, " ") end

local function names(list)
    local out = {}
    for _, d in ipairs(list) do table.insert(out, d.name) end
    return out
end

-- fill types of the category list the mod doesn't define, without the DLC ones
local OTHERS, BASE = {}, {}
for _, n in ipairs(FILE_CATEGORY) do
    if not contains(FILE_TYPES, n) then
        table.insert(OTHERS, n)
        if n ~= "BANANA" and n ~= "COFFEECHERRIES" then table.insert(BASE, n) end
    end
end

-- the names in a category, in order
local function members(m, categoryIndex)
    local out = {}
    local category = m.categories[categoryIndex]
    if category == nil then return out end  -- no category: the checks on its members fail, the run goes on
    for _, idx in ipairs(category.members) do table.insert(out, m.list[idx].name) end
    return out
end

-- the names the category should hold on a manager: the listed ones that exist, in list order
local function expected(m)
    local out = {}
    for _, n in ipairs(FILE_CATEGORY) do
        if m.byName[n] ~= nil then table.insert(out, n) end
    end
    return out
end

local function load(m)
    FillTypeManager.loadMapData(m, "mapXml", "missionInfo", "mapDir/")
end

-- the game's global manager; the script must use the manager the game ran on, not this one
g_fillTypeManager = newManager({"WHEAT"})

check(#FILE_TYPES == 31 and #FILE_CATEGORY == 75 and #OTHERS == 44, "scenario setup: 31 fill types, 75 listed")

-- FILL-001: the hook is appended to the game's function
check(FillTypeManager.loadMapData ~= ORIGINAL_LOAD_MAP_DATA, "FILL-001 FillTypeManager.loadMapData is hooked")

------------------------------------------------------------------------------------------------ a base game map
reset()
local m = newManager(BASE)
load(m)
-- FILL-001 the game's own function runs first, with the same arguments, then the script adds to the same manager
check(#GAME_CALLS == 1, "FILL-001 the game's loadMapData runs once per call")
local call = GAME_CALLS[1] or {}
check(call.self == m and call.xmlFile == "mapXml" and call.missionInfo == "missionInfo"
      and call.baseDirectory == "mapDir/", "FILL-001 the game's loadMapData gets the same arguments")
check(call.numTypes == #BASE and call.numCategories == 0,
      "FILL-001 the game's function runs before the script adds anything")
check(#m.list == #BASE + 31, "FILL-001 the script adds to the manager the game ran on")
check(#g_fillTypeManager.list == 1 and #g_fillTypeManager.catCalls == 0,
      "FILL-001 the script leaves another manager (g_fillTypeManager) alone")
-- FILL-002 the mod's own file, from the folder the mod was loaded from, with the game's schema
check(#XML_LOADS == 1 and XML_LOADS[1].filename == MOD_DIR .. "prx_fillTypes.xml",
      "FILL-002 it reads prx_fillTypes.xml from the mod's folder (" .. tostring(XML_LOADS[1] and XML_LOADS[1].filename) .. ")")
check(XML_LOADS[1] ~= nil and XML_LOADS[1].schema == SCHEMA, "FILL-002 it reads the file with FillTypeManager.xmlSchema")
-- FILL-010 all 31, in file order, loaded with the mod's folder and name, added and finalized
check(join(m.added) == join(FILE_TYPES), "FILL-010 all 31 fill types are added in the file's order: " .. join(m.added))
local ok = #DESCS == 31
for _, d in ipairs(DESCS) do
    ok = ok and d.loads == 1 and d.finalized == 1 and d.baseDirectory == MOD_DIR and d.customEnv == MOD_NAME
end
check(ok, "FILL-010 each is loaded once with the mod's folder and name and finalized once")
check(#LOGS.errors == 0, "FILL-010 no error on a normal load")
-- FILL-004
check(XML_DELETED == 1, "FILL-004 the file is closed once")
check(#LOGS.infos == 1 and LOGS.infos[1] == "PRX: added 31 fill types that weren't already in the game",
      "FILL-004 it logs the number added: " .. tostring(LOGS.infos[1]))
-- FILL-101 the category, not a base type, with every listed fill type that exists, in list order
check(#m.catCalls == 1 and m.catCalls[1].name == "PRXSILO" and m.catCalls[1].isBaseType == false,
      "FILL-101 it creates the category PRXSILO, not as a base type")
local got = members(m, 1)
check(join(got) == join(expected(m)), "FILL-101 PRXSILO holds every existing listed type in order: " .. join(got))
check(#got == 73, "FILL-101 PRXSILO holds the mod's 31 and the game's 42 (" .. #got .. ")")
-- FILL-102 bananas and coffee cherries are skipped on a map without the DLC, without an error
check(not contains(got, "BANANA") and not contains(got, "COFFEECHERRIES") and #LOGS.errors == 0,
      "FILL-102 BANANA and COFFEECHERRIES are skipped without an error when the map lacks them")
check(m.byName.BANANA == nil and m.byName.COFFEECHERRIES == nil, "FILL-102 the mod doesn't define BANANA or COFFEECHERRIES")

------------------------------------------------------------------------------------------------ with the DLC
reset()
local base_dlc = {}
for _, n in ipairs(OTHERS) do table.insert(base_dlc, n) end
m = newManager(base_dlc)
load(m)
got = members(m, 1)
check(#got == 75 and join(got) == join(FILE_CATEGORY),
      "FILL-102 with the DLC, PRXSILO holds all 75 in list order, bananas and coffee cherries included")
check(m.byName.BANANA.original and m.byName.COFFEECHERRIES.original, "FILL-102 the DLC's own BANANA is used")

------------------------------------------------------------------------------------------------ an empty manager
reset()
m = newManager({})
load(m)
got = members(m, 1)
check(join(got) == join(FILE_TYPES), "FILL-101 with nothing else on the map, PRXSILO holds the mod's 31")

------------------------------------------------------------------------------------------------ the map has some already
reset()
local existing = {"LENTILS", "RYE"}
for _, n in ipairs(BASE) do table.insert(existing, n) end
m = newManager(existing)
local mapLentils = m.byName.LENTILS
load(m)
check(#m.added == 29 and not contains(m.added, "LENTILS") and not contains(m.added, "RYE"),
      "FILL-011 fill types the map already has are not added again (" .. #m.added .. ")")
check(not contains(names(DESCS), "LENTILS") and not contains(names(DESCS), "RYE"),
      "FILL-011 fill types the map already has are not loaded again")
check(m.byName.LENTILS == mapLentils and mapLentils.original and mapLentils.finalized == nil,
      "FILL-011 the map's LENTILS stays as it is")
check(LOGS.infos[1] == "PRX: added 29 fill types that weren't already in the game",
      "FILL-011 skipped fill types aren't counted: " .. tostring(LOGS.infos[1]))
got = members(m, 1)
check(contains(got, "LENTILS") and m.list[m.categories[1].members[1]] == mapLentils,
      "FILL-101 the map's own LENTILS goes into PRXSILO")
check(join(got) == join(expected(m)), "FILL-101 the category order is the list's")

------------------------------------------------------------------------------------------------ a fill type fails to load
reset()
LOAD_FAIL.TOBACCO = true
m = newManager(BASE)
load(m)
local tobacco
for _, d in ipairs(DESCS) do if d.name == "TOBACCO" then tobacco = d end end
check(tobacco ~= nil and tobacco.finalized == 0 and m.byName.TOBACCO == nil,
      "FILL-013 a fill type that fails to load isn't added or finalized")
check(m.byName.FIELDGRASS ~= nil and #m.added == 30, "FILL-013 the fill types after it still load")
check(LOGS.infos[1] == "PRX: added 30 fill types that weren't already in the game",
      "FILL-013 a failed fill type isn't counted: " .. tostring(LOGS.infos[1]))
check(not contains(members(m, 1), "TOBACCO"), "FILL-102 a listed type that doesn't exist is skipped (TOBACCO)")

------------------------------------------------------------------------------------------------ the manager refuses one
reset()
ADD_FAIL.HEMP = true
m = newManager(BASE)
load(m)
local hemp
for _, d in ipairs(DESCS) do if d.name == "HEMP" then hemp = d end end
check(hemp ~= nil and hemp.loads == 1 and hemp.finalized == 0, "FILL-013 a fill type the manager doesn't add isn't finalized")
check(m.byName.SHELL ~= nil and #m.added == 30 and LOGS.infos[1] == "PRX: added 30 fill types that weren't already in the game",
      "FILL-013 the others still load and the refused one isn't counted")

------------------------------------------------------------------------------------------------ no file
reset()
XML_NIL = true
m = newManager(BASE)
load(m)
check(#LOGS.errors == 1 and LOGS.errors[1] == "PRX: could not load prx_fillTypes.xml",
      "FILL-003 it logs the error when the file can't be loaded: " .. tostring(LOGS.errors[1]))
check(#m.list == #BASE and #m.catCalls == 0 and #DESCS == 0, "FILL-003 no fill type and no category without the file")
check(#LOGS.infos == 0 and XML_DELETED == 0, "FILL-003 nothing else happens without the file")
check(#GAME_CALLS == 1, "FILL-003 the game's own loading still ran")

------------------------------------------------------------------------------------------------ an entry without a name
reset()
XML_OVERRIDE = {fillTypes = {{name = nil}, {name = "NEWTYPE"}}, categories = {{name = "PRXSILO", names = {"NEWTYPE", "WHEAT"}}}}
m = newManager({"WHEAT"})
load(m)
check(#DESCS == 1 and DESCS[1].name == "NEWTYPE" and join(m.added) == "NEWTYPE",
      "FILL-012 a fill type entry without a name is skipped, the next one loads")
check(LOGS.infos[1] == "PRX: added 1 fill types that weren't already in the game", "FILL-012 the unnamed entry isn't counted")
check(join(members(m, 1)) == "NEWTYPE WHEAT", "FILL-101 the category follows the file's list")

------------------------------------------------------------------------------------------------ category not created
reset()
CAT_FAIL = true
m = newManager(BASE)
load(m)
check(#m.catCalls == 1 and #m.categories == 0, "FILL-103 the script asked for the category, the manager made none")
check(#LOGS.errors == 0 and XML_DELETED == 1 and LOGS.infos[1] == "PRX: added 31 fill types that weren't already in the game",
      "FILL-103 without the category it still closes the file and logs its count")

------------------------------------------------------------------------------------------------ a category without names
reset()
XML_OVERRIDE = {fillTypes = {{name = "NEWTYPE"}}, categories = {{name = "PRXSILO", names = nil}}}
m = newManager({})
load(m)
check(#m.categories == 1 and #m.categories[1].members == 0 and #LOGS.errors == 0 and XML_DELETED == 1,
      "FILL-101 a category with no fill types listed stays empty, without an error")

------------------------------------------------------------------------------------------------ every load, on its manager
reset()
local first, second = newManager(BASE), newManager({})
load(first)
load(second)
check(#GAME_CALLS == 2 and GAME_CALLS[2].self == second, "FILL-001 every load runs the game's function on its manager")
check(#first.added == 31 and #second.added == 31 and #XML_LOADS == 2 and XML_DELETED == 2,
      "FILL-001 every load adds the mod's fill types to the manager it ran on")

------------------------------------------------------------------------------------------------ the game's result
for _, want in ipairs({true, false, "gameResult"}) do
    reset()
    GAME_RESULT = want
    local mgr = newManager(BASE)
    local got = FillTypeManager.loadMapData(mgr, "mapXml", "missionInfo", "mapDir/")
    check(got == want, "FILL-001 the hook returns the game's own result unchanged (" .. tostring(want) .. ", got "
          .. tostring(got) .. ")")
    check(#mgr.added == 31, "FILL-001 the mod's fill types are added whatever the game returned (" .. tostring(want) .. ")")
end
GAME_RESULT = true
