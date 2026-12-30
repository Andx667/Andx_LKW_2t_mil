"""What the game has to know: lists and settings of the Game Master, objects of the engineers, vehicle depots, saved games. Part of tools/build_addon.py"""
from unimog.load_trucks import *      # with everything that the parts before it define

# ---------------------------------------------------------------- Game Master: it only offers what its edit mode lists, so our list is added to the game's prefab (same path and ID = change)
VEHICLES = [KRKW, BAT, *FLATBEDS, COMMAND, ENGINEERS, WORKSHOP]


def change(path, kind, text, original):
    """a file of the game with something added: same path and ID as the original"""
    write(path, text)
    meta(path, kind, original=original)


NOT_IN_DEPOTS = [*FLATBEDS[2:], ENGINEERS, WORKSHOP]      # only in the Game Master and in missions: MG3 versions (Andx); engineers and maintenance, a light depot has no more places
REG = "Configs/Editor/PlaceableEntities/Unimog_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_Unimog"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VEHICLES)}
 }}
}}''')
meta(REG, "CONFResourceClass")
change("Prefabs/Editor/Modes/EditorModeEdit.et", "EntityTemplateResourceClass", f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''', "59EF8ECAE1DCD417")

# ---- its window with the properties of a vehicle. Only what the vehicle has is shown
UI = "UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_"


def setting(key, title, text, options=(), cls=None, more=""):
    values = nl.join(f'''SCR_EditorAttributeFloatStringValueHolder {I(f"gm{key}{i}")} {{
 m_sEntryName "{o}"
 m_fEntryFloatValue {i}
}}''' for i, o in enumerate(options))
    return f'''Andx_Unimog{cls or key}EditorAttribute {I("gm" + key)} {{
{more} m_UIInfo SCR_EditorAttributeUIInfo {I("gminfo" + key)} {{
  Name "{title}"
  Description "{text}"
 }}
 m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
 m_Layout "{("{C3A25A51777A99BD}" + UI + "Spinbox") if options else ("{D0F3CE0C63A5AEBB}" + UI + "Checkbox")}.layout"
''' + (f" m_aValues {{\n{indent(values, 2)}\n }}\n" if options else "") + "}"


change("Configs/Editor/AttributeLists/Edit.conf", "CONFResourceClass", "SCR_EditorAttributeList {\n m_aAttributes {\n" + indent(nl.join([
    setting("Emblem", "Emblem", "Sign on the white discs of this truck.", ("Red Crystal", "Red Cross", "None")),
    setting("Healing", "Healing station", "Full heals like the game's ambulances. Stabilise heals only up to half, the rest is up to the medic. Off leaves everything to the medic.", ("Full", "Stabilise", "Off")),
    setting("Seating", "Seating", "Each side of the box carries two stretchers or a bench for three. A side with somebody on it does not change.", ("4 lying", "Bench left, 2 lying", "Bench right, 2 lying", "6 seated")),
    setting("SeatingLeft", "Seating", "The left side of the box carries two stretchers or a bench for three. With somebody on it it does not change.", ("2 lying", "3 seated"), "Seating", " m_iSides 1" + nl),
    setting("Beacon", "Blue lights", "Rotating blue lights on the roof."),
    setting("Siren", "Siren", "Two-tone horn. Works with and without the blue lights."),
    setting("BeaconOrange", "Orange beacons", "Rotating orange beacons at the canvas.", cls="Beacon", more=' m_sBeacons "beacons"' + nl),
    setting("Canvas", "Canvas", "Canvas of the flatbed. Side boards close below a side that hangs down.", ("Taken down", "Up", "Up, closed all round", "Up, sides rolled up")),
    setting("Camouflage", "Camouflaged canvas", "Canvas in flecktarn colours instead of plain olive."),
    setting("Station", "Command post set up", "Ladder down, masts up, the cabin can be entered. Players can only spawn there while it is set up."),
    setting("StationShop", "Workshop set up", "Tailgate and ladder down, door open, light and generator on. The truck repairs in either state.", cls="Station", more=' m_sStation "workshop"' + nl),
    setting("WindowCovers", "Window covers", "Cloth covers against reflections on the windows and headlamps of a parked truck. The headlamps stay off while they are fitted."),
    setting("Tape", "Number plates taped", "Covers both number plates with olive tape."),
]), 2) + "\n }\n}", "F3D6C6D25642352C")

# ---------------------------------------------------------------- what the engineers build: 16 of the game's objects without a nation's look, offered to the Bundeswehr as well (chosen by Andx after the trial). Same path and ID = change of the game's file, nothing copied
for path, original, parent, id_, comp, info in json.loads((ROOT.parent / "tools/engineer_objects.json").read_text()):
    change(path, "EntityTemplateResourceClass", f'''{parent} {{
 ID "{id_}"
 components {{
  {comp} {{
   m_UIInfo {info} {{
    m_aAuthoredLabels + {{
     FACTION_{FACTION}
    }}
   }}
  }}
 }}
}}''', original)

# ---------------------------------------------------------------- Conflict: vehicle depots offer what the catalogue of a faction lists, ours is added to that of the Bundeswehr Mod. A depot has 20 places for all mods together. Never add editor data, or the Game Master lists the truck twice
change("Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf", "CONFResourceClass", "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(f'''  SCR_EntityCatalogEntry {I("depot" + v)} {{
   m_sEntityPrefab {ref(v)}
   m_aEntityDataList {{
    SCR_EntityCatalogSpawnerData {I("depotslot" + v)} {{
     m_eSlotTypes VEHICLE_MEDIUM
    }}
    SCR_EntityCatalogAmbientVehicleData {I("ambient" + v)} {{
     m_fSpawnWeight 0
    }}
   }}
  }}''' for v in VEHICLES if v not in NOT_IN_DEPOTS) + "\n }\n}", "4C76B16758D08561")

# ---------------------------------------------------------------- saved games: two more lines in the game's list for cars
change("Configs/Systems/Persistence/Configuration/Vehicle/Car.conf", "CONFResourceClass", f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_UnimogMarkingsComponentSerializer {I("savemarkings")} {{
  }}
  Andx_UnimogAmbulanceComponentSerializer {I("saveambulance")} {{
  }}
  Andx_UnimogSeatingComponentSerializer {I("saveseating")} {{
  }}
  Andx_UnimogLampsComponentSerializer {I("savelamps")} {{
  }}
  Andx_UnimogCanvasComponentSerializer {I("savecanvas")} {{
  }}
  Andx_UnimogFlagComponentSerializer {I("saveflag")} {{
  }}
  Andx_UnimogWindowCoversComponentSerializer {I("savecovers")} {{
  }}
  Andx_UnimogCommandPostComponentSerializer {I("savepost")} {{
  }}
  Andx_UnimogWorkshopComponentSerializer {I("saveshop")} {{
  }}
 }}
}}''', "1F9D595A322F3843")
