# Treat and transport

This page is about the ambulance **KrKw**. The [BAT](#the-bat) works the same way, with two patients less and one more seat for treating.

![Four casualties and the medic, seen from the rear](images/four-lying.jpg)

## Load a casualty

1. Park with the rear towards the casualty and some room behind the doors.
2. Bring the unconscious casualty to within **5 m of the rear**.
3. Look at the casualty and use the action to load them into the ambulance. Medics do it twice as fast.

The lower stretchers are filled first, then the upper ones. If the action reports that there is no space, all stretchers are taken, or a side is set up as a [bench](seating.md).

## Treat on the way

![The medic between the stretchers](images/medic.jpg)

The medic sits at the front of the box and reaches **all four patients** from there, also while driving. Look at a patient and treat them as on the ground, with the items you carry.

## The BAT

![Inside the BAT](images/bat-inside.jpg)

The BAT is a **mobile treatment place**, the KrKw the transporter. Differences:

| | KrKw | BAT |
| --- | --- | --- |
| Patients | 4 lying or 6 seated | 2 lying or 3 seated, all on the left |
| Seats for treating | 1, medic | 2, doctor and medic, both reach every patient |
| Supplies | 100 | 200 |

Healing station, doors, storage and lights are the same.

## Healing station

While the ambulance stands, people within **7.5 m of its middle** can be healed much further than elsewhere. Area and strength are the same as at the game's M997 ambulance:

1. **Bandage** the wounded first. Nobody can be healed while bleeding.
2. Take a **medical kit** in your hand.
3. Look at the wounded person and heal them.

How far it goes is up to the Game Master or the mission:

| Setting | Effect |
| --- | --- |
| **Full** (default) | Heals completely |
| **Stabilise** | Heals up to half of the health. For the rest they need a field hospital or another medical station |
| **Off** | No healing station. A medical kit alone heals up to a quarter, as everywhere |

The station heals wounds, not lost **blood**: that takes a saline bag, or time. With ACE Medical other limits apply, see [With ACE](#with-ace).

## Take a casualty out

Use the action at the **rear**, at the **stretcher**, or from the **medic's seat**. Whoever is conscious can also get out on their own.

## Supplies and equipment

- The ambulance holds **100 supplies**, the BAT 200. It starts empty: load and unload it at the rear.
- Medical equipment is available at the rear for supplies.
- **Open storage** at the rear shows what lies in the vehicle.

## With ACE

The ambulance works with **ACE Medical** and does not need it. Tried with the development version (ACE Dev):

| Works | Does not work |
| --- | --- |
| Bandaging from the medic's seat | CPR inside the vehicle |
| Checking vital signs | Airway care inside the vehicle |
| Loading a casualty | |
| Taking a casualty out: ACE puts them on your shoulder | |

ACE itself switches CPR and airway care off in every vehicle. For these, take the casualty out.

!!! tip "Healing station and ACE"

    The station closes wounds much faster than a kit, but it does not replace the medic: blood, cardiac arrest, airway and chest injuries still need the treatment of ACE.

    By default ACE lets every medical kit heal **completely, but ten times slower**. So **Stabilise** and **Off** only slow healing down at first. To make them a real limit, also lower `m_fMedicalKitMaxHealScaled` in the ACE Medical settings of the server, for example to 0.25.
