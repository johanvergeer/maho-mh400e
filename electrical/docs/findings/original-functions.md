# Which functions of the original schematic the new design keeps

Sources: `manuals.original-schematic`, all sheets 01 to 32 (PDF page = sheet + 3), and sheets 06 to
22 of `exports.schematic`, both in [`data/index.toml`](../../../data/index.toml). Answers
[#11](https://github.com/johanvergeer/maho-mh400e/issues/11).

**Most functions are kept or replaced. Missing in the new design are the interlock between spindle
and tool clamp, braking of the axes in an emergency stop, the main switch, the guard switches, the
"machine on" light, the coolant pump, the machine light and the 24 V supply of the EtherCAT
coupler.**

"Original" gives sheets of E-5295, "New" gives sheets of the export. Axis names are those of this
project: the vertical axis is Z.

## Spindle, tool clamp and gearbox

| Function                                                                 | Original | New                       | Decision                                                                                                 |
|--------------------------------------------------------------------------|----------|---------------------------|----------------------------------------------------------------------------------------------------------|
| Spindle motor, both directions, overload protection `1Q1`                | 01, 08   | 07: VFD and motor starter | Replaced by a VFD: [ADR-0009](../adr/0009-spindle-with-vfd.md)                                           |
| Spindle brake `1Y1`                                                      | 08       | 07, change C2             | [#2](https://github.com/johanvergeer/maho-mh400e/issues/2), see [the finding](original-spindle-brake.md) |
| Signal "spindle stopped", `1K6` and `1K7`                                | 08, 15   | None                      | Needed for C18, source is open: [#2](https://github.com/johanvergeer/maho-mh400e/issues/2)               |
| Interlock between spindle and tool clamp                                 | 09, 10   | None                      | Taken over in hardware: C18                                                                              |
| Hydraulic pump `3M1` with `3Q1`                                          | 02, 07   | 08                        | Kept                                                                                                     |
| Gearbox motors and position switches                                     | 13, 16   | 19, 20                    | Kept. Motor drive: [#1](https://github.com/johanvergeer/maho-mh400e/issues/1)                            |
| No normal spindle run during a gear change, jogging only from standstill | 08       | None                      | Replaced by software                                                                                     |

## Axes

| Function                                                    | Original | New            | Decision                                                                                                                                                 |
|-------------------------------------------------------------|----------|----------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| Drives, tachogenerators, chokes, transformer `7T1`          | 04, 05   | 13, 15, 17     | Replaced by servo drives                                                                                                                                 |
| Axis motors short-circuited over 1 ohm in an emergency stop | 05, 07   | None: STO only | Horizontal axes may coast: [ADR-0006](../adr/0006-emergency-stop-with-sto.md). Vertical axis: [#4](https://github.com/johanvergeer/maho-mh400e/issues/4) |
| Brake of the vertical axis `9Y1`                            | 06       | 15             | [#4](https://github.com/johanvergeer/maho-mh400e/issues/4)                                                                                               |
| Switch `7S1`, releases that brake and enables the drives    | 06, 09   | None           | Dropped. A forgotten switch can let the axis drop                                                                                                        |
| Limit switches                                              | 15, 20   | 13 to 18       | Kept, but they stop only their own axis                                                                                                                  |
| Linear encoders                                             | 24       | 12             | Kept: [#23](https://github.com/johanvergeer/maho-mh400e/issues/23)                                                                                       |

The maintainer adds that `7S1` also served to turn an axis off its limit switch by hand. The
override selectors (C13) replace that, but only while the drive works. Moving the vertical axis
with a dead drive belongs to #4.

## Safety and faults

| Function                                                    | Original                 | New                        | Decision                                                              |
|-------------------------------------------------------------|--------------------------|----------------------------|-----------------------------------------------------------------------|
| Emergency stop `S1`                                         | 07                       | 22                         | Replaced by a safety relay                                            |
| Start button and "machine on" light `3SH1`                  | 07, 21                   | 22: reset button, no light | Light taken over: C19                                                 |
| Guard switch on the spindle cap, added by hand              | 15                       | 22: only a to-do           | Later: [ADR-0008](../adr/0008-guard-switches-later.md)                |
| Faults stop the whole machine in hardware                   | 07, 09, 15               | None                       | Replaced by software                                                  |
| Low lubrication oil stops spindle and feed, through the CNC | 14                       | 09: input                  | Warning in software: [finding](philips-432-monitoring.md#lubrication) |
| Suppression of coils and motors                             | 01, 02, 07 to 11, 15, 16 | 15: only `-V1`             | [#27](https://github.com/johanvergeer/maho-mh400e/issues/27)          |

In the original, these faults dropped the supply of the spindle, axes and pumps: a limit switch,
the thermal contacts of the axis motors and of `7T1`, a drive that was not ready, and a trip of
`1Q1`. In the new design a drive or the VFD stops itself, and LinuxCNC stops the rest. This is
machine protection, which may be software according to
[ADR-0005](../adr/0005-hardwired-personal-safety.md). The cost is that another axis or the spindle
runs on for a moment, which can break a tool or a workpiece.

## Supply and accessories

| Function                                                    | Original            | New                             | Decision                                                                                                      |
|-------------------------------------------------------------|---------------------|---------------------------------|---------------------------------------------------------------------------------------------------------------|
| Main switch `Q1`                                            | 01                  | None                            | [#16](https://github.com/johanvergeer/maho-mh400e/issues/16)                                                  |
| Shared 16 A protection `Q2`                                 | 01                  | None: upstream B16              | [#18](https://github.com/johanvergeer/maho-mh400e/issues/18)                                                  |
| Earth links on the 24 V, 110 V and 220 V secondary circuits | 03                  | None on 10 and 11               | Taken over for 110 V and 24 V: C33, C34, [finding](protective-earthing.md#earth-links). The 220 V is not used |
| Supply of the control                                       | 07                  | None for the PC or the `EK1100` | PC outside the cabinet with its own supply. Coupler: C17                                                      |
| Coolant pump `2M1`, M8                                      | 02, 07, 10          | None                            | Later: C21                                                                                                    |
| Second coolant output, M7                                   | 10, only a terminal | None                            | Reused for the valve of a mist unit: C21                                                                      |
| Machine light `6H1`                                         | 03                  | None                            | Later: C21                                                                                                    |
| Hand control unit, optional                                 | 14, 25              | None                            | Later: C21                                                                                                    |
| Lubrication pump                                            | 08, 12, 14          | 09                              | Kept                                                                                                          |
| Heat exchanger `29M2`                                       | 03                  | 21                              | Kept                                                                                                          |

Dropped, because they belonged to the Philips control or were options: M and T address, BCD digits,
NC start, read enable, program running, memory locks, test mode, B axis and 5th axis (sheets 09 to
14), the sockets for the tape reader and the laser interferometer (sheets 03, 15), the V24
interface and rotary table (sheet 23), transformer `T1` for other mains voltages (sheet 01) and
cooling unit `29M1` (sheet 02).

## What this asks of the software

LinuxCNC now guards the gear change and stops the machine after a fault. The maintainer requires
unit tests that cover this logic completely. Tests cannot show that a switch, wire or terminal
works, so every fault and every gear change is also tested on the machine
([`commissioning.md`](../../commissioning.md), stage 6):

- Change gear only while the spindle is stopped, and release the spindle only when the position
  switches report a valid position.
- Stop the whole machine when a drive, the VFD or a limit switch reports a fault.

## The tool clamp interlock

The spindles hold the tool with springs and release it hydraulically (operator manual, sheet 3.12-1,
read in our translation in `manuals/operator-manual/`, not in the scan). The interlock worked both
ways:

- Relay `5K1`, "release tool clamp", only gets power through a contact of `1K7` that closes when
  the spindle is reported as stopped (sheet 09, path 178). `5K1` starts the pump through `3K1`
  (sheet 07, path 138).
- Another contact of `5K1` cuts the supply of `1K8`, "spindle on" (sheet 10, path 192).

In the new design, output `O1` of the EL2002 switches the pump directly (sheet 08). A program error
or a failed output can then release the tool while the spindle turns.

A running pump releases the tool. The maintainer confirms that the pump only runs while a tool is
being released. This agrees with sheet 07 and with the equipment list, which names no separate valve
(operator manual, sheet 3.18-1). The operator manual seems to say otherwise: `3SH1` starts the pump
(sheet 3.18-3). The relay board also has a position for a jumper across `5K1`, terminals 159 and 160
(sheet 27), which would make the pump run all the time. Sheet 07 draws that jumper open.

"Stopped" was a time, not a measurement, and an emergency stop skipped the delay. See
[the finding on the spindle brake](original-spindle-brake.md).

## Unknown

- Whether the Delta drives brake the motor themselves when STO acts. Their manual does not say
  clearly: [finding](stopping-the-axes.md).
- The order of the Beckhoff modules. It is not on sheets 06 to 22. What it has to
  meet is in C27.
