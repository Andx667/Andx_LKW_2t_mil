"""Roof and rear wall of the cab, the vehicles KrKw and BAT. Part of tools/build_addon.py"""
from unimog.medical import *      # with everything that the parts before it define

# ---------------------------------------------------------------- roof and rear wall of the cab: parts of their own (model/cab_variants.py)
CAB_PARTS = {n: prefab("Unimog_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB["Unimog_" + n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_UnimogPartComponent {I(n + "part")} {{
   m_sWreckModel {ref(XOB["Unimog_" + n + "_Wreck"])}
  }}
 }}
}}''') for n in ("Cab_Rear", "Cab_Rear_Two", "Cab_Roof", "Cab_Roof_MG3")}


def placed(model):
    """parts that stay on the wreck hang by their offset: the burnt truck has none of the bones, on a missing one they fall to the middle of the truck"""
    return 'PivotID "v_root"\n Offset ' + " ".join(f"{MAN['places'][model][i]:g}" for i in (0, 2, 1))


def cab(rear, roof):
    return [f'''EntitySlotInfo {slot} {{
 {placed("Unimog_" + n)}
 Prefab {ref(CAB_PARTS[n])}
}}''' for slot, n in (("CabRear", rear), ("CabRoof", roof))]


def medic(name, context, x):
    """seat at the front wall, facing the patients"""
    return f'''SCR_DoctorCompartmentSlot {name} : "{{947BA1327F79D513}}Prefabs/Vehicles/Wheeled/M998/Configs/MedicCompartment_M997.conf" {{
 CompartmentAction Andx_UnimogGetInAction "{{{CARGO_IDS[0]}}}" {{
  ParentContextList {{
   "door_rear" "door_side"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int", "door_side_int"]), 1)}
 SwitchSeatAction SCR_SwitchSeatAction "{{{CARGO_IDS[3]}}}" {{
  ParentContextList {{
   "{context}"
  }}
 }}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "v_root"
  Offset {x} {SIZE["floor"] + 0.42:.2f} 0.00
  Angles 0 180 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2 3
 }}
 UIInfo UIInfo "{{50870A10CE897250}}" {{
  Name "#AR-VehiclePosition_Doctor"
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
}}'''


def fixed(n, p):
    """slot of a part that stays where it is"""
    return f'''EntitySlotInfo {n} {{
 {placed("Unimog_" + n)}
 MergePhysics 1
 Prefab {ref(p)}
}}'''


def ambulance(bat):
    """KrKw: four patients, one medic. BAT: only the left side carries patients, two seats for treating, more supplies, generator and air conditioner"""
    name, title = ("Unimog_BAT", "LKW 2t mil BAT") if bat else ("Unimog_KrKw", "LKW 2t mil KrKw")
    beds, seats = ([b for b in list_ if "_l_" in b[0] or not bat] for list_ in (BEDS, SEATS))
    sides = (("l", -0.7), ("r", 0.7))[:1 if bat else 2]
    medics = [("Doctor", "doctor", SIZE["bat_seats"]["doctor"]), ("Medic", "medic", SIZE["bat_seats"]["medic"])] if bat else [("Doctor", "doctor", 0)]
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
{f"""  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {BAT_MASS}
  }}
""" if bat else ""}  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
    CompartmentDoorInfo {I("doorrear")} {{
     AnimDoorIndex 2
     ContextName "door_rear"
{indent(nl.join(f"{k} {rear_point(k, REAR - d, t)}" for k, d, t in (("EntryPositionInfo", 0.8, 0), ("ExitPositionInfo", 0.8, 0), ("ExitTeleportPositionInfo", 0.8, 180))), 5)}
     FakeDoor 1
    }}
    CompartmentDoorInfo {I("doorside")} {{
     AnimDoorIndex 2
     ContextName "door_side"
{indent(nl.join(f"""{k} PointInfo {I("side" + k)} {{{{
  PivotID "v_root"
  Offset 1.9 0 {(SIDE[1] - 0.45):.2f}
  Angles 0 {t} 0
 }}}}""".replace("{{", "{").replace("}}", "}") for k, t in (("EntryPositionInfo", -90), ("ExitPositionInfo", -90), ("ExitTeleportPositionInfo", 90))), 5)}
     FakeDoor 1
    }}
   }}
   CompartmentSlots {{
{indent(nl.join([CODRIVER, *(patient(*b) for b in beds)]), 4)}
{indent(nl.join(medic(*m) for m in medics), 4)}
{indent(nl.join(bench(*b) for b in seats), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    m_aAuthoredLabels + {{
     TRAIT_MEDICAL
    }}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {200 if bat else 185}
     }}
    }}
   }}
  }}
  Andx_UnimogSeatingComponent {I("seating")} {{{nl + "   m_iSides 1" if bat else ""}
  }}
  Andx_UnimogAmbulanceComponent {I("ambulance")} {{
   m_aRearDoors {{
    {" ".join(f'"Unimog_{s}"' for s in REAR_DOORS)}
   }}
   m_aSideDoor {{
    {" ".join(f'"Unimog_{s}"' for s in SIDE_DOOR)}
   }}
  }}
  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
     m_aItemHints {{
      SCR_SupplyAvailableItemHintUIInfo {I("supplyhint")} : "{{B7797523D7C78623}}Configs/Inventory/ItemHints/SupplyAvailable_ItemHint.conf" {{
      }}
     }}
    }}
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 100000
   m_fMaxWeight 870
  }}
{STORE}{LAMPS}{SIREN_SOUND}  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
    RegisteringComponentSlotInfo Body {{
     Prefab {ref(BAT_BOX if bat else BOX)}
    }}
{indent(nl.join(cab("Cab_Rear", "Cab_Roof")), 4)}
    RegisteringComponentSlotInfo Supplies {{
     Prefab {ref(BAT_LOCKER if bat else LOCKER)}
    }}
    RegisteringComponentSlotInfo Arsenal {{
     Prefab "{{65F17676960CBF58}}{CORE}VirtualSlots/Ambulance_VirtualArsenalSlot.et"
     DisablePhysicsInteraction 1
    }}
{indent(nl.join(f"""EntitySlotInfo {n} [[
 PivotID "{CHANGING.get(n) or MOVES[n][0]}"{nl + " MergePhysics 1" if n.startswith("KrKw_Door") else ""}
 Prefab {ref(p)}
]]""".replace("[[", "{").replace("]]", "}") for n, p in (BAT_LEAVES if bat else LEAVES).items()), 4)}
{indent(nl.join(fixed(n, p) for n, p in ({**BAT_KIT, **GENERATOR} if bat else KIT).items()), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join([context("door_rear", "v_root", f"0 1.45 {REAR}", 0.7, "0 180 0"), context("door_rear_int", "v_root", f"0 1.45 {REAR}", 0.7), context("door_side", "v_root", f"1.15 1.75 {SIDE[1] - 0.45:.2f}", 0.6, "0 90 0"), context("door_side_int", "v_root", f"1.0 1.75 {SIDE[1] - 0.45:.2f}", 0.5), context("room_light", "v_root", f"0.95 2.0 {REAR + 0.25:.2f}", 0.3), *(context(c, "v_root", f"{x} {SIZE['floor'] + 0.7:.2f} -0.15", 0.25) for _, c, x in medics), *(context("over_" + n, "v_root", f"{x * 0.6:.2f} {z + 0.3:.2f} {BED_Y}", 0.3) for n, x, z in beds), *(context("over_" + n, "v_root", f"{x:.2f} {SIZE['floor'] + 0.75:.2f} {y}", 0.3) for n, x, y in seats), *(context("seating_" + s, "v_root", f"{x} {SIZE['floor'] + 0.55:.2f} {REAR + 0.12:.2f}", 0.35) for s, x in sides)]), 4)}
   }}
   additionalActions {{
{indent(flap("rear", REAR_DOORS, ["door_rear", "door_rear_int"], "Open rear doors", "Close rear doors"), 4)}
{indent(flap("side", SIDE_DOOR, ["door_side", "door_side_int"], "Open side door", "Close side door"), 4)}
{indent(nl.join(supply_actions("door_rear")), 4)}
{indent(game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16'), 4)}
{indent(beacon_action(), 4)}
{indent(siren_action(), 4)}
{indent(nl.join(f"""Andx_UnimogSeatingAction {I("seating" + s)} [[
 ParentContextList [[
  "seating_{s}"
 ]]
 Duration 2
 m_iSide {i}
]]""".replace("[[", "{").replace("]]", "}") for i, (s, _) in enumerate(sides)), 4)}
    Andx_UnimogRoomLightAction {I("actroom")} {{
     ParentContextList {{
      {" ".join(chr(34) + m[1] + chr(34) for m in medics)} "room_light"
     }}
     Duration 0.2
     "Sort Priority" 30
    }}
   }}
  }}
 }}
}}''')


KRKW, BAT = ambulance(False), ambulance(True)
