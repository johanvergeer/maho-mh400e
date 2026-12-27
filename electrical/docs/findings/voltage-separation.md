# Separation of the voltages

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- `exports.schematic`, sheets 06 to 22, with its wire list, cable list and parts list;
- `manuals.original-schematic`, sheet 19 (PDF page = sheet + 3);
- in `suppliers.documents`:
  - `delta_electronics/Manual_ASDA-B3.pdf`, here "the manual", and
    `delta_electronics/Catalog_ASDA_B3.pdf`, here "the catalog";
  - `siemens/iecstandards-technicalguide-icp-us_2017-10.pdf`, here "the Siemens guide": it quotes
    IEC 60204-1. The standard itself was not read;
  - `beckhoff/el10xx_el11xx_en.pdf`;
  - in `phoenix_contact`: `db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf` and
    `ah_en_fix_block_system_111886_en_00.pdf`.

Answers [#19](https://github.com/johanvergeer/maho-mh400e/issues/19).

**No connection between 400, 230, 110 and 24 V was found on the sheets, nor between N and 0 V, and
the two 24 V supplies are separate. But connector `CN1` of all three servo drives is drawn with the
pins of another model, so 24 V reaches the wrong pins. And 21 wires have a name and color of 0 V while
they can carry 24 V. Changes C15 and C42 to C45 in [`changes.md`](../../changes.md) solve this.**

## The wrong pins on `CN1`

Sheets 13, 15 and 17 use the pins of the `-L` model, with 44 pins (the manual, p. 130). Ours are the
`-E` model, with 26 pins (p. 31 and 112). The catalog agrees: pages 68 to 72 draw the 44 pins, and page
75 the `B3A-E`. The maintainer counted 26 pins on the drive of the X-axis, and its nameplate has the
right type (2026-12-27).

| Wire                                           | Drawn on     | What that pin is on the `-E`                 | Right pin on the `-E` |
|------------------------------------------------|--------------|----------------------------------------------|-----------------------|
| +24 V through the limit switch, `DI2`          | 10           | `GND` of the analog and encoder signals      | 7                     |
| 0 V, `COM+`                                    | 11           | `OB`, an encoder output                      | 5                     |
| Brake relay of the vertical axis, `DO3`        | 3 and 2      | `OZ` and `/OA`, encoder outputs              | No `DO3`: see below   |
| `GND`, not connected                           | 19           | `V_REF`, an analog input                     | 10, not connected     |

Wired as drawn, 24 V stands between the `GND` of the electronics and an encoder output. That probably
destroys the drive, and the limit switch does not work. The manual does not say this; it follows from
the pins.

0 V on `COM+` is right, although its name suggests otherwise: the inputs then react to +24 V (p. 113
and 122).

### The output for the brake

The `-E` has only `DO1` and `DO2` (p. 31). The function is a setting, so what counts is what the output
does after a reset to the factory settings:

| Output | Pins      | Factory setting                                                                 |
|--------|-----------|---------------------------------------------------------------------------------|
| `DO1`  | 15 and 16 | `SRDY`, ready (p. 115, 457): on without an alarm, also without torque (p. 582)  |
| `DO2`  | 17 and 18 | **Sources disagree:** `ALRM`, alarm (p. 115), or no function, `0x0100` (p. 457) |

`DO1` would ask to release the brake while the motor does not hold the table. So the brake goes on
`DO2`. The output of LinuxCNC (C29) also has to agree before the brake releases.

The setting is `P2.019` = `0x0108`: `08` is the brake, and `1` makes the output normally open (p. 457
and 583). With `0x0008` it works the other way around, and asks to release the brake while the motor
is off.

## Wires named as 0 V that carry 24 V

`U0` and `P0` are the names for 0 V, with the color dark blue/white. These wires are something else:

| Sheet | Wires                | What they are                                                           |
|-------|----------------------|-------------------------------------------------------------------------|
| 08    | `U0-003`, `U0-004`   | From a contact to inputs `I1` and `I2`: 24 V when it closes             |
| 10    | `U0-007`             | The same, known since C15                                               |
| 20    | `U0-019` to `U0-033` | From the 15 gearbox switches to the `EL1809`: 24 V when a switch closes |
| 19    | `P0-002` to `P0-004` | Second wire of each gearbox motor: 24 V in one direction                |

Connected to 0 V by name, a closing contact short-circuits the 24 V. For a gearbox motor the module
does the same in one direction. That the `EL7332` reverses the motor by swapping both wires follows
from its task, turning a motor both ways: its manual names them motor windings `A1` and `A2`.

On sheet 07, `N110-001` runs from the brake rectifier to the coil of the spindle brake. It is a DC
wire, and not the return of the 110 V. Connected to that by name, it bypasses part of the rectifier.

## The 0 V of the two 24 V supplies

`=F6+L1-G2` feeds only the brake of the vertical axis. LinuxCNC measures that brake with two inputs
(C29), and an input measures against the 0 V of `=F6+L1-G1`. So both need the same 0 V.

- **One wire** of 1.5 mm² runs from `-` of `-G2` to block `=F6+L1-X3`, which also has the link to earth
  (C34). It normally carries only the few milliamperes of the inputs.
- **The +24 V of both stay separate.** A connection there would let `-G1` feed the brake past its
  protection.
- **When this wire breaks**, both inputs read 0 while the brake is released. LinuxCNC takes that for
  a fault and stops the axis, so it does not stay hidden.
- **A link of its own to earth for `-G2`** was rejected: with two links, current can flow through the
  protective earth, and opening one no longer separates the circuit.
- The data sheet of the safety relay forbids mixing supplies with and without earth (p. 12). With this
  wire both have earth.

When the brake switches off, its coil can push the voltage on these inputs outside their range of -3
to 30 V (`el10xx_el11xx_en.pdf`, p. 19). The suppression has to limit that:
[#27](https://github.com/johanvergeer/maho-mh400e/issues/27).

## Different voltages in one cable or strip

Circuits may share a duct or cable when all wires in it are insulated for the highest voltage, and
otherwise need a barrier (the Siemens guide, p. 187). In our cabinet that is 400 V, also for the thin
24 V wires.

| Where                                     | Voltages                    | Verdict                                                      |
|-------------------------------------------|-----------------------------|--------------------------------------------------------------|
| `W3`, lubrication pump                    | 110 V and 24 V              | Stays, as in the original (sheet 19). Measure its insulation |
| `-X430`, strip of that pump               | 110 V and 24 V              | Split: C14                                                   |
| `W1` and `-X410`, spindle motor and brake | Output of the VFD and 110 V | Cable split: C22                                             |
| `W19`, gearbox                            | 24 V only                   | Right                                                        |

## Blocks that look alike

| Name  | `=F0`, sheet 06 | `=F6`, sheets 10 and 11 | `=F36`, sheet 22    |
|-------|-----------------|-------------------------|---------------------|
| `-X1` | L1, 230 V       | 110 V, return           | STO channel A, 24 V |
| `-X2` | L2, 230 V       | 110 V                   | STO channel B, 24 V |
| `-X3` | L3, 230 V       | 0 V of the 24 V         |                     |

A label with only `-X3` can put 230 V on the 24 V side. `=F0+L1-X4`, the N, is in the parts list as
`PTFIX 12X4 BN`: brown, the same type as L2.

Blue is right for the N, and the standard also recommends it for DC control circuits (the Siemens
guide, p. 191 and 192). The wires differ, light blue against dark blue/white, but the blocks do not.
The series also comes in blue/white (`ah_en_fix_block_system_111886_en_00.pdf`, p. 3), which matches
the 0 V wire.

## What is right

- The STO wires of drive `=F7=F3` go to `CN10` on sheet 17. Only the wire list is wrong: C24.
- The short-circuited winding of the control transformer is known: C36.
- The pump terminals 1-3 and 2-4 are linked, on sheet 09 and on the original sheet 19. The links do
  not connect the two sides of the 110 V.

## Unknown

- The insulation of the original cable `W3`, and its age. T94 measures it.
- Whether 24 V contacts beside 400 V contacts, such as `GVAD0110` and contact 13/14 of the contactors,
  have reinforced insulation between them. No source found in the documents we have: part of
  [#25](https://github.com/johanvergeer/maho-mh400e/issues/25).
- Whether the `PTFIX 18X1,5` is sold in blue/white:
  [#26](https://github.com/johanvergeer/maho-mh400e/issues/26).
