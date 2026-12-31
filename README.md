# Andx' LKW 2t mil

Bundeswehr LKW 2t mil in nine versions for Arma Reforger, by [Andx](https://github.com/Andx667).

![LKW 2t mil KrKw](workshop/preview.jpg)

| Version | Carries |
| --- | --- |
| **KrKw**, ambulance | Driver, co-driver, medic, and 4 lying, 2 lying and 3 seated, or 6 seated |
| **BAT**, mobile treatment | Driver, co-driver, doctor, medic, and 2 lying or 3 seated |
| **Flatbed, troops** | Driver, co-driver, 8 on the bed |
| **Flatbed, supplies** | Driver, co-driver, 400 supplies |
| **Flatbed with MG3**, troops or supplies | A gunner instead of the co-driver |
| **Command post** | Driver, co-driver, 2 operators, spawn point |
| **Engineers** | Driver, co-driver, 300 supplies, builds fortifications |
| **Maintenance** | Driver, co-driver, 200 supplies, repairs and rearms |

**All:** Flecktarn paint, blackout lights, convoy flags, live mirrors, and changeable plates and signs.

**KrKw and BAT:** a medical box with doors, stretchers and benches that work, a medic seat that reaches every patient, a healing station, blue lights and a siren.

**Flatbed:** canvas with sides and flap to roll up, side boards and tailgate to fold down, and an MG3 on a turning ring.

**Command post:** a cabin with ladder, supports and masts that set up in seconds. **Engineers** and **maintenance** use the building and repairing of the game.

The ambulance's emblem is the Red Crystal; red cross or none can be chosen.

**Requires** the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C) (about 4 GB) and Andx Core, the shared base of our vehicle mods. ACE Medical is supported, but not needed.

**Status:** version 1.0.0, the Workshop follows. Works in Workbench and on a local dedicated server with one connected player. Not tested with several players. See the [known limits](docs/known-limits.md).

## Quick start

1. Install Arma Reforger and Arma Reforger Tools. Subscribe to the Bundeswehr Mod in the game's Workshop. Put the repository `Andx_Core` next to this one.
2. In the Workbench launcher, add the existing projects `Andx_Core/addon/addon.gproj` and `addon/addon.gproj`, then open the second.
3. Run `python tools/workbench.py import` to build the resources.
4. Place a truck from `Prefabs/Vehicles/Wheeled/Unimog/`, for example `Unimog_KrKw.et`, in the World Editor.

## More

- [User guide](https://andx667.github.io/Andx_LKW_2t_mil/): separate parts for players, Game Masters and mission makers
- [Contributing](CONTRIBUTING.md): tools, folders and rules
- [Origin](ORIGIN.md): how the model was made by an AI, and its sources
- [Technical notes](docs/technical.md): truck and body, components
- [Plan and data](model/PLAN.md): sizes, sources, test results

## License

[Arma Public License](LICENSE): non-commercial use in Arma games only, with attribution.

Exception: the MG3 is based on [Mg3 Machine Gun](https://sketchfab.com/3d-models/mg3-machine-gun-50075494a92b4400a18a5217dae822d2) by kingstonlee96 and stays under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see [its license note](model/third_party/mg3_kingstonlee96/LICENSE.md). The siren is based on [WWS Policecarsiren](https://commons.wikimedia.org/wiki/File:WWS_Policecarsiren.ogg) by Work With Sounds / Konrad Gutkowski and stays under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see [its license note](model/third_party/siren_workwithsounds/LICENSE.md).

A fan project, not affiliated with or endorsed by Bohemia Interactive, Mercedes-Benz, Daimler Truck, the Bundeswehr or the International Red Cross and Red Crescent Movement.
