"""Flatbed with boards, seats and canvas: troops and supplies, with and without MG3. Part of tools/build_addon.py"""
from unimog.gun import *      # with everything that the parts before it define

# ---------------------------------------------------------------- flatbed: floor, front wall and posts as the body, side boards, gate, bows and seats as parts of their own on bones of the truck
FLAT_MASS = 5530 + 200      # 5.53 t with winch, driver's kit and fuel (data), crew
FLAT_SUPPLIES = 400      # two of the game's stacks
FLATBED_BODY = prefab("Unimog_body_flatbed", "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_Flatbed"])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   Enabled 0
  }}
  SCR_UniversalInventoryStorageComponent "{{5E58C207959A9200}}" {{
   Enabled 0
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
  }}
 }}
}}''')
FLAT_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
''' + (f'''  RigidBody {I(n + "body")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
''' if n != "Flatbed_Bows" else "") + f'''  Andx_UnimogPartComponent {I(n + "part")} {{
''' + (f'''   m_sWreckModel {ref(XOB[f"Unimog_{n}_Wreck"])}
''' if n in ("Flatbed_Seats", "Flatbed_Winch") else "") + '''  }
 }
}''') for n in ("Flatbed_Board_L", "Flatbed_Board_R", "Flatbed_Gate", "Flatbed_Bows", "Flatbed_Seats", "Flatbed_Winch")}      # boards and gate are part of the bed's wreck
CLOTH_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + m])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
  }}
 }}
}}''') for n, m in (("Canvas", "Canvas"), ("Canvas_Side_L", "Canvas_Side_L"), ("Canvas_Side_R", "Canvas_Side_R"), ("Canvas_Flap", "Canvas_Flap_Up"), ("Flatbed_Strap", "Flatbed_Strap"))}      # Andx_UnimogCanvasComponent changes their models
CANVAS = f'''  Andx_UnimogCanvasComponent {I("canvasscript")} {{
   m_sCamouflage {ref(CLOTHS["Canvas_Camo"])}
''' + "".join(f"   m_s{k} {ref(XOB['Unimog_Canvas' + m])}\n" for k, m in (("Roof", ""), ("LeftDown", "_Side_L"), ("LeftUp", "_Side_L_Up"), ("RightDown", "_Side_R"), ("RightUp", "_Side_R_Up"), ("FlapDown", "_Flap"), ("FlapUp", "_Flap_Up")))      # its last line follows in flatbed()
# eight seats back to back, looking outwards; the pose of the medic: his place lies 0.17 m before the back and 0.055 m below the top of the cushion
FLAT_SEATS = [(f"Seat_{k}", (-1 if k[0] == "l" else 1) * 0.34, y) for k, (_, y, _) in sorted(SIZE["bed_seats"].items(), key=lambda q: (q[0][1], q[0][0]))]


def outward(name, x, y):
    get_in, _, _, switch, over, door_out = CARGO_IDS; side = "lr"[x > 0]; board = f"Unimog_Flatbed_Board_{side.upper()}", 3 + (x > 0)
    return f'''CargoCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogBoardGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear" "board_{side}"
  }}
  m_sBoard "{board[0]}"
  m_sBoardContext "board_{side}"
 }}
{indent(get_out_box(name, ["door_rear_int", f"board_{side}_int"], board), 1)}
 SwitchSeatAction SCR_SwitchSeatAction "{{{switch}}}" {{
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
  Offset {x} {SIZE["bed_seat"] - 0.055:.3f} {y}
  Angles 0 {90 if x > 0 else -90} 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2 {board[1]}
 }}
 BaseCoverage 0.1
 m_iCompartmentSection 1
}}'''


FLAT_STACK = prefab("Unimog_supply_stack", "VehParts", f'''GenericEntity : "{{0527710F8BE6CB02}}Prefabs/Props/Military/SupplyBox/SupplyStack/SupplyStack_Small_01/SupplyStack_Small_01_Vehicle_CanvasTruck.et" {{
 ID "@ID@"
 components {{
  SCR_ResourceComponent "{{5D247A59598D71AE}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D3CDAE74F1A6127}}" {{
     m_fResourceValueCurrent {FLAT_SUPPLIES // 2}
     m_fResourceValueMax {FLAT_SUPPLIES // 2}
    }}
   }}
  }}
 }}
}}''')
q = f"SCR_ResourceEncapsulatorContainerQueue {I('supplyqueue')} : \"{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf\" {{\n     }}\n"
assert q in STORE
FLAT_STORE = STORE.replace(q, q + f'''     m_aActions {{
      SCR_ResourceEncapsulatorActionChangeDecay {I("supplydecay")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeGain {I("supplygain")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeOnEmptyBehavior {I("supplyempty")} {{
       m_eOnEmptyBehavior HIDE
      }}
      SCR_ResourceEncapsulatorActionChangeResourceValue {I("supplyvalue")} {{
       m_fResourceValueCurrent 0
      }}
     }}
''') + f'''  Andx_UnimogSuppliesComponent {I("supplyscript")} {{
  }}
'''      # as on the KAT1: starts empty, an empty stack hides
B_REAR = MAN["Unimog_Truck"]["bones"]["v_flatbed_gate"][1]


def board_door(s):
    """over the lowered side board, s: -1 left, 1 right"""
    side = "l" if s < 0 else "r"
    points = nl.join(f'''{k} PointInfo {I(f"board{side}{k}")} {{
 PivotID "v_root"
 Offset {2.0 * s} 0 -1.1
 Angles 0 {t} 0
}}''' for k, t in (("EntryPositionInfo", -90 * s), ("ExitPositionInfo", -90 * s), ("ExitTeleportPositionInfo", 90 * s)))
    return f'''CompartmentDoorInfo {I("doorboard" + side)} {{
 AnimDoorIndex 2
 ContextName "board_{side}"
{indent(points, 1)}
 FakeDoor 1
}}'''


CLOTH_KEPT = {n: p for n, p in CLOTH_PARTS.items() if n != "Flatbed_Strap"}
STORAGE = game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16')


def canvas_actions(*which):
    return [f'''Andx_UnimogCanvas{cls}Action {I("canvas" + ctx)} {{
 ParentContextList {{
  "{ctx}"
 }}
 Duration {t}
{more}}}''' for cls, ctx, t, more in (("Fit", "canvas", 10, ""), ("Flap", "flap", 2, ""), ("Side", "side_l", 2, " m_iSide 0" + nl), ("Side", "side_r", 2, " m_iSide 1" + nl)) if cls in which]


def board_actions(inside):
    return [flap("board" + s, ("Flatbed_Board_" + s,), ["board_" + s.lower()] + [f"board_{s.lower()}_int"] * inside, "Open side board", "Close side board").replace("Andx_UnimogSignalAction", "Andx_UnimogBoardAction", 1)[:-1] + f" m_iSide {int(s == 'R')}" + nl + "}" for s in "LR"]


BOARD_PLACES = [context(f"board_{s}{i}", f"v_flatbed_board_{s}", "0 0.25 0", 0.8, f"0 {b} 0") for s, a in (("l", -90), ("r", 90)) for i, b in (("", a), ("_int", -a))]      # _int: from the seats
CANVAS_PLACES = [context("canvas", "v_root", f"0.8 2.3 {B_REAR}", 0.5), *(context(f"side_{s}", "v_root", f"{x} 2.15 -1.2", 0.9) for s, x in (("l", -1.1), ("r", 1.1)))]
FLAP_PLACE = context("flap", "v_root", f"0 2.5 {B_REAR}", 0.6)


def bed_slots(parts, cloths):
    """boards, gate, bows and what else stands on the bed, then the canvas"""
    return [f'''EntitySlotInfo {n} {{
 {placed("Unimog_" + n) if n in ("Flatbed_Winch", "Flatbed_Seats") else f'PivotID "v_{n.lower()}"'}
 MergePhysics {int(n != "Flatbed_Bows")}
 Prefab {ref(FLAT_PARTS[n])}
}}''' for n in parts] + [f'''EntitySlotInfo {n} {{
 PivotID "v_root"
 Prefab {ref(p)}
}}''' for n, p in cloths.items()]


BED = ["Flatbed_Board_L", "Flatbed_Board_R", "Flatbed_Gate", "Flatbed_Bows"]


GUN_CREW = """    m_aOccupantFillCompartmentTypes {
     PILOT TURRET CARGO
    }
"""


def flatbed(troops, gun=False):
    """with the MG3 the gunner stands in the hatch above the seat of the co-driver, who is missing then"""
    name = ("Unimog_Flatbed_Troops" if troops else "Unimog_Flatbed_Supplies") + "_MG3" * gun; more = ["supplies"] * (not troops) + ["MG3"] * gun; title = "LKW 2t mil" + (f" ({', '.join(more)})" if more else "")
    seats = f'''   DoorInfoList {{
    CompartmentDoorInfo {I("doorgate")} {{
     AnimDoorIndex 2
     ContextName "door_rear"
{indent(nl.join(f"{k} {rear_point('gate' + k, round(B_REAR - 1.0, 2), t)}" for k, t in (("EntryPositionInfo", 0), ("ExitPositionInfo", 0), ("ExitTeleportPositionInfo", 180))), 5)}
     FakeDoor 1
    }}
{indent(nl.join(board_door(s) for s in (-1, 1)), 4)}
   }}
   CompartmentSlots {{
{indent(nl.join([CODRIVER] * (not gun) + [outward(*b) for b in FLAT_SEATS]), 4)}
   }}
''' if troops else "" if gun else f'''   CompartmentSlots {{
{indent(CODRIVER, 4)}
   }}
'''
    belts = f'''   MultiSlots {{
    MultiSlotConfiguration {I("belts")} {{
     SlotTemplate InventoryStorageSlot MG3_Belt {{
      Prefab {BELT}
     }}
     NumSlots 4
    }}
   }}
''' if gun else ""      # the box on the gun and four more, as on the KAT1. The real truck carries 500 rounds in two boxes
    slots = cab("Cab_Rear_Two", "Cab_Roof_MG3" if gun else "Cab_Roof") + [f'''RegisteringComponentSlotInfo Turret {{
 {placed("Unimog_Mount")}
 Prefab {ref(MOUNT)}
 DisablePhysicsInteraction 1
 RegisterActions 1
 RegisterDamage 1
 RegisterControllers 1
 RegisterWeapons 1
 RegisterCompartments 1
}}'''] * gun + [f'''RegisteringComponentSlotInfo Body {{
 Prefab {ref(FLATBED_BODY)}
}}'''] + bed_slots([n for n in FLAT_PARTS if troops or n != "Flatbed_Seats"], CLOTH_PARTS if troops else CLOTH_KEPT) + ([] if troops else [f'''EntitySlotInfo SupplyStorage_{i + 1:02} {{
 PivotID "v_root"
 Offset {(-0.545, 0.545)[i]} {SIZE["bed"]} -0.85
 Angles 0 {(1.2, 179.1)[i]} 0
 MergePhysics 1
 Prefab {ref(FLAT_STACK)}
}}''' for i in range(2)])
    places = [context("door_rear", "v_root", f"0 1.45 {B_REAR}", 0.75, "0 180 0"), context("door_rear_int", "v_root", f"0 1.75 {B_REAR + 0.15:.2f}", 0.6), *BOARD_PLACES, *CANVAS_PLACES, FLAP_PLACE]
    acts = [flap("gate", ("Flatbed_Gate",), ["door_rear", "door_rear_int"], "Open tailgate", "Close tailgate"), *board_actions(True), STORAGE, *canvas_actions("Fit", "Flap", "Side")]
    if troops: places += [context("over_" + n, "v_root", f"{x * 1.2:.2f} {SIZE['bed_seat'] + 0.3:.2f} {y}", 0.3) for n, x, y in FLAT_SEATS]
    else: acts += supply_actions("door_rear")
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {FLAT_MASS}
  }}
  Andx_UnimogMarkingsComponent {I("markings")} {{
   m_eEmblem 2
   m_eSymbol {4 if troops else 5}
  }}
''' + (f'''  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
{seats}  }}
''' if seats else "") + f'''  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    m_aAuthoredLabels + {{
     {"TRAIT_PASSENGERS_LARGE" if troops else "TRAIT_SUPPLYSTORAGE_LARGE"}{" TRAIT_ARMED" * gun}
    }}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
{GUN_CREW * gun}    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {(150 if troops else 130) + 100 * gun}
     }}
    }}
   }}
  }}
  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
    }}
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 400000
   m_fMaxWeight {1000 if troops else 2000}
{belts}  }}
{"" if troops else FLAT_STORE}{CANVAS}{("   m_sStrap " + ref(XOB["Unimog_Flatbed_Strap"]) + nl) if troops else ""}  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join(slots), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(places), 4)}
   }}
   additionalActions {{
{indent(nl.join(acts), 4)}
   }}
  }}
 }}{"" if troops else nl + " m_eVehicleType SUPPLY_TRUCK"}
}}''')


FLATBEDS = [flatbed(troops, gun) for gun in (False, True) for troops in (True, False)]
