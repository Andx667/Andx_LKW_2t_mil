"""Engineers and maintenance. Part of tools/build_addon.py"""
from unimog.command_post import *      # with everything that the parts before it define

# ---------------------------------------------------------------- engineers and maintenance: flatbed with canvas and a fixed load. Building and repairing are the game's own
KIT_MASS = 5530 + 1300 + 200      # flatbed truck, load (estimate), crew


def loaded(name, title, symbol, traits, price, volume, weight, slots, scripts, places, acts, icon="", items="", kind=""):
    """a flatbed with a fixed load"""
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {KIT_MASS}
  }}
  Andx_UnimogMarkingsComponent {I("markings")} {{
   m_eEmblem 2
   m_eSymbol {symbol}
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   CompartmentSlots {{
{indent(CODRIVER, 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
{icon}    m_aAuthoredLabels + {{
     {traits}
    }}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {price}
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
   MaxCumulativeVolume {volume}
   m_fMaxWeight {weight}
{items}  }}
{scripts}  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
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
 }}{kind}
}}''')


def tools(key, item, count):
    """items the truck brings along"""
    return f'''   MultiSlots {{
    MultiSlotConfiguration {I(key)} {{
     SlotTemplate InventoryStorageSlot {key} {{
      Prefab "{item}"
     }}
     NumSlots {count}
    }}
   }}
'''


body = lambda p: f'''RegisteringComponentSlotInfo Body {{
 Prefab {ref(p)}
}}'''
KITS = {"Engineer_Kit": part("Engineer_Kit", "Unimog_Engineer_Kit_Wreck"), "Workshop_Kit": part("Workshop_Kit", "Unimog_Workshop_Kit_Wreck"), "Workshop_Wall": part("Workshop_Wall"), "Workshop_Door": part("Workshop_Door", more=kinematic("Workshop_Door")), "Workshop_Step": part("Workshop_Step")}
BUDGETS = [("CAMPAIGN", "SCR_CampaignBuildingBudgetToEvaluateData"), *(("RANK_" + r, "SCR_CampaignBuildingRankBudgetToEvaluateData") for r in ("PRIVATE", "CORPORAL", "SERGEANT", "LIEUTENANT", "CAPTAIN", "MAJOR", "COLONEL", "GENERAL"))]
PROVIDER = f'''  SCR_CampaignBuildingProviderComponent {I("provider")} {{
   m_sProviderDisplayName "LKW 2t mil"
   m_bUserActionActivationOnly 1
   m_bAnyFactionCanUse 1
   m_fBuildingRadius 35
   m_aBudgetsToEvaluate {{
{indent(nl.join(f"{c} {I('budget' + b)} {{" + nl + f" m_eBudget {b}" + nl + "}" for b, c in BUDGETS), 4)}
   }}
   m_aAvailableTraits {{
    TRAIT_FORTIFICATION THEME_MILITARY
   }}
  }}
'''      # values of the game's engineers truck, but no headquarters (Andx)
ENGINEERS = loaded("Unimog_Engineers", "LKW 2t mil (engineers)", 7, "TRAIT_SUPPLYSTORAGE_LARGE", 190, 100000, 500,
    cab("Cab_Rear_Two", "Cab_Roof") + [body(FLATBED_BODY)] + bed_slots(BED + ["Flatbed_Winch"], CLOTH_KEPT) + [fixed("Engineer_Kit", KITS["Engineer_Kit"]), f'''RegisteringComponentSlotInfo Supplies {{
 Prefab {ref(ENGINEER_LOCKER)}
}}'''],
    STORE + PROVIDER + CANVAS + "   m_bLeftUp 1\n   m_bRightUp 1\n  }\n",
    [context("door_rear", "v_root", f"0 1.45 {B_REAR}", 0.75, "0 180 0"), *BOARD_PLACES[::2], *CANVAS_PLACES, FLAP_PLACE],
    [f'''SCR_CampaignBuildingStartUserAction {I("actbuild")} {{
 ParentContextList {{
  "door_rear" "board_l" "board_r"
 }}
 UIInfo SCR_ActionUIInfo {I("actbuildui")} {{
  Name "#AR-Campaign_Action_ShowBuildPreview"
  m_sIconName "use"
 }}
 Duration 0.5
 "Sort Priority" 10
}}''', flap("gate", ("Flatbed_Gate",), ["door_rear"], "Open tailgate", "Close tailgate"), *board_actions(False), STORAGE, *canvas_actions("Fit", "Flap", "Side"), *supply_actions("door_rear")],
    items=tools("Spades", "{6E35D94130954509}Prefabs/Items/Equipment/Accessories/ETool_ALICE/ETool_ALICE_FreeRoamBuilding_Gadget.et", 4), kind=nl + " m_eVehicleType SUPPLY_TRUCK")

SHOP = SIZE["shop"]
SHOP_BODY = prefab("Unimog_body_workshop", "VehParts", f'''GenericEntity : "{{B7DE6834C8563C93}}{CORE}Vehicle_RepairBox_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Unimog_Body_Flatbed"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone RepairBox {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
  SCR_ResourceComponent "{{5D82E3A383BE77A8}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D82E3A385761B9A}}" {{
     m_fResourceValueMax {SHOP_SUPPLY}
    }}
   }}
  }}
  ActionsManagerComponent "{{5DE2DEF6ECABCF45}}" {{
   ActionContexts {{
    UserActionContext "{{5DE2DEF6D279E725}}" {{
     Position PointInfo "{{5DE2DEF6DC4530F5}}" {{
      Offset 0.78 1.45 {B_REAR}
      Angles 0 180 0
     }}
     Radius 0.5
    }}
   }}
   additionalActions {{
    SCR_OpenVehicleStorageAction "{{5DE2DEF7E309D125}}" {{
     ParentContextList {{
      "cargo"
     }}
     m_bForceInventoryFromSelf 0
    }}
   }}
  }}
  Andx_UnimogPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB["Unimog_Body_Flatbed_Wreck"])}
  }}
 }}
 {{
  GenericEntity {{
   ID "{guid("workshoprange")}"
   components {{
    SCR_EditableEntityVehicleCompartmentVisibilityChildComponent {I("workshoprange1")} {{
     m_State 96
    }}
    SCR_EditableEntityVisibilityChildComponent {I("workshoprange2")} {{
     Enabled 0
     m_State 96
    }}
    SCR_SupportStationAreaMeshComponent {I("workshoprange3")} {{
     m_vResolution 48
     m_bStretchMaterial 1
     m_Material "{{0A8FAD171DB3DC49}}Assets/Editor/VirtualArea/VirtualArea_01_Focused.emat"
     m_bHideInWorkbench 1
     m_fRadius 9
    }}
    RplComponent {I("workshoprange4")} {{
    }}
    Hierarchy {I("workshoprange5")} {{
    }}
   }}
   coords 0 0 -2.5
  }}
 }}
}}''')      # repairing, salvaging, store and arsenal are those of the game's repair trucks; the last entity shows the Game Master how far it reaches
TUBE = glow("Glow_Tube", "Tube", more=f"  Andx_UnimogPartComponent {I('tubepart')} {{\n  }}\n")
SHOP_BEACONS = {k: [SHOP[k][0], SHOP[k][1], round(SHOP[k][2] + 0.032, 3)] for k in ("beacon_r", "beacon_l")}      # the glass begins 3.2 cm above the base
WORKSHOP = loaded("Unimog_Maintenance", "LKW 2t mil (maintenance)", 14, "TRAIT_REPAIRING TRAIT_ARSENAL TRAIT_SUPPLYSTORAGE_LARGE TRAIT_VEHICLE_REARMING", 125, 100000, 500,
    cab("Cab_Rear_Two", "Cab_Roof") + [body(SHOP_BODY)] + bed_slots(BED, CLOTH_KEPT) + [fixed(n, p) for n, p in ({n: KITS[n] for n in ("Workshop_Kit", "Workshop_Wall")} | RUNNING).items()] + [f'''EntitySlotInfo {n} {{
 {placed("Unimog_" + n)}
 Prefab {ref(KITS[n])}
}}''' for n in ("Workshop_Door", "Workshop_Step")] + [f'''EntitySlotInfo Workshop_Glow {{
 PivotID "v_root"
 Prefab {ref(TUBE)}
}}''', '''RegisteringComponentSlotInfo Arsenal {
 Prefab "{FC2D5D9BB8DE3EA6}Prefabs/Vehicles/Core/VirtualSlots/Repair_VirtualArsenalSlot.et"
 DisablePhysicsInteraction 1
}'''],
    lamps(SHOP_BEACONS, "Orange", '''   m_sName "beacons"
   m_vColour 255 120 10
''') + f'''  Andx_UnimogWorkshopComponent {I("shopscript")} {{
   m_vHinge {spot(SHOP["door"])}
   m_vLadder {spot(SHOP["step"])}
   m_vLampFront {spot(GLOWS["tube"])}
   m_vGenerator {spot(MAN["places"]["Unimog_Generator"])}
  }}
''' + CANVAS.replace(ref(XOB["Unimog_Canvas_Flap"]), ref(XOB["Unimog_Canvas_Flap_Up"])) + "  }\n",      # the flap stays rolled up: the wall is in its place
    [context("workshop", "v_root", f"-0.25 1.6 {B_REAR}", 0.6, "0 180 0"), *BOARD_PLACES[::2], *CANVAS_PLACES],
    [f'''Andx_UnimogStationAction {I("actshop")} {{
 ParentContextList {{
  "workshop"
 }}
 Duration 2
 "Sort Priority" 25
}}''', *board_actions(False), *canvas_actions("Fit", "Side"), beacon_action()],
    icon='''    Description "#AR-EditableEntity_SupportStationSystem_Repair_Description"
    Icon "{B2F6F389EB78D030}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Repair_Truck.edds"
    IconSetName ""
''', items=tools("RepairKit", "{33B2DFDCD0EBA3DB}Prefabs/Items/Equipment/Kits/RepairKit_01/RepairKit_01_wrench.et", 4))
