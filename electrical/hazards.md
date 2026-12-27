# Hazards and what controls them

Every hazard the electrical design has to control. **This list is never complete**: add to it as soon
as something new comes up. A hazard keeps its number, and a new one gets the next free number.

Electric shock and fire belong here too, but are worked out in the tickets on earthing
([#15](https://github.com/johanvergeer/maho-mh400e/issues/15)), residual current protection
([#16](https://github.com/johanvergeer/maho-mh400e/issues/16)) and circuit protection
([#18](https://github.com/johanvergeer/maho-mh400e/issues/18)). Flying chips and workpieces belong to
the guards ([ADR-0008](docs/adr/0008-guard-switches-later.md)).

## Hazards

Level is the performance level needed: [ADR-0010](docs/adr/0010-safety-functions-at-pl-d.md).
"Protection" means machine protection, without a required level
([ADR-0005](docs/adr/0005-hardwired-personal-safety.md)).

| No. | Hazard                                                                                     | Controlled by                                                                                                             | Level                       | Tests                          | Still open                                                                                                               |
|-----|--------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------|-----------------------------|--------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| H1  | Spindle or axis starts unexpectedly, also after a power failure or a reset                 | STO in two channels, and the [reset rules](#reset-and-start)                                                              | PL d                        | T25 to T32, T35, T39, T68, T74 | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                             |
| H2  | Spindle or axis does not stop, or coasts                                                   | STO in two channels. The axes coast a few centimetres ([finding](docs/findings/stopping-the-axes.md)), the spindle brakes | PL d                        | T24, T38, T48, T73             | Spindle brake: [#2](https://github.com/johanvergeer/maho-mh400e/issues/2)                                                |
| H3  | The table sinks or falls                                                                   | [Brake of the vertical axis](#the-vertical-axis), also applied by the safety relay (C25)                                  | Brake test, none calculated | T40, T69, T70                  | [#4](https://github.com/johanvergeer/maho-mh400e/issues/4)                                                               |
| H4  | The tool comes loose while the spindle turns                                               | Interlock in hardware (C18). One fault, in software or hardware, must not release the tool                                | PL d                        | T53, T54, T71                  | [#2](https://github.com/johanvergeer/maho-mh400e/issues/2), [#21](https://github.com/johanvergeer/maho-mh400e/issues/21) |
| H5  | Movement is too fast with a guard open (later phase)                                       | Enabling switch on STO. LinuxCNC limits the speed: [ADR-0008](docs/adr/0008-guard-switches-later.md)                      | Switch PL d, speed none     | When it is fitted              | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                             |
| H6  | The PC or EtherCAT fails during movement                                                   | [Drives, VFD and outputs switch off by themselves](#when-the-pc-or-ethercat-fails)                                        | Protection                  | T34, T49, T72                  |                                                                                                                          |
| H7  | A bystander is near the machine or operates it                                             | The operator: see [Bystanders](#bystanders)                                                                               | None, it is a rule          |                                |                                                                                                                          |
| H8  | Someone touches a live part in the cabinet after an emergency stop, which does not isolate | Main switch, off and locked before work in the cabinet. Then wait until the drives and VFD are discharged                 | None, it is a rule          | T11, T15                       | [#16](https://github.com/johanvergeer/maho-mh400e/issues/16)                                                             |

## What an emergency stop switches off

This list is never complete either. Sort every new part into it.

| Off                                     | Stays on                                                                             |
|-----------------------------------------|--------------------------------------------------------------------------------------|
| Torque of the spindle motor             | Mains supply of the drives and the VFD                                               |
| Torque of all axes                      | PC, EtherCAT and all inputs                                                          |
| Hydraulic pump                          | Linear encoders and motor encoders                                                   |
| Gearbox motors                          | Heat exchanger                                                                       |
| Lubrication pump                        | Later: machine light                                                                 |
| Later: coolant pump and mist unit       |                                                                                      |

- Without the pump, the springs clamp the tool.
- What stays on keeps the position, and shows why the machine stopped.
- The mains stays on so that the drives and the VFD can report the state of STO.
- The order of the Beckhoff modules has to match this list: C27.

## The axes

STO is the safety function: it acts at once. The dynamic brake of the drive is switched on because it
costs nothing, but nothing may depend on it. A controlled stop before STO (SS1) is not used for the
horizontal axes: the motor would keep its torque for at least 0.2 s, also when someone is trapped or
the drive is faulty. When the distance measured in T38 is worse than the estimate, this choice is
looked at again.

## The vertical axis

- The table does not fall after an emergency stop, a power failure or **one fault in the control of
  the brake**. When the brake must engage is open:
  [#4](https://github.com/johanvergeer/maho-mh400e/issues/4), which may still choose SS1 for this axis.
- LinuxCNC tests the brake at each start and at least every 8 hours, at 1.3 times the load.
- This is enough because nobody can get under the table with the whole body, only briefly with hands,
  arms or feet.
- Support the table mechanically before any work under it.

## Reset and start

- Releasing the emergency stop changes nothing.
- One press on the reset button releases STO, and LinuxCNC then switches the drives on. The axes hold
  their position. LinuxCNC first takes over the real position, because a waiting command can make the
  motor move violently (`Manual_ASDA-B3.pdf`, PDF 169).
- A reset never starts a movement. The spindle and a program each have their own start.
- After a power failure nothing starts until the operator resets.
- All moving parts are visible from the reset button.

The law asks for this: a restart only by a deliberate action, never by releasing the emergency stop
(`regulation-2023-1230.pdf` in `legal.documents`, 1.2.3 and 1.2.4.3, PDF 50 and 51).

## When the PC or EtherCAT fails

Each part notices by itself that no data arrives:

| Part              | Reaction                                                 | Source                                                           |
|-------------------|----------------------------------------------------------|------------------------------------------------------------------|
| Servo drives      | Alarm and no torque, by default after 255 ms at the most | [Finding](docs/findings/philips-432-monitoring.md)               |
| VFD               | Switches the motor off (`6007h` = 2, the default)        | [Finding](docs/findings/philips-432-monitoring.md)               |
| Beckhoff outputs  | Switch off, by default after 100 ms                      | `el20xx_el2124_en.pdf` in `suppliers.documents`, PDF 73          |

This is machine protection. The emergency stop works without the PC. An extra relay that watches
the PC was rejected: it adds parts and needless stops, while the operator stands at the machine.

**It does not cover** a LinuxCNC that keeps running but gives wrong commands. For that there is the
emergency stop.

## Bystanders

- One emergency stop, on the control panel. A second one follows with the hand control unit (C20).
- The machine is small enough for the operator to see every adult near it. A bystander stays out of
  reach, operates nothing and knows where the emergency stop is.
- Children are only in the workshop under the supervision of a second adult.

These are rules, not technical measures. The maintainer accepts that for private use.
