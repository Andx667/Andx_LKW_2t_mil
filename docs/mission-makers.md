# For mission makers

This page is for people who build missions in the **Arma Reforger Workbench**. Players and Game Masters need nothing from here.

## Place a truck

Drag one of these from `Prefabs/Vehicles/Wheeled/Unimog/` into the world:

| Prefab | Vehicle |
| --- | --- |
| `Unimog_KrKw.et` | Ambulance |
| `Unimog_BAT.et` | Mobile treatment |
| `Unimog_Flatbed_Troops.et` | Troops |
| `Unimog_Flatbed_Troops_MG3.et` | Troops, MG3 |
| `Unimog_Flatbed_Supplies.et` | Supplies |
| `Unimog_Flatbed_Supplies_MG3.et` | Supplies, MG3 |
| `Unimog_Command.et` | Command post |
| `Unimog_Engineers.et` | Engineers |
| `Unimog_Maintenance.et` | Maintenance |

`Unimog_Base.et` in the same folder is only the bare truck. Do not place it.

## How an ambulance starts

For KrKw and BAT. Select it in the **World Editor** and open the component in its object properties.

| Component | Setting | Effect at the start |
| --- | --- | --- |
| **Andx_UnimogMarkingsComponent** | **Emblem** | Red Crystal, red cross or none |
| | see below | Number plate and tactical sign |
| **Andx_UnimogSeatingComponent** | **Seated** | Which sides carry a bench instead of stretchers |
| **Andx_UnimogLampsComponent** | **Beacons** | Blue lights on |
| | **Siren** | Siren on |
| | **Room** | Room light: off, white or blackout |
| **Andx_UnimogAmbulanceComponent** | **Healing** | Healing station: full, stabilise or off |

## How a flatbed starts

| Component | Setting | Effect at the start |
| --- | --- | --- |
| **Andx_UnimogCanvasComponent** | **Fitted** | Canvas is up |
| | **Camouflage** | Flecktarn instead of olive |
| | **Left Up**, **Right Up** | Side rolled up |
| | **Flap Closed** | Flap at the rear hangs down |
| **Andx_UnimogMarkingsComponent** | **Emblem** | None by default |

To leave out the winch, open **SlotManagerComponent** and empty the **Prefab** of the slot `Flatbed_Winch`.

## How the special vehicles start

| Vehicle | Component | Setting | Effect at the start |
| --- | --- | --- | --- |
| Command post | **Andx_UnimogCommandPostComponent** | **Set Up** | Set up, players can spawn |
| | | **Door Open** | Door open, only while set up |
| Maintenance | **Andx_UnimogWorkshopComponent** | **Set Up** | Workshop set up |
| | **Andx_UnimogLampsComponent** | **Beacons** | Orange beacons on |

The engineers truck starts with the sides of its canvas rolled up, so that the load shows.

## Convoy flag

**Andx_UnimogFlagComponent**, setting **Flag**: none, blue or green. It is on every truck.

## Window covers

**Andx_UnimogWindowCoversComponent**, setting **Fitted**: the truck starts with covers on windows and headlamps. It is on every truck.

## Number plate and tactical sign

All of it is in **Andx_UnimogMarkingsComponent**. The truck updates front and rear together.

| Setting | Effect | Default |
| --- | --- | --- |
| **Plate Number** | Six digits after `Y-` | `435207` |
| **Plate Taped** | Both plates are covered with olive tape | off |
| **Symbol** | Sign in the frame | `MedicalCentre`, another one on each other version |
| **Echelon** | Unit size above the frame | `Company` |
| **Left** | Up to 2 characters left of the frame | `2` |
| **Right** | Up to 3 characters right of the frame | empty |
| **Dark Sign** | Black instead of white, for light paint | off |

Letters A-Z and digits work. Any other character leaves an empty space.

`FDGOUltras` is the sign of the FDGO Ultras. The mark on top of it is the unit size `Company`. With both texts empty it looks like the original.

!!! tip "One prefab per unit"

    To use the same settings in several missions, create your own prefab that inherits from `Unimog_KrKw.et` and set the values there.

## Conflict

Neither this mod nor the Bundeswehr Mod brings a Conflict scenario with the Bundeswehr as a side. In your own scenario vehicle depots offer KrKw, BAT, troop truck, supply truck and command post by themselves, but not the MG3 versions, the engineers and the maintenance truck, if your faction

1. is a `SCR_CampaignFaction`, and
2. uses the vehicle catalogue of the Bundeswehr Mod, `Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf`.

The prices are in the [list of vehicles](vehicles.md). The KrKw costs the same as the game's M997, the command post as much as its command trucks.

A depot has room for 20 vehicles of all mods together. With several vehicle mods some may not show up.
