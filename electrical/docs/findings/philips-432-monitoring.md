# What the Philips 432 monitored, and what monitors it now

Sources, with IDs from [`data/index.toml`](../../../data/index.toml):

- `manuals.scans`:
  - `philips-432-fault-codes/fault_codes.pdf`, revision 30/01/90, here "the list";
  - `operator-manual/chapter 3.pdf`, sheets 3.20-3 and 3.20-4 (PDF 17 and 18);
- `manuals.original-schematic`, sheets 12 to 14 and 24 (PDF page = sheet + 3);
- `exports.schematic`, sheets 09, 12, 13, 15 and 17;
- in `suppliers.documents`: `beckhoff/el5021_en.pdf`, version 4.0.0 (PDF page = printed page),
  `delta_electronics/Manual_ASDA-B3.pdf`, `delta_electronics/Manual_MS300.pdf` and
  `delta_electronics/Instruction_sheet_CMM-EC02_03.pdf` (PDF page = printed page);
- LinuxCNC: [INI Configuration](https://linuxcnc.org/docs/stable/html/config/ini-config.html) and
  [motion](https://linuxcnc.org/docs/stable/html/man/man9/motion.9.html), stable version, read on
  2026-12-26.

Answers [#13](https://github.com/johanvergeer/maho-mh400e/issues/13).

**Two things had no replacement in the design: a cabinet that gets too hot, for which a thermostat is
added (C23), and the signal that the spindle has stopped, which is still open
([#2](https://github.com/johanvergeer/maho-mh400e/issues/2)). The new parts can detect the other
faults, but most checks only work once LinuxCNC uses the signal, so they are requirements for the
software.**

Axis names are those of this project: the vertical axis is Z. The list calls it Y.

## What stays monitored

| Codes                  | Monitored by the Philips                                   | Now                                                                                                |
|------------------------|------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| `*05`, `I01`, `I05`    | Emergency stop, or interface without power                 | Safety relay: [#20](https://github.com/johanvergeer/maho-mh400e/issues/20)                         |
| `*03`                  | Control warmer than 65 °C                                  | Drives and VFD guard themselves, a thermostat guards the cabinet: C23                              |
| Axis `01` to `03`      | Linear encoder: early warning, fault, power supply         | `EL5021` and LinuxCNC, [see below](#linear-encoders)                                               |
| Axis `04`, `07`, `09`  | Axis does not follow, or moves while it should stand still | LinuxCNC, and the drive as a second check, [see below](#axis-does-not-follow)                      |
| Axis `05`              | Software limit                                             | LinuxCNC: `MIN_LIMIT` and `MAX_LIMIT`                                                              |
| Axis `06`, `08`        | Calculated axis speed too high                             | LinuxCNC: `MAX_VELOCITY` limits the speed                                                          |
| `I62`, `I92`           | Gears not in a valid position                              | LinuxCNC, from the position switches: [decided earlier](original-functions.md)                     |
| `I65`, `I68`           | Spindle stops during feed, or does not reach its speed     | VFD and LinuxCNC, [see below](#spindle-stops-during-feed)                                          |
| `I87`                  | No signal that the spindle has stopped                     | Open: [#2](https://github.com/johanvergeer/maho-mh400e/issues/2)                                   |
| `I35`                  | Hold spindle and feed: low lubrication oil                 | LinuxCNC, [see below](#lubrication)                                                                |
| `I100`, `I101`, `I117` | Lubrication pressure does not drop, or does not come up    | LinuxCNC, [see below](#lubrication)                                                                |
| `I160`                 | Door contact                                               | Later: [ADR-0008](../adr/0008-guard-switches-later.md). The original schematic has no input for it |
| `W1` to `W105`         | Electronic handwheel                                       | Later, with the hand control unit: C21                                                             |

In the list, the system, axis and spindle codes are on sheet E4.26778 (PDF 3), `I01` to `I43` on
E4.26785 (PDF 10), `I44` to `I82` on E4.26786 (PDF 11), `I83` to `I127` on E4.26787 (PDF 12) and
`I130` to `I173` on E4.27920 (PDF 13). The other codes were only read in our translation.

The list is for every machine with a CNC 432. It does not say which codes this machine could show.
This follows from its inputs: the schematic has none for "speed reached" (sheets 12 to 14), so `I65`
and `I68` were probably never active here.

## What is dropped

| Codes                                                                    | Reason                                                                                                                    |
|--------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------|
| `P`, `O`, `D`, `G`                                                       | Programming, operation, data transfer and graphics of the Philips software                                                |
| `M`, `*01`, `*02`, `*95` to `*99`                                        | Memory and system faults of the Philips itself                                                                            |
| Axis `10` to `13`, `I120` to `I127`                                      | Settings of its compensation; the temperature sensors have no input here                                                  |
| `S01` to `S07`                                                           | Need an encoder on the spindle. Sheet 24 only has the three axes                                                          |
| `I10` to `I34`, `I36` to `I61`, `I63`, `I64`, `I66`, `I67`               | Tool life, tool changer, pallets, probe and oriented spindle stop: no inputs. `I45`, read enable, belonged to the Philips |
| `I69` to `I86`, `I88` to `I91`, `I93` to `I99`, `I102` to `I116`, `I118` | Pallets, swivel head, tool changer, lubrication of further axes: no inputs                                                |
| `I130` to `I159`, `I166` to `I192`, `I300` to `I357`                     | Magazine, two-stage gearbox, quill, probe, clamps, swivel head: no inputs                                                 |

Two points from the dropped groups stay relevant:

- `I34`, `I59` and `I91` watch the tool clamp. This machine never had a switch that reports it, so
  nothing detects a tool that is badly clamped. The interlock with the spindle is C18.
- `P15` refuses a canned cycle while the spindle is off. The rule for the spindle below replaces it.

## Linear encoders

The linear encoder gives the position of the axis. The encoder in the servo motor is only used to
check it. This is a decision of the maintainer.

- The `EL5021` reports a signal that is too weak or too fast: `TxPDO State`, `Frequency error` and
  `Amplitude error` (PDF 134, 135 and 149). LinuxCNC must stop the machine on these. By themselves
  they do nothing.
- LinuxCNC compares the linear encoder with the motor encoder, and stops the machine when they differ
  too much. This also finds a slipping belt or coupling, which a check of the signal cannot see.
- Backlash always gives a small difference. The limit is set at the machine.

## Axis does not follow

- LinuxCNC stops the axis when command and position differ more than `FERROR`. With `MIN_FERROR` the
  limit is smaller at low speed and at standstill, which covers code `07`.
- The drive has the same check: `AL009`, limit `P2.035` or object `6065h` (PDF 464 and 755). Its
  default is 50,331,648 pulses. At 16,777,216 pulses per turn (PDF 781) the motor may be **three
  turns** off before the drive reacts, so this limit must be set too.
- The drive also guards overload (`AL006`), its power stage (`AL016`) and the motor encoder (`AL011`,
  `AL024` to `AL026`; PDF 882). LinuxCNC must read the fault and stop the other axes.

## When the control itself fails

The Philips stopped on its own faults. Now the PC or the EtherCAT cable can fail:

- The drives give an alarm when no data arrives: `AL180`, by default after 255 ms, and `AL3E3`, by
  default after four cycles (`P3.022`, PDF 497 and 498).
- The VFD switches off by default (object `6007h` = 2). **Never set it to 0: the VFD then ignores the
  lost connection**, and the spindle keeps turning (PDF 57).

## Spindle stops during feed

LinuxCNC waits for the pin `spindle.0.at-speed` before the first feed move after a start or speed
change. It does not watch the pin during a cut. An extra rule is therefore needed: when the spindle
should turn and the VFD reports a fault or too low a speed, all axes stop at once. Otherwise the axis
pushes a stationary cutter into the workpiece.

The VFD knows its output, not the speed of the cutter. It does not see a slipping belt.

## Lubrication

The original stopped the machine when lubrication failed (operator manual, sheet 3.20-4). The
maintainer chooses otherwise: one missed pulse causes wear, not danger, and stopping in a cut can
break the tool. This is machine protection, which may be software according to
[ADR-0005](../adr/0005-hardwired-personal-safety.md).

- LinuxCNC warns when the pressure does not come up, does not drop afterwards, or when the oil is low.
  As in the original, 60 s without pressure counts as a fault, and the pump runs on for 15 s once the
  pressure is there (sheet 3.20-3). LinuxCNC stops the pump on a fault.
- A running program always finishes. After that no new program can start until the fault is gone.
- The operator can override this. An override counts for one program, asks for confirmation, and the
  warning stays visible.
- Z does not move down by itself. That can break a tool when the horizontal spindle, a T-slot cutter
  or a tap is in use.

**The risk:** a long program can run for hours without lubrication, which wears the guideways. The
original gave a pulse after 16 minutes of axis movement (sheet 3.20-4), so a long program misses
several. The maintainer accepts that.

## Tests on the machine

At the first start, cause every fault once, with the spindle empty and the axes away from their
limits:

- unplug a linear encoder at standstill;
- set the limit between linear and motor encoder low, and move the axis;
- disconnect the EtherCAT cable while the spindle turns slowly;
- cause a VFD fault during a feed move in air;
- disconnect the signals of lubrication pressure and oil level;
- warm up the thermostat.

## Unknown

- Whether the drives brake the motor after `AL180` and `AL3E3`, or let it coast. Belongs to
  [#20](https://github.com/johanvergeer/maho-mh400e/issues/20) and
  [#22](https://github.com/johanvergeer/maho-mh400e/issues/22).
- Whether the lubrication signals show a broken wire as a fault. Can be measured on the pump.
- Whether the `EL5021` can read these linear encoders at all:
  [#23](https://github.com/johanvergeer/maho-mh400e/issues/23).
