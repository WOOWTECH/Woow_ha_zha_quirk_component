---
status: accepted
date: 2026-12-30
---

# VRV Indoor Units are built by this integration, not through ZHA entities

A VRV-To-Zigbee-Controller (Maisi ProAir X10, `_TZE208_7aovt83n` / `TS0603`) is one Zigbee device
in front of up to dozens of Indoor Units. They share one endpoint and one `0xEF00` cluster; each
frame carries the Indoor Unit Address. We want each Indoor Unit to be a Home Assistant device of its
own, so it can be put in a room, and we want units to appear as the controller announces them.

ZHA cannot do either. It builds one Home Assistant device per IEEE address, and a quirk declares its
entities in advance and has no way to declare a climate entity.

## Options

- **Wrap ZHA entities, as `climate.py` does for the SM0308C / SM0308F panels.** Every unit would need
  about five helper entities, hidden, declared before anyone knows how many units there are, and all
  on one device.
- **Create the climate entities directly, on the controller's ZHA device.** No helpers, but rooms
  would have to be set entity by entity.
- **Create devices and entities directly.** Chosen.

## Decision

Three layers, each ignorant of the next one's concerns:

| Layer | File | Knows |
|---|---|---|
| Quirk | `quirks/ts0603_vrv_TZE208_7aovt83n.py` | frames: accepts announcements, parses reports, sends control |
| Hub | `vrv.py` | which units exist, their state, what was just requested, reachability |
| Entities | `vrv_entities.py` | Home Assistant's vocabulary |

Behaviour that is a decision, not an accident:

- **A requested value is shown for 5 s after the last command, and then until the controller has been
  quiet for 1.5 s (60 s at most), whatever the device reports.** The controller has one report queue
  for all units, sends one report per 0.5 s and each of them twice. A fixed 5 s was the first design;
  live, switching eight units left it reporting old values for about 20 s and the cards jumped back.
  After the hold the device's word counts, so a command the unit did not follow is undone on the
  card. Only the last setpoint of a burst is sent.
- **Unavailable means the controller is unreachable, or the unit has not reported since Home Assistant
  started.** One unit dropping off the VRV line is not detected: how the controller reports it has
  not been captured, and a guess would mark working units as dead.
- **A faulted unit stays available.** Fault is not loss of communication.
- **The user can delete any unit, also an available one.** A unit that was taken out cannot be told
  from one that is merely quiet, so refusing would leave it there for good. Deleting also clears what
  the quirk's cluster remembers of the unit. One that still exists comes back with its next report,
  and Home Assistant gives it its old name, area and entity IDs.
- **Units are never deleted for being silent**, only by the user, or when the controller is deleted
  from ZHA. The test for that is ZHA's device registry entry, which survives ZHA being unloaded and
  the controller being off.

## Consequences

- There are two climate implementations. The wrapping one is untouched.
- `vrv.py` holds a zigpy cluster object, which ZHA replaces on every reload. It looks again every
  60 s and on device registry changes.
- After a Home Assistant restart units are unavailable until they report. The hub sends `0x03`, and the
  controller answers with every unit's full state, about 2.5 s per unit (verified live). The request
  is due whenever the controller becomes reachable or its cluster object is new, also when a unit's
  report arrives first, and when a unit appears with only part of its state. It is repeated at the
  60 s check until it has been sent. Reconfigure sends it as well.
- ZHA's own availability is not used: it waits two hours. The controller is probed after 5 minutes of
  silence and given up after 10.

## Open until tested on real hardware

- Datapoint 102 is shown as room temperature. On the simulator it never changed from 23.
- Whether the controller goes on reporting a unit that was taken out. If it does, a deleted unit comes
  back.
- Everything here comes from one controller and its simulator. Formal support needs a real Indoor Unit.
