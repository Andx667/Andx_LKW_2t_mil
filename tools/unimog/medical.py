"""Medical box of KrKw and BAT: healing, stretchers, benches, supplies, room light and beacons. Part of tools/build_addon.py"""
from unimog.siren import *
from unimog.truck import *      # with everything that the parts before it define

# ---------------------------------------------------------------- medical box: healing and loading as on the game's M997
REAR = SIZE["rear"]
BOX = prefab("Unimog_body_krkw", "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_KrKw"])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   Enabled 0
  }}
  SCR_UniversalInventoryStorageComponent "{{5E58C207959A9200}}" {{
   Enabled 0
  }}
  Andx_UnimogHealStationComponent {I("heal")} : "{{76E859B22B372797}}Prefabs/Components/SupportStations/Heal/HealSupportStation_Vehicle.ct" {{
   m_fRange 7.5
   m_vOffset 0 0 -0.5
  }}
  Andx_UnimogLoadStationComponent {I("load")} {{
   m_bIsVehicle 1
   m_bSendNotificationOnUse 0
   m_bAllowGetFactionFromParent 1
   m_eSupportStationPriority MEDIUM
   m_fRange 5
   m_vOffset 0 1 {REAR}
   m_eFactionUsageCheck 3
   m_sOverrideUserActionName "#AR-UserAction_LoadCasualtyInAmbulance"
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_KrKw_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_KrKw_Wreck"])}
  }}
 }}
}}''')
BAT_BOX = prefab("Unimog_body_bat", "VehParts", f'''GenericEntity : {ref(BOX)} {{
 ID "@ID@"
 components {{
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_BAT_Wreck"])}
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent "{{{guid("part")}}}" {{
   m_sWreckModel {ref(XOB["Unimog_Body_BAT_Wreck"])}
  }}
 }}
}}''')      # the shell of the KrKw, burnt with its own fittings
# stretchers are taken from the front of the list: the lower ones first, nobody has to be lifted without need
BEDS = [(f"Patient_{s}_{h}", x, SIZE[h]) for h in ("low", "high") for s, x in (("l", -0.70), ("r", 0.70))]
BED_Y = -1.60      # middle of the stretchers. The patients lie with their heads to the medic: turned round, so the poses of left and right change places


def get_out_box(seat, contexts, board=None):
    """puts whoever leaves down at the door, see Andx_UnimogGetOutAction. board: (signal, number of the door) of a side board to leave over while it is down"""
    return f'''GetOutAction Andx_UnimogGetOutAction {I("getout" + seat)} {{
 ParentContextList {{
  {" ".join(chr(34) + c + chr(34) for c in contexts)}
 }}
 UIInfo SCR_ActionUIInfo {I("getoutui" + seat)} : "{{6B098766DC92FCA3}}Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_GetOut.conf" {{
  Name "#AR-UserAction_GetOut"
  m_sIconName "getOutCommand"
 }}
 Duration 0
 VisibilityRange 6{f"""
 m_sBoard "{board[0]}"
 m_iBoardDoor {board[1]}""" if board else ""}
}}'''


def patient(name, x, z):
    get_in, _, _, _, over, door_out = CARGO_IDS
    return f'''SCR_PatientCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int"]), 1)}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "over_{name}"
   }}
  }}
  SCR_RemoveCasualtyUserAction "{{{door_out}}}" {{
   ParentContextList {{
    "door_rear"
   }}
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {z} {BED_Y}
  Angles 0 180 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType {3 if x < 0 else 2}
 CharactersCanFallOutOnFlip 0
 DoorInfoList {{
  2
 }}
 UIInfo UIInfo "{{50870A10CE897250}}" {{
  Name "#AR-VehiclePosition_Patient"
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
 m_DefaultOccupantData SCR_DefaultOccupantData {I("occupant" + name)} {{
  m_bEnabled 0
 }}
}}'''


CHANGING = {f"KrKw_{k}_{s}": f"v_krkw_{k.lower()}_{s.lower()}" for k in ("Lying", "Seats") for s in "LR"}      # shown or hidden by Andx_UnimogSeatingComponent
# benches: same pose as the medic, backs to the wall
SEATS = [(f"Bench_{s}_{i}", x, y) for s, x in (("l", -0.64), ("r", 0.64)) for i, y in enumerate((-2.25, -1.70, -1.15))]


def bench(name, x, y):
    get_in, _, _, switch, over, door_out = CARGO_IDS
    return f'''CargoCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear" "door_side"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int", "door_side_int"]), 1)}
 SwitchSeatAction Andx_UnimogSwitchSeatAction "{{{switch}}}" {{
  ParentContextList {{
   "over_{name}"
  }}
 }}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "over_{name}"
   }}
  }}
  SCR_RemoveCasualtyUserAction "{{{door_out}}}" {{
   ParentContextList {{
    "door_rear"
   }}
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {SIZE["floor"] + 0.435:.3f} {y}
  Angles 0 {90 if x < 0 else -90} 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2 3
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
}}'''


def part(n, wreck=None, more="", child=""):
    """a model of its own with nothing but a place on the truck. wreck: burnt model, otherwise it vanishes with the wreck, whose body has it. more: components, child: entities on it"""
    return prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{{f"""
   m_sWreckModel {ref(XOB[wreck])}""" if wreck else ""}
  }}
{more} }}{child}
}}''')


kinematic = lambda n: f'''  RigidBody {I(n + "body")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
'''      # for parts that move and stop people


def carrying(door, n):
    """a door of the KrKw with fittings of another version on it"""
    return prefab("Unimog_" + n, "VehParts", f'''GenericEntity : {ref(LEAVES[door])} {{
 ID "@ID@"
 {{
  GenericEntity {{
   ID "{guid(n + "fittings")}"
   components {{
    MeshObject {I(n + "fittingsmesh")} {{
     Object {ref(XOB["Unimog_" + n])}
    }}
    Hierarchy {I(n + "fittingshierarchy")} {{
    }}
   }}
  }}
 }}
}}''')


LEAVES = {n: part(n, more=kinematic(n) if n.startswith("KrKw_Door") else "") for n in (*MOVES, *CHANGING) if n.startswith("KrKw")}      # their burnt ones are part of the wreck
KIT = {"KrKw_Kit": part("KrKw_Kit")}      # right side and front wall
BAT_LEAVES = {**{n: p for n, p in LEAVES.items() if not re.match(r"KrKw_(Carrier|Lying|Seats)_R", n)}, "KrKw_Door_R": carrying("KrKw_Door_R", "BAT_Door_R"), "KrKw_Door_Side": carrying("KrKw_Door_Side", "BAT_Door_Side")}
BAT_KIT = {n: part(n) for n in ("BAT_Room", "BAT_Roof")}
GENERATOR = {"Generator": part("Generator", "Unimog_Generator_Wreck"), "Generator_Cover": part("Generator_Cover")}      # on every version with a set before the grille
RUNNING = GENERATOR | {"Generator_Hose": part("Generator_Hose")}      # exhaust hose, where the set really runs
SIDE = MAN["Unimog_Truck"]["bones"]["v_krkw_door_side"]
REAR_DOORS, SIDE_DOOR = ("KrKw_Door_L", "KrKw_Door_R", "KrKw_Step_Rear"), ("KrKw_Door_Side", "KrKw_Step_Side")


def flap(key, signals, contexts, on, off):
    """opens or closes several parts at once; the server decides"""
    return f'''Andx_UnimogSignalAction {I("flap" + key)} {{
 ParentContextList {{
  {" ".join(chr(34) + c + chr(34) for c in contexts)}
 }}
 Duration 0.3
 "Sort Priority" 20
 m_aSignals {{
  {" ".join(f'"Unimog_{s}"' for s in signals)}
 }}
 m_sTextOn "{on}"
 m_sTextOff "{off}"
}}'''


# FakeDoor: without it the game waits for the opening of an animated door, which only the M997's own model has, and no patient ever gets out (measured on a server). Our door will move by a signal, as on the KAT1
rear_point = lambda key, z, turn=0: f'''PointInfo {I("rear" + key)} {{
  PivotID "v_root"
  Offset 0 0 {z}
  Angles 0 {turn} 0
 }}'''
SUPPLIES = "Configs/Resources/Supplies"


def supply_actions(where):
    return [f'''SCR_ResourceContainerVehicle{n}Action {I("supply" + n)} : "{{{g}}}{SUPPLIES}/Actions/Supplies_Vehicle_{n}.conf" {{
 ParentContextList {{
  "{where}"
 }}
 "Sort Priority" {order}
}}''' for n, g, order in (("Load", "A0E53319BFA4E848", 14), ("Unload", "F10C4B3E2E87F15B", 15))]


# medical supplies in cupboards and lockers: no stacks to see, only an entity without a model. The game counts nothing but stores in slots, the container on the truck itself shows their sum. Bandages and kits come out of the game's arsenal for ambulances, which pays with them
LOCKER, BAT_LOCKER, ENGINEER_LOCKER = (prefab(n, "VehParts", f'''GenericEntity : "{{2E10FD09B66A44FF}}Prefabs/Props/Military/SupplyBox/SupplyPortableContainers/SupplyPortableContainer_01/SupplyPortableContainers_01_large_Vehicle.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object ""
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   Enabled 0
  }}
  SCR_ResourceComponent "{{5D247A59598D71AE}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D3CDAE74F1A6127}}" {{
     m_fResourceValueCurrent 0
     m_fResourceValueMax {most}
     m_bEnableResourceDecay 0
     m_eOnEmptyBehavior NONE
    }}
   }}
  }}
 }}
}}''') for n, most in (("Unimog_supplies", SUPPLY_MAX), ("Unimog_supplies_bat", BAT_SUPPLY), ("Unimog_supplies_engineers", ENGINEER_SUPPLY)))


GLOW_XOB = {n: model(n, "Lights") for n in GLOWS if n.startswith("Unimog_")}


def glow(name, shell, swap=None, more=""):
    """what shines, spawned or shown only while it is on. swap: other materials for the shell"""
    changed = "" if not swap else nl + "   Materials {" + nl + indent(nl.join(f"MaterialAssignClass {I(name + a)} {{" + nl + f' SourceMaterial "{a}"' + nl + f" AssignedMaterial {ref(MATERIAL[b])}" + nl + "}" for a, b in swap.items()), 4) + nl + "   }"
    return prefab("Unimog_" + name, "Lights", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(name + "mesh")} {{
   Object {ref(GLOW_XOB["Unimog_Glow_" + shell])}{changed}
  }}
  Hierarchy {I(name + "hierarchy")} {{
  }}
{more} }}
}}''')


xyz_ = lambda v: f"{v[0]:g} {v[2]:g} {v[1]:g}"
turning = lambda colour: ref(glow("Glow_Dome", "Dome")) if not colour else ref(glow("Glow_Dome_" + colour, "Dome", {"Blue_Dim": colour + "_Dim"}))
beaming = lambda colour: ref(glow("Glow_Beam", "Beam")) if not colour else ref(glow("Glow_Beam_" + colour, "Beam", {f"Blue_{k}": f"{colour}_{k}" for k in ("Core", "Mid", "Soft", "Haze")}))


def lamps(places, colour="", more=""):
    """rotating lights: places of their domes, colour other than blue"""
    return f'''  Andx_UnimogLampsComponent {I("lamps")} {{
{more}   m_aBeacons {{
{indent(nl.join(f"""Andx_UnimogBeacon {I("beacon" + n)} [[
 m_vPlace {xyz_(v)}
 m_fPhase {phase}
 m_fPace {pace}
]]""".replace("[[", "{").replace("]]", "}") for (n, v), phase, pace in zip(places.items(), (0, 140, 250), (108, 113, 104))), 4)}
   }}
   m_sDome {turning(colour)}
   m_sBeam {beaming(colour)}
   m_sReflector {ref(glow("Glow_Reflector", "Reflector"))}
  }}
'''      # turns a minute: real ones about 170, slower looks better in the game (Andx)


beacon_action = lambda: f'''Andx_UnimogBeaconAction {I("actbeacons")} {{
 ParentContextList {{
  "light_switch" "passenger_r_idle"
 }}
 Duration 0.2
}}'''
siren_action = lambda: f'''Andx_UnimogSirenAction {I("actsiren")} {{
 ParentContextList {{
  "light_switch" "passenger_r_idle"
 }}
 Duration 0.2
}}'''
SIREN, SIREN_EVENT = siren(), EVENT
SIREN_SOUND = f'''  SCR_VehicleSoundComponent "{{55C2E66AD4EF2CA6}}" {{
   Filenames + {{
    {ref(SIREN)}
   }}
   SoundPoints + {{
    SoundPointInfo {POINT} {{
     Offset 0.775 1.15 2.56
    }}
   }}
  }}
'''      # at the two round horns on the bumper
LAMPS = lamps(GLOWS["beacons"], more=f'''   m_sSirenSound "{SIREN_EVENT}"
   m_sRoomWhite {ref(glow("Glow_Room", "Room"))}
   m_sRoomBlackout {ref(glow("Glow_Room_Blackout", "Room", {"Room_Glow": "Room_Blackout"}))}
   m_vLampFront {xyz_(GLOWS["room_lamps"][-1])}
   m_vLampRear {xyz_(GLOWS["room_lamps"][0])}
''')
STORE = f'''  SCR_ResourceComponent {I("supplystore")} {{
   m_aContainers {{
    SCR_ResourceContainer {I("supplycontainer")} {{
     m_eResourceRights FACTION
     m_eStorageType CARGO_VEHICLE
    }}
   }}
   m_aEncapsulators {{
    SCR_ResourceEncapsulator {I("supplyall")} {{
     m_sDebugName "Encapsulator - Unimog"
     m_eResourceRights ALL
     m_ContainerQueue SCR_ResourceEncapsulatorContainerQueue {I("supplyqueue")} : "{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf" {{
     }}
    }}
   }}
   m_aConsumers {{
    SCR_ResourceConsumer {I("supplyuse")} : "{{2AAF7114BB83B5E8}}{SUPPLIES}/Consumers/Generic/Consumer_Vehicle.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyload")} : "{{4126DC9D9F44E513}}{SUPPLIES}/Consumers/Consumer_VehicleLoad.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyunload")} : "{{3FF0B8C036F14239}}{SUPPLIES}/Consumers/Consumer_VehicleUnload.conf" {{
    }}
   }}
   m_aGenerators {{
    SCR_ResourceGenerator {I("supplyloadto")} : "{{48782547A13061E2}}{SUPPLIES}/Generators/Generator_VehicleLoad.conf" {{
    }}
    SCR_ResourceGenerator {I("supplyunloadto")} : "{{F8496BD9E1CE43B3}}{SUPPLIES}/Generators/Generator_VehicleUnload.conf" {{
    }}
   }}
  }}
'''
