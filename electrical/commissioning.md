# Tests when connecting and starting the machine

Every test that has to be done on the machine is here, in the order of connecting. Other files link
to it and do not repeat a test. The software itself is covered by unit tests, which are with the code.

**This list is not complete.** It grows with the review of the design
([#9](https://github.com/johanvergeer/maho-mh400e/issues/9)), and tests that link to an open issue may
still change.

The cabinet is built in phases, not all at once. The stages below still assume a complete cabinet: they
are split into a test plan per build phase once those phases are chosen.

## Rules

- Finish a stage before you start the next one. A failed test stops the stage.
- After a change to the wiring, repeat the tests it touches. After a change to the safety circuit,
  repeat all of stage 4.
- Change wiring only with the supply off and locked, and after measuring that there is no voltage. The
  drives and the VFD stay charged for a while.
- Remove every simulated fault, and then test the normal function again.
- Nobody stands within reach of a part that can move, and somebody else is nearby.
- Tests keep their number, and a new test gets the next free one. The order in the tables counts.
- **By**: `E` is for a qualified electrician, `M` for the maintainer.
- **Result**: pass or fail, the measured value and the date.

Delta writes that only qualified electricians may install and wire its drives (`Manual_ASDA-B3.pdf`,
PDF 4). Which work the maintainer may do is part of
[#14](https://github.com/johanvergeer/maho-mh400e/issues/14).

Sources in `suppliers.documents` ([`data/index.toml`](../data/index.toml)): `Manual_ASDA-B3.pdf` and
`Manual_MS300.pdf` in `delta_electronics`, and the data sheet of the safety relay,
`db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf` in `phoenix_contact`, here `db_en_psr`. A test
without a manual as its source is our own proposal.

## 1. Wired, main switch off

Nothing has voltage. Unplug the supply cable, not only the main switch.

| No. | Test                                                                                                           | Expected                                                                                    | Source                                                            | By  | Result |
|-----|----------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|-------------------------------------------------------------------|-----|--------|
| T1  | Compare every wire with the drawing and `changes.md`, not only with the wire list: number, color, both ends    | Everything agrees, and every terminal is tight                                              | C1, C15, C24                                                      | M   |        |
| T2  | Look for the factory jumper +24V-S1-S2 on the VFD, and for the STO short-circuit connector on each drive       | All removed. With one in place STO does not work                                            | `Manual_MS300.pdf`, PDF 785; `Manual_ASDA-B3.pdf`, PDF 175        | M   |        |
| T3  | Check that the four STO wires of drive `=F7=F3` are on `CN10`                                                  | They are on `CN10`, not on `CN2`                                                            | C24                                                               | M   |        |
| T4  | Measure the protective earth from the supply to every metal part, motor and door, including the heat exchanger | Low resistance everywhere. The limit is open                                                | C11, [#15](https://github.com/johanvergeer/maho-mh400e/issues/15) | E   |        |
| T5  | Measure between 24 V and 0 V, and between each phase, N and PE                                                 | No short circuit. The VFD manual asks this for its inputs to earth                          | C15; `Manual_MS300.pdf`, PDF 3                                    | M   |        |
| T6  | Measure the insulation of the power circuits, with VFD, drives, power supplies and modules disconnected        | Above the limit, which is open. The test voltage can damage electronics that stay connected | [#15](https://github.com/johanvergeer/maho-mh400e/issues/15)      | E   |        |
| T7  | Check that 24 V and 110 V or 230 V wires are separated                                                         | They share no strip, and no cable unless its insulation allows it                           | C14, [#19](https://github.com/johanvergeer/maho-mh400e/issues/19) | M   |        |
| T8  | Check which drive, motor, cable and limit switch belongs to which axis                                         | Every name belongs to the right axis. Z is vertical                                         | C4, C5, C16                                                       | M   |        |
| T9  | Check that no mains wire is on U, V or W of the VFD or a drive                                                 | None                                                                                        | `Manual_MS300.pdf`, PDF 3; `Manual_ASDA-B3.pdf`, PDF 3            | M   |        |
| T10 | Check that all protection has the chosen type and setting                                                      | As designed                                                                                 | [#18](https://github.com/johanvergeer/maho-mh400e/issues/18)      | M   |        |

## 2. Mains, everything behind it switched off

All circuit breakers are off, and the motors are disconnected. Switch on one group at a time.

| No. | Test                                                         | Expected                                                                                  | Source                                                       | By  | Result |
|-----|--------------------------------------------------------------|-------------------------------------------------------------------------------------------|--------------------------------------------------------------|-----|--------|
| T11 | Test the main switch                                         | Everything behind it has no voltage, and it can be locked                                 | [#16](https://github.com/johanvergeer/maho-mh400e/issues/16) | E   |        |
| T12 | Test the residual current protection with a tester           | It trips within its limits                                                                | [#16](https://github.com/johanvergeer/maho-mh400e/issues/16) | E   |        |
| T13 | Measure the supply: each phase to N, and phase to phase      | Within the range of the drives and the VFD                                                | `Manual_MS300.pdf`, PDF 3                                    | E   |        |
| T14 | Measure the output of the control transformer without load   | 110 V AC, and it is reported on `DI_TRF_CTRL`                                             | C6                                                           | M   |        |
| T15 | Switch off, and wait until the drives and VFD are discharged | `CHARGE` light off; below 25 V DC on DC+ and DC- of the VFD. Write down how long it takes | `Manual_ASDA-B3.pdf`, PDF 4; `Manual_MS300.pdf`, PDF 3       | M   |        |

## 3. 24 V and EtherCAT

Motors stay disconnected, and the drives stay without mains.

| No. | Test                                                                                     | Expected                                                      | Source                                                       | By  | Result |
|-----|------------------------------------------------------------------------------------------|---------------------------------------------------------------|--------------------------------------------------------------|-----|--------|
| T16 | Measure 24 V on every group                                                              | 24 V, right polarity                                          |                                                              | M   |        |
| T17 | Overload or short-circuit one output of each electronic protection, as its manual allows | Only that output switches off                                 | [#26](https://github.com/johanvergeer/maho-mh400e/issues/26) | M   |        |
| T18 | Start EtherCAT                                                                           | The coupler and all modules are found, in the designed order  | C17                                                          | M   |        |
| T19 | Operate every input by hand, one at a time                                               | Only the right signal changes                                 | C6, C16                                                      | M   |        |
| T20 | Switch every output, one at a time                                                       | Only the right part switches                                  | C6                                                           | M   |        |
| T21 | Disconnect each input that has to warn of a broken wire                                  | It reports the fault: limit switches, lubrication, thermostat | C23, [monitoring](docs/findings/philips-432-monitoring.md)   | M   |        |
| T22 | Move each axis by hand along its linear encoder, the vertical axis with a jack under it  | Right direction and distance, and no error on the `EL5021`    | [#23](https://github.com/johanvergeer/maho-mh400e/issues/23) | M   |        |
| T23 | Unplug a linear encoder with the supply off, then switch on                              | The `EL5021` reports an error, and LinuxCNC stops the machine | [monitoring](docs/findings/philips-432-monitoring.md)        | M   |        |
| T80 | Measure the current through the coil of brake relay `=F7=F2+L1-K1`                       | About 19 mA, and below 40 mA                                  | C28; `Manual_ASDA-B3.pdf`, PDF 121                           | M   |        |

## 4. Safety circuit

Before any motor can turn. First without motors, and again with them in stages 5 and 6.

| No. | Test                                                                                            | Expected                                                                                             | Source                                                                              | By  | Result |
|-----|-------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------|-----|--------|
| T24 | Press the emergency stop                                                                        | All drives and the VFD report STO, and the enabling contacts of the relay open                       | `db_en_psr`, PDF 11                                                                 | M   |        |
| T25 | Release the emergency stop without a reset                                                      | Nothing is released                                                                                  | `db_en_psr`, PDF 11                                                                 | M   |        |
| T26 | Press reset                                                                                     | The relay switches on again. If it does not, replace it. The light in the button comes on            | C19; `db_en_psr`, PDF 17 and 19                                                     | M   |        |
| T27 | Hold the reset button down, then press and release the emergency stop                           | Nothing is released: the relay monitors the button                                                   | `db_en_psr`, PDF 11                                                                 | M   |        |
| T28 | Disconnect channel 1 of the emergency stop, then channel 2                                      | The relay does not switch on                                                                         | `db_en_psr`, PDF 11; [#21](https://github.com/johanvergeer/maho-mh400e/issues/21)   | M   |        |
| T29 | Interrupt one channel while the machine is released, with a switch that was wired in beforehand | It stops, and stays off until both channels have been opened                                         | [hazards](hazards.md), [#21](https://github.com/johanvergeer/maho-mh400e/issues/21) | M   |        |
| T30 | Connect channel 1 to channel 2, as its manual allows                                            | The relay switches off, if it is wired with cross-circuit detection                                  | `db_en_psr`, PDF 11 and 16                                                          | M   |        |
| T31 | Disconnect one STO signal, then the other, for each drive                                       | `AL502` or `AL501`, and no torque                                                                    | `Manual_ASDA-B3.pdf`, PDF 162                                                       | M   |        |
| T32 | Disconnect `S1`, then `S2` of the VFD                                                           | `STL1` or `STL2`, and no output. It needs a power cycle                                              | `Manual_MS300.pdf`, PDF 613, 615 and 784                                            | M   |        |
| T33 | Open the feedback loop `Y1`/`Y2`, if it is used                                                 | The relay does not switch on                                                                         | [#6](https://github.com/johanvergeer/maho-mh400e/issues/6)                          | M   |        |
| T34 | Stop LinuxCNC, then unplug EtherCAT, and press the emergency stop each time                     | It works the same                                                                                    | [ADR-0005](docs/adr/0005-hardwired-personal-safety.md)                              | M   |        |
| T35 | Switch the mains off and on                                                                     | Nothing starts until the operator resets                                                             | [hazards](hazards.md#reset-and-start)                                               | M   |        |
| T36 | Remove each jumper for the guard switches, setting mode and second emergency stop               | The relay does not switch on. Put the labelled jumpers back                                          | C20                                                                                 | M   |        |
| T68 | Hold test button A for more than 1 second, and after a power cycle test button B                | All drives report `AL501`, then `AL502`, and the VFD `STL1`, then `STL2`. Nothing can be switched on | C26; `Manual_ASDA-B3.pdf`, PDF 162 to 164 and 178                                   | M   |        |
| T73 | Press the emergency stop, and check every part in the list of what it switches off              | Each part is off or on, as the list says                                                             | C27, [hazards](hazards.md#what-an-emergency-stop-switches-off)                      | M   |        |

## 5. Motors, one at a time

No tool. Servo motors run first without their belt or coupling, as Delta asks
(`Manual_ASDA-B3.pdf`, PDF 216). Support the vertical axis.

| No. | Test                                                                                                                                                                                                     | Expected                                                                                                                                                                       | Source                                                                                                            | By  | Result |
|-----|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|-----|--------|
| T37 | Jog each servo motor without load                                                                                                                                                                        | Right direction, no noise, no alarm                                                                                                                                            | `Manual_ASDA-B3.pdf`, PDF 216 and 221                                                                             | M   |        |
| T38 | Press the emergency stop at low speed, for each axis, and then at rapid speed. Wait 5 minutes between two stops                                                                                          | It stops. Write down the distance: about 5 cm at most at 2.5 m/min. The horizontal axes may coast                                                                              | `Manual_ASDA-B3.pdf`, PDF 4; [stopping the axes](docs/findings/stopping-the-axes.md)                              | M   |        |
| T39 | Reset after that stop                                                                                                                                                                                    | The motor does not jump: no command is waiting                                                                                                                                 | `Manual_ASDA-B3.pdf`, PDF 169                                                                                     | M   |        |
| T74 | Reset with LinuxCNC running, and with a program loaded                                                                                                                                                   | The drives switch on and nothing moves. The spindle and the program need their own start                                                                                       | [hazards](hazards.md#reset-and-start)                                                                             | M   |        |
| T40 | With the vertical axis up and a support just below it: press the emergency stop, switch the drive off in LinuxCNC, and switch off the mains. Then switch off the mains during slow movement              | It does not drop. Write down how far it sinks: less than 1 mm from standstill                                                                                                  | [stopping the axes](docs/findings/stopping-the-axes.md)                                                           | M   |        |
| T69 | Bridge the contact of brake relay `=F7=F2+L1-K1` on purpose, and press the emergency stop with the axis at rest and a support just below it. Then do the same with the brake contact of the safety relay | The table does not drop: each contact applies the brake alone. The inputs on the brake report the fault                                                                        | C25, C28, C29                                                                                                     | M   |        |
| T70 | Run the automatic brake test, also with a brake that fails on purpose, and after a reset without starting the test                                                                                       | It passes at 5 Nm. After a failure the table goes to its lowest position and nothing can be used. Without a passed test no program starts, and a reset does not start the test | [hazards](hazards.md#the-vertical-axis), [stopping the axes](docs/findings/stopping-the-axes.md)                  | M   |        |
| T75 | Press the emergency stop while the vertical axis moves up, and then down: first slowly, then at rapid speed                                                                                              | The motor stops the axis, the brake closes, and then the drive reports STO. Write down distance and times, and shorten the delay as far as they allow                          | [ADR-0011](docs/adr/0011-controlled-stop-for-the-vertical-axis.md); `Manual_ASDA-B3.pdf`, PDF 777                 | M   |        |
| T76 | Let LinuxCNC ignore the emergency stop, and press it while the vertical axis moves slowly                                                                                                                | The torque is gone and the brake closes when the delay is over: at most 0.48 s with a setting of 0.4 s                                                                         | [ADR-0011](docs/adr/0011-controlled-stop-for-the-vertical-axis.md); `db_en_psr`, PDF 5                            | M   |        |
| T77 | Switch off only the output of LinuxCNC for the brake, with the axis at rest and the drive on                                                                                                             | The brake closes, and LinuxCNC cannot release it while the drive is off                                                                                                        | C29                                                                                                               | M   |        |
| T78 | With the brake released and the axis at rest, disconnect the +24 V and then the 0 V wire of the brake at `-X450`. Make each change with the supply off                                                   | LinuxCNC reports the fault and does not move the axis                                                                                                                          | C29                                                                                                               | M   |        |
| T79 | Move the vertical axis slowly without cutting, and read the torque. Then set the torque limit low                                                                                                        | Torque far below 10 Nm. LinuxCNC stops at the limit. Then set the final limit, about 8 Nm                                                                                      | [hazards](hazards.md#the-vertical-axis)                                                                           | M   |        |
| T81 | Release the brake by hand, with the jack                                                                                                                                                                 | The table follows the jack, and stays put when the button is let go                                                                                                            | [hazards](hazards.md#the-vertical-axis)                                                                           | M   |        |
| T41 | Brake the vertical axis hard, going down                                                                                                                                                                 | The brake resistor stays below its limit, and no overvoltage alarm                                                                                                             | C3, [#3](https://github.com/johanvergeer/maho-mh400e/issues/3)                                                    | M   |        |
| T42 | Reach each limit switch at low speed                                                                                                                                                                     | The axis stops, and can only move away from the switch                                                                                                                         | [ADR-0007](docs/adr/0007-axis-limits-and-override.md), [#8](https://github.com/johanvergeer/maho-mh400e/issues/8) | M   |        |
| T43 | Turn on each override on the door                                                                                                                                                                        | The screen shows it, and only the allowed movement works                                                                                                                       | C13, [#8](https://github.com/johanvergeer/maho-mh400e/issues/8)                                                   | M   |        |
| T44 | Set the limit between linear encoder and motor encoder low, and move the axis                                                                                                                            | LinuxCNC stops. Then set the final limit                                                                                                                                       | [monitoring](docs/findings/philips-432-monitoring.md)                                                             | M   |        |
| T45 | Set the position limit of the drive low, and move the axis                                                                                                                                               | `AL009`. Then set the final limit. The default allows three motor turns                                                                                                        | [monitoring](docs/findings/philips-432-monitoring.md)                                                             | M   |        |
| T46 | Run the spindle motor at low speed, both ways                                                                                                                                                            | Right direction, no fault, no trip of the residual current protection                                                                                                          | [ADR-0009](docs/adr/0009-spindle-with-vfd.md)                                                                     | M   |        |
| T47 | Measure the voltage at the spindle brake under load                                                                                                                                                      | At least 108 V AC                                                                                                                                                              | [spindle motor](docs/findings/spindle-motor.md), [#2](https://github.com/johanvergeer/maho-mh400e/issues/2)       | M   |        |
| T48 | Stop the spindle normally, by emergency stop and by a power failure                                                                                                                                      | The brake engages as designed. Write down the time each takes                                                                                                                  | C1, C2, [#2](https://github.com/johanvergeer/maho-mh400e/issues/2)                                                | M   |        |
| T49 | Disconnect EtherCAT while the spindle turns slowly                                                                                                                                                       | The VFD switches off with `ECto`                                                                                                                                               | [monitoring](docs/findings/philips-432-monitoring.md)                                                             | M   |        |
| T72 | Stop LinuxCNC, and then unplug EtherCAT, while each axis moves slowly                                                                                                                                    | The drives give an alarm and the axis stops, and all outputs switch off. The table does not drop                                                                               | [hazards](hazards.md#when-the-pc-or-ethercat-fails)                                                               | M   |        |
| T50 | Measure the current of the gearbox motors                                                                                                                                                                | Within the limit of the `EL7332`                                                                                                                                               | [#1](https://github.com/johanvergeer/maho-mh400e/issues/1)                                                        | M   |        |

## 6. The whole machine, without cutting

No tool, unless the test needs one. The guards are closed.

| No. | Test                                                                                                      | Expected                                                                               | Source                                                          | By  | Result |
|-----|-----------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|-----------------------------------------------------------------|-----|--------|
| T51 | Make every gear change                                                                                    | The spindle only starts with the gears in a valid position                             | [original functions](docs/findings/original-functions.md)       | M   |        |
| T52 | Ask for a gear change while the spindle turns                                                             | It is refused                                                                          | [original functions](docs/findings/original-functions.md)       | M   |        |
| T53 | Release the tool clamp while the spindle turns, also by forcing output `O1`                               | The hydraulic pump does not start. Use no tool                                         | C18, [#2](https://github.com/johanvergeer/maho-mh400e/issues/2) | M   |        |
| T54 | Start the spindle while the hydraulic pump runs                                                           | The spindle does not start                                                             | C18                                                             | M   |        |
| T71 | Cause each single fault in the interlock of the tool clamp, one at a time, while the spindle turns slowly | The hydraulic pump does not start. Use no tool                                         | [ADR-0010](docs/adr/0010-safety-functions-at-pl-d.md), C18      | M   |        |
| T55 | Cause a fault of a drive, the VFD and a limit switch                                                      | Every axis and the spindle stop                                                        | [original functions](docs/findings/original-functions.md)       | M   |        |
| T56 | Cause a VFD fault during a feed move in air                                                               | All axes stop at once                                                                  | [monitoring](docs/findings/philips-432-monitoring.md)           | M   |        |
| T57 | Disconnect the lubrication pressure signal                                                                | Fault after 60 s, the pump stops. A running program finishes, a new one does not start | [monitoring](docs/findings/philips-432-monitoring.md)           | M   |        |
| T58 | Simulate a low oil level                                                                                  | A warning, and the same rule for programs                                              | [monitoring](docs/findings/philips-432-monitoring.md)           | M   |        |
| T59 | Use the lubrication override                                                                              | It asks for confirmation, counts for one program, and the warning stays                | [monitoring](docs/findings/philips-432-monitoring.md)           | M   |        |
| T60 | Warm up each thermostat                                                                                   | The first switches the heat exchanger, also without the PC. The second warns           | C23                                                             | M   |        |
| T61 | Move all axes while the spindle runs                                                                      | No encoder or EtherCAT errors                                                          | C22                                                             | M   |        |
| T62 | Let everything run for an hour, and measure the temperature beside the drives                             | Below 45 °C                                                                            | C23; `Manual_ASDA-B3.pdf`, PDF 46                               | M   |        |
| T63 | Measure the current of each phase while everything runs                                                   | Within the B16                                                                         | [#17](https://github.com/johanvergeer/maho-mh400e/issues/17)    | E   |        |

## 7. First cutting

Only when every test above has passed, and a person who is not at the machine is told.

| No. | Test                                                          | Expected                                                                                  | Source                                        | By  | Result |
|-----|---------------------------------------------------------------|-------------------------------------------------------------------------------------------|-----------------------------------------------|-----|--------|
| T64 | Take a light cut in soft material                             | No alarms, normal sound                                                                   |                                               | M   |        |
| T65 | Press the emergency stop during a light cut                   | It stops. Expect a broken tool or a damaged workpiece                                     |                                               | M   |        |
| T66 | Take the heaviest cut you plan, for the time the motor allows | Motor, cabinet and protection stay within their limits. LinuxCNC warns about the 30% duty | [ADR-0009](docs/adr/0009-spindle-with-vfd.md) | M   |        |
| T67 | Repeat the emergency stop tests of stage 4                    | The same result as before                                                                 |                                               | M   |        |

## Every 3 months

Delta asks for a test of STO at least every 3 months, each channel on its own
(`Manual_ASDA-B3.pdf`, PDF 160 and 178). When the last test is older, do it before the first use.
LinuxCNC leads through the steps, reads the reports, and keeps the date and the result.

Before: no tool, the spindle stopped, the table low, and nobody else at the machine.

| Step | Do                                                                                                        | Expected                                                                                                                                     |
|------|-----------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| 1    | Press the emergency stop                                                                                  | All drives report `AL500`, the VFD reports `STO`                                                                                             |
| 2    | Release the emergency stop                                                                                | Nothing happens                                                                                                                              |
| 3    | Press reset                                                                                               | The drives switch on, nothing moves                                                                                                          |
| 4    | Hold test button A for more than 1 second (C26)                                                           | The drives report `AL501`, the VFD `STL1`. Nothing can be switched on                                                                        |
| 5    | Switch the main switch off and on. The VFD needs this to clear `STL1`                                     | Nothing starts                                                                                                                               |
| 6    | Hold test button B for more than 1 second                                                                 | The drives report `AL502`, the VFD `STL2`. Nothing can be switched on                                                                        |
| 7    | Switch the main switch off and on                                                                         | Nothing starts                                                                                                                               |
| 8    | Press the emergency stop during slow movement of each axis and the spindle                                | Everything stops                                                                                                                             |
| 9    | Support the table, switch the main switch off and lock it, and look at the belt of the vertical axis (H9) | No cracks, frayed edges, worn or missing teeth, or oil. Not slack, running straight, pulleys tight on their shafts. Belt dust points to wear |

When a step fails, do not use the machine. Step 9 is our own proposal: replace it with the instructions
of the belt manufacturer once the type is known. The brake test of the vertical axis is separate
([hazards](hazards.md#the-brake-test)).

## Changes without a test of their own

Every change in [`changes.md`](changes.md) has a test above, or a reason here.

| Change      | Reason                                                   |
|-------------|----------------------------------------------------------|
| C7, C9, C10 | Only a name, a part number or a drawing that is not used |
| C8, C12     | Covered by T1: every cable and wire is compared          |
| C21         | Later phase. Each part gets its tests when it is fitted  |
