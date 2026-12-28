"""Cabin FM I on the flatbed. Part of tools/build_addon.py"""
from unimog.flatbeds import *      # with everything that the parts before it define

# ---------------------------------------------------------------- command post: cabin FM I on the flatbed. Everything that moves hangs in a slot of its own and is moved by Andx_UnimogCommandPostComponent
POST = SIZE["fm1"]
POST_MASS = 5530 + 1450 + 200      # flatbed truck, cabin with equipment (estimate), crew
spot = lambda p: f"{p[0]:g} {p[2]:g} {p[1]:g}"      # from the model's axes to the game's
POST_BODY = prefab("Unimog_body_command_post", "VehParts", f'''GenericEntity : "{{059484D1484C4F3F}}{CORE}Vehicle_Command_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_Flatbed"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_FM1_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_FM1_Wreck"])}
  }}
 }}
 {{
  SCR_RadioVehicleSpawnPoint : "{{07CBFE3AFABFB760}}Prefabs/MP/Spawning/RadioVehicleSpawnPoint.et" {{
   ID "{guid("postspawn")}"
   components {{
    SCR_SpawnPointAreaMeshComponent "{{56C25DC99E04349A}}" {{
     m_fHeight 0
    }}
   }}
   coords 0 0 {POST["rear"] - 4:.2f}
   m_Info SCR_UIInfo "{{5E3EA4953A7E903F}}" {{
    Name "Unimog 435 (command post)"
   }}
  }}
 }}
}}''')      # hit zone and spawn point as on the game's command truck. Height 0: otherwise the Game Master draws the area for spawning as a white wall
kinematic = lambda n: f'''  RigidBody {I(n + "body")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
'''
POST_PARTS = {"FM1": part("FM1"), "FM1_Room": part("FM1_Room", more=f'''  ParametricMaterialInstanceComponent {I("roomglow")} {{
   EmissiveMultiplier 0
  }}
'''), "FM1_Door": part("FM1_Door", more=kinematic("FM1_Door")), "FM1_Ladder": part("FM1_Ladder", child=f'''
 {{
  GenericEntity {{
   ID "{guid("postrail")}"
   components {{
    MeshObject {I("postrailmesh")} {{
     Object {ref(XOB["Unimog_FM1_Rail"])}
    }}
    Hierarchy {I("postrailhierarchy")} {{
    }}
   }}
   coords {spot([a - b for a, b in zip(POST["rail"], POST["ladder"])])}
  }}
 }}'''), **{n: part(n) for n in ("FM1_Masts", *(f"FM1_Mast_{k}" for k in (1, 2, 3, 4, "Rods", "Cable")), "FM1_Legs", "FM1_Feet")}}
POST_BOARDS = {f"Flatbed_Board_Bare_{s}": part(f"Flatbed_Board_Bare_{s}", more=kinematic("bare" + s)) for s in "LR"}      # without the rails for the canvas; the wreck has them
POST_SEATS = [("Operator_1", "op1", POST["op1"][0], POST["op1"][1] - 0.045, 0), ("Operator_2", "op2", POST["op2"][0] + 0.045, POST["op2"][1], -90)]      # before the front desk and at the computer. The pose of the medic, as on the seats of the flatbed: 0.17 m before the back

# LOST, the battle management system of the Bundeswehr Mod (dependency), on the computer of the second operator. Only its components, layout and material are linked, no files copied. It runs from the battery, so also while driving.
# Its component hides the whole entity while LOST is off, so the glass is a model of its own (model/desk_screen.py)
LOST_USERS = '"Operator_1" "Operator_2"'
LOST_AT = MAN["Unimog_FM1_Screen"]["place"]
LOST_SCREEN = prefab("Unimog_FM1_Screen", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  BWAR_BMSScreenComponent {I("lostscreen")} {{
   m_sLayout "{{7E2A5C93D14B6F08}}UI/layouts/BMS/BWAR_BMS_Screen_RODA.layout"
   m_aViewerCompartments {{
    {LOST_USERS}
   }}
   m_fMapPhysicalWidth {MAN["Unimog_FM1_Screen"]["live"] * 0.95:.2f}
   m_iDayEmissive 200
   m_iNightEmissive 8
  }}
  MeshObject {I("lostmesh")} {{
   Object {ref(XOB["Unimog_FM1_Screen"])}
   Materials {{
    MaterialAssignClass {I("lostassign")} {{
     SourceMaterial "Screen_LOST"
     AssignedMaterial "{{3C7A9E15B2D84F60}}Assets/Vehicles/Wheeled/Boxer/Modules/ModuleParts/Data/BWAR_Boxer_BMS_Screen.emat"
    }}
   }}
  }}
  Hierarchy {I("losthierarchy")} {{
  }}
  ParametricMaterialInstanceComponent {I("lostmaterial")} {{
  }}
 }}
}}''')
LOST = f'''  BWAR_BMSComponent {I("lost")} {{
   m_aUserCompartments {{
    {LOST_USERS}
   }}
   m_OwnSymbol SCR_MilitarySymbol {I("lostsymbol")} {{
    m_Identity BLUFOR
    m_Dimension LAND
    m_Icons 65536
   }}
   m_aBootCredits {{
    "Loading map data" "Checking position" "Starting data link"
   }}
  }}
'''      # icon: 65536 mobile headquarters
LOST_PLACES = [context("bms", "v_root", spot(LOST_AT), 0.13), context("bms_power", "v_root", spot((LOST_AT[0] + 0.02, LOST_AT[1] + 0.14, LOST_AT[2] - 0.165)), 0.05)]      # picture; the keys below it
LOST_ACTIONS = [f'''BWAR_BMS{k}UserAction {I("actlost" + k)} {{
 ParentContextList {{
  "{c}"
 }}
 UIInfo SCR_ActionUIInfo {I("actlostinfo" + k)} {{
  Name "#BWAR-BMS-{name}"
 }}{more}
}}''' for k, c, name, more in (("Open", "bms", "Open", ""), ("Zoom", "bms", "Zoom", "\n Duration -1\n PerformPerFrame 1"), ("Follow", "bms", "FollowOn", ""), ("Power", "bms_power", "PowerOn", ""))]
LOST_SLOT = f'''EntitySlotInfo LOST_Screen {{
 PivotID "v_root"
 Offset {spot(LOST_AT)}
 Prefab {ref(LOST_SCREEN)}
}}'''


def operator(name, key, x, y, turn):
    get_in, _, _, switch, over, door_out = CARGO_IDS
    return f'''CargoCompartmentSlot {name} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
 CompartmentAction Andx_UnimogCabinGetInAction "{{{get_in}}}" {{
  ParentContextList {{
   "door_rear"
  }}
 }}
{indent(get_out_box(name, ["door_rear_int"]), 1)}
 SwitchSeatAction SCR_SwitchSeatAction "{{{switch}}}" {{
  ParentContextList {{
   "{key}"
  }}
 }}
 AdditionalActions {{
  SCR_RemoveCasualtyUserAction "{{{over}}}" {{
   ParentContextList {{
    "{key}"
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
  Offset {x:.3f} {POST["floor"] + 0.41:.3f} {y:.3f}
  Angles 0 {turn} 0
 }}
 SkipCharacterDoorAnimationsFromSeat 1
 SeatType 4
 DoorInfoList {{
  2
 }}
 UIInfo UIInfo "{{50870A10CE897250}}" {{
  Name "Operator"
 }}
 BaseCoverage 0.3
 m_iCompartmentSection 1
}}'''


def command_post():
    name, rear = "Unimog_Command", POST["rear"]
    slots = cab("Cab_Rear", "Cab_Roof") + [f'''RegisteringComponentSlotInfo Body {{
 Prefab {ref(POST_BODY)}
}}'''] + [fixed(n, POST_PARTS[n]) for n in ("FM1", "FM1_Room")] + [fixed(n, RUNNING[n]) for n in RUNNING] + [f'''EntitySlotInfo {n} {{
 {placed("Unimog_" + n)}
 Prefab {ref(p)}
}}''' for n, p in POST_PARTS.items() if n not in ("FM1", "FM1_Room")] + [f'''EntitySlotInfo {n} {{
 PivotID "v_flatbed_board_{n[-1].lower()}"
 MergePhysics 1
 Prefab {ref(p)}
}}''' for n, p in POST_BOARDS.items()] + [LOST_SLOT]
    places = [context("door_rear", "v_root", f"0 1.9 {rear - 0.1:.2f}", 0.8, "0 180 0"), context("door_rear_int", "v_root", f"-0.02 2.2 {rear + 0.1:.2f}", 0.5), context("post", "v_root", f"-0.75 1.6 {rear - 0.1:.2f}", 0.7, "0 180 0"), *(context(f"board_{s}", f"v_flatbed_board_{s}", "0 0.25 0", 0.8, f"0 {a} 0") for s, a in (("l", -90), ("r", 90))), *(context(k, "v_root", f"{x:.2f} {POST['floor'] + 0.75:.2f} {y:.2f}", 0.35) for _, k, x, y, _ in POST_SEATS), *LOST_PLACES]
    acts = [f'''Andx_UnimogStationAction {I("actpost")} {{
 ParentContextList {{
  "post" "door_rear"
 }}
 Duration 3
 "Sort Priority" 25
}}''', f'''Andx_UnimogCabinDoorAction {I("actcabindoor")} {{
 ParentContextList {{
  "door_rear" "door_rear_int"
 }}
 Duration 0.5
 "Sort Priority" 20
}}''', *(flap("bare" + s, ("Flatbed_Board_" + s,), ["board_" + s.lower()], "Open side board", "Close side board") for s in "LR"), game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["post"], chr(10) + ' "Sort Priority" 16'), *LOST_ACTIONS]
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {POST_MASS}
  }}
  Andx_UnimogMarkingsComponent {I("markings")} {{
   m_eEmblem 2
   m_eSymbol 13
  }}
  Andx_UnimogCommandPostComponent {I("postscript")} {{
   m_vLadderStowed {spot(POST["ladder"])}
   m_vLadderSet {spot(POST["ladder_set"])}
   m_vRail {spot([round(a - b, 4) for a, b in zip(POST["rail"], POST["ladder"])])}
   m_vHinge {spot(POST["door"])}
   m_vCabin {spot(POST["room"])}
   m_fRaise {POST["raise"][2]:g}
   m_vLampFront {spot(POST["lamp_2"])}
   m_vLampRear {spot(POST["lamp_1"])}
   m_vGenerator {spot(MAN["places"]["Unimog_Generator"])}
  }}
{LOST}  BaseRadioComponent "{{51EAE034CD7B7A2C}}" {{
   "Turned on" 1
   Transceivers {{
    RelayTransceiver "{{5A9ABE5DB2EE7018}}" {{
     "Transmitting Range" 2000
    }}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
    CompartmentDoorInfo {I("doorcabin")} {{
     AnimDoorIndex 2
     ContextName "door_rear"
{indent(nl.join(f"{k} {rear_point('cabin' + k, round(rear - 1.5, 2), t)}" for k, t in (("EntryPositionInfo", 0), ("ExitPositionInfo", 0), ("ExitTeleportPositionInfo", 180))), 5)}
     FakeDoor 1
    }}
   }}
   CompartmentSlots {{
{indent(nl.join([CODRIVER, *(operator(*s) for s in POST_SEATS)]), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "Unimog 435 (command post)"
    Icon "{{69691B5E759C0362}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck_Command.edds"
    IconSetName ""
    m_aAuthoredLabels + {{
     TRAIT_RADIO
    }}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value 420
     }}
     SCR_EntityBudgetValue {I("rankSERGEANT")} {{
      m_BudgetType RANK_SERGEANT
      m_Value 3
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
   MaxCumulativeVolume 100000
   m_fMaxWeight 300
  }}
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
 }}
 m_eVehicleType COMM_TRUCK
}}''')


COMMAND = command_post()
