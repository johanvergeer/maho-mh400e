# Hazards and what controls them

Every hazard the electrical design has to control. **This list is never complete**: add to it as soon
as something new comes up. A hazard keeps its number, and a new one gets the next free number.

Electric shock and fire belong here too. Earthing is worked out in H10 and H11, and circuit protection
in H13 and H14, and the separation of the voltages in H15. Residual current protection is still open
([#16](https://github.com/johanvergeer/maho-mh400e/issues/16)). Flying chips and workpieces belong to
the guards ([ADR-0008](docs/adr/0008-guard-switches-later.md)).

## Hazards

Level is the performance level needed: [ADR-0010](docs/adr/0010-safety-functions-at-pl-d.md).
"Protection" means machine protection, without a required level
([ADR-0005](docs/adr/0005-hardwired-personal-safety.md)).

| No. | Hazard                                                                                                                                                                | Controlled by                                                                                                                                                                                                                                                                                                                | Level                       | Tests                                               | Still open                                                                                                                                       |
|-----|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------|-----------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| H1  | Spindle or axis starts unexpectedly, also after a power failure or a reset                                                                                            | STO in two channels, and the [reset rules](#reset-and-start). LinuxCNC refuses when a drive or the VFD reports a stuck channel ([ADR-0015](docs/adr/0015-no-feedback-loop-on-the-safety-relay.md))                                                                                                                           | PL d                        | T25 to T32, T35, T39, T68, T74, T108, T109          | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                                                     |
| H2  | Spindle or axis does not stop, or coasts                                                                                                                              | STO in two channels. The horizontal axes coast a few centimetres ([finding](docs/findings/stopping-the-axes.md)), the motor stops the [vertical axis](#the-vertical-axis), the spindle brake closes at once ([ADR-0013](docs/adr/0013-spindle-brake-closes-at-once.md)). LinuxCNC refuses to start with a welded brake relay | PL d                        | T24, T38, T48, T73, T99, T100, T102, T75, T76, T110 |                                                                                                                                                  |
| H3  | The table sinks or falls                                                                                                                                              | [Brake of the vertical axis](#the-vertical-axis), also applied by the safety relay (C25), and a brake test                                                                                                                                                                                                                   | Brake test, none calculated | T40, T69, T70, T75 to T79, T95, T98                 | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                                                     |
| H4  | The tool comes loose while the spindle turns                                                                                                                          | Interlock in hardware, by time and STO (C18, [ADR-0014](docs/adr/0014-tool-clamp-interlock-by-time-and-sto.md)). One fault, in software or hardware, must not release the tool                                                                                                                                               | PL d                        | T53, T54, T71, T103 to T105                         | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                                                     |
| H5  | Movement is too fast with a guard open (later phase)                                                                                                                  | Enabling switch on STO. LinuxCNC limits the speed: [ADR-0008](docs/adr/0008-guard-switches-later.md)                                                                                                                                                                                                                         | Switch PL d, speed none     | When it is fitted                                   | [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)                                                                                     |
| H6  | The PC or EtherCAT fails during movement                                                                                                                              | [Drives, VFD and outputs switch off by themselves](#when-the-pc-or-ethercat-fails)                                                                                                                                                                                                                                           | Protection                  | T34, T49, T72                                       |                                                                                                                                                  |
| H7  | A bystander is near the machine or operates it                                                                                                                        | The operator: see [Bystanders](#bystanders)                                                                                                                                                                                                                                                                                  | None, it is a rule          |                                                     |                                                                                                                                                  |
| H8  | Someone touches a live part in the cabinet after an emergency stop, which does not isolate                                                                            | Main switch, off and locked before work in the cabinet. Then wait until the drives and VFD are discharged. The switch is on the wall, so the door can be opened while the cabinet is live. The maintainer accepts this risk, with a locked door, a label and covered live parts (C35)                                        | None, it is a rule          | T11, T15, T86                                       |                                                                                                                                                  |
| H9  | The belt of the vertical axis breaks: the brake is before the belt, so nothing holds the table                                                                        | Nobody under the table without a support, and a check of the belt [every 3 months](commissioning.md#every-3-months). LinuxCNC stops when the motor encoder and the linear encoder disagree, but that does not hold the table. The maintainer accepts this risk                                                               | None, it is a rule          | T44                                                 | Belt type and tension                                                                                                                            |
| H10 | Metal parts are live after a fault, or through the leakage of the drives when a PE wire breaks                                                                        | One earth bar, two PE wires per servo drive, and a check of the plug and PE [every 3 months](commissioning.md#every-3-months): [ADR-0012](docs/adr/0012-one-earth-bar-and-earthed-secondary-circuits.md)                                                                                                                     | None, no safety function    | T4, T6, T83 to T85                                  | Residual current protection: [#16](https://github.com/johanvergeer/maho-mh400e/issues/16)                                                        |
| H11 | Earth faults in the 110 V or 24 V circuits release a brake or start something                                                                                         | One side of each circuit is linked to earth, so the first fault switches off: [ADR-0012](docs/adr/0012-one-earth-bar-and-earthed-secondary-circuits.md)                                                                                                                                                                      | None, no safety function    | T6, T82                                             |                                                                                                                                                  |
| H12 | The neutral conductor overheats and causes a fire: the breaker does not protect it, and the drives can load it more than a phase                                      | LinuxCNC limits feed and rapid traverse, which keeps it at about 8 A by estimate: [finding](docs/findings/supply-load.md#the-neutral-conductor)                                                                                                                                                                              | None, no safety function    | T63, T66                                            | Size of the supply cable: [#16](https://github.com/johanvergeer/maho-mh400e/issues/16)                                                           |
| H13 | The brake resistor of the VFD or of the vertical axis overheats and causes a fire, when the transistor in the drive fails                                             | A thermal overload relay switches off the mains of that drive, without LinuxCNC: C40, [finding](docs/findings/circuit-protection.md#the-brake-resistor-of-the-vfd)                                                                                                                                                           | None, no safety function    | T91                                                 | Type and tripping time: [#25](https://github.com/johanvergeer/maho-mh400e/issues/25), [#3](https://github.com/johanvergeer/maho-mh400e/issues/3) |
| H14 | A wire or part overheats after an overload or a short circuit, and causes a fire                                                                                      | Every circuit has protection that fits its wire and load: C36 to C39, [finding](docs/findings/circuit-protection.md)                                                                                                                                                                                                         | None, no safety function    | T10, T17, T89                                       | Wire sizes: [#29](https://github.com/johanvergeer/maho-mh400e/issues/29)                                                                         |
| H15 | Mains or 110 V gets on the 24 V, through a mistaken block, a damaged cable or poor insulation: shock at buttons and switches, and the safety circuit can be destroyed | Full name and voltage on every block (C45), separate strips (C14), measured insulation of `W3`, and 24 V linked to earth (C34): [finding](docs/findings/voltage-separation.md)                                                                                                                                               | None, no safety function    | T5 to T7, T94, T97                                  | Insulation between contacts: [#25](https://github.com/johanvergeer/maho-mh400e/issues/25)                                                        |
| H16 | The spindle motor turns against a closed brake, which overheats and can cause a fire                                                                                  | LinuxCNC gives a speed only when the brake relay is on (C2), and stops the spindle when that relay or the 110 V (C41) drops out. A broken wire to the brake is not seen                                                                                                                                                      | Protection                  | T92, T101                                           | Protection of the motor: [#22](https://github.com/johanvergeer/maho-mh400e/issues/22)                                                            |

## What an emergency stop switches off

This list is never complete either. Sort every new part into it.

| Off                                                                      | Stays on                               |
|--------------------------------------------------------------------------|----------------------------------------|
| Torque of the spindle motor                                              | Mains supply of the drives and the VFD |
| Torque of all axes, the vertical one after a [delay](#the-vertical-axis) | PC, EtherCAT and all inputs            |
| Hydraulic pump                                                           | Linear encoders and motor encoders     |
| Gearbox motors                                                           | Heat exchanger                         |
| Lubrication pump                                                         | Later: machine light                   |
| Supply of the spindle brake, so that it closes                           |                                        |
| Later: coolant pump and mist unit                                        |                                        |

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

- **Emergency stop:** the motor stops the axis, the brake closes, and after a fixed time the safety
  relay removes the torque ([ADR-0011](docs/adr/0011-controlled-stop-for-the-vertical-axis.md)).
- The table does not fall after an emergency stop, a power failure or **one fault in the control of
  the brake**. When the power fails, the brake closes by itself.
- This is enough because nobody can get under the table with the whole body, only briefly with hands,
  arms or feet.
- Support the table mechanically before any work under it, and before the belt or the motor comes
  off.

### The brake test

LinuxCNC closes the brake (C29) and lets the motor push down against it, up to 5 Nm at the motor.
The axis may not move. The German accident insurers ask for 1.3 times the load, about 0.7 Nm, but a
brake that has lost 90% of its 10 Nm still passes that ([finding](docs/findings/stopping-the-axes.md)).

- **When:** at each start, at least every 8 hours, and after the brake has stopped a moving axis. A
  running program may finish, but a new one does not start without a passed test.
- **Start:** the operator starts it with a button of its own, with nobody near the table. A reset
  does not start it.
- **After it:** the brake releases and the axis moves slowly over a short distance. High torque then
  means that the brake still drags.
- **When it fails:** the motor holds the table and lowers it slowly to the lowest position. Nothing
  can be used until a test passes.

### A brake that stays closed

A motor that turns against a closed brake wears it down unnoticed. This is machine protection:
LinuxCNC stops the axis when the inputs on the brake (C29) do not match the command, and when the
torque stays above a limit. That limit lies between the 6.7 Nm that cutting, weight and acceleration
need together (`calculations/servomotorCalculations.ipynb`) and the 10 Nm of the brake: about 8 Nm
until it is measured (T79).

### Releasing the brake by hand

Only when the drive is dead. There is no fixed button, because a mistake or a defect could then drop
the table. The new motors cannot be turned by hand either.

1. Put a jack under the table that carries its whole weight.
2. Switch the main switch off and lock it.
3. Connect a separate 24 V supply to `-X450`, through a push button that has to be held down.
4. Hold the button and move the table slowly with the jack. Letting go closes the brake.

## Reset and start

- Releasing the emergency stop changes nothing.
- One press on the reset button releases STO, and LinuxCNC then switches the drives on. The axes hold
  their position. LinuxCNC first takes over the real position, because a waiting command can make the
  motor move violently (`Manual_ASDA-B3.pdf`, PDF 169).
- LinuxCNC switches the drives on only when all of them and the VFD reported STO on both channels
  ([ADR-0015](docs/adr/0015-no-feedback-loop-on-the-safety-relay.md)).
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
