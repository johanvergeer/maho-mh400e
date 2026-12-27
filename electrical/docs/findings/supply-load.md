# What the machine asks of the B16 supply

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- `exports.schematic`, sheets 06 to 21;
- `manuals.original-schematic`, sheets 01, 03 and 04 (PDF page = sheet + 3);
- in `suppliers.documents`:
  - `delta_electronics/Manual_ASDA-B3.pdf` and `delta_electronics/Manual_MS300.pdf`;
  - `phoenix_contact/db_en_trio_ps_2g_1ac_24dc_10_105901_en_00.pdf`;
  - `schneider_electric/tesys_catalog_2025.pdf`;
  - `schneider_electric/Laagspanningssystemen en -componenten 2013.pdf`, here "the Schneider
    catalog";
  - `abb/DS203NC_B16_A30_2CSR256140R1165.pdf`, the breaker in the distribution board;
- `calculations/servomotorCalculations.ipynb` and `calculations/powerCalculations.ipynb`;
- `photos.machine`: `heat_exchanger/20261223_164717.jpg`.

Answers [#17](https://github.com/johanvergeer/maho-mh400e/issues/17).

**The B16 can carry the machine with the phases as drawn: about 11 A per phase in the heaviest cut,
by estimate. Only the original control transformer may trip the breaker, at the moment it is
switched on. It stays unless a test shows that it does.**

## Load per phase

| Load                                       | L1         | L2         | L3         | Source                                        |
|--------------------------------------------|------------|------------|------------|-----------------------------------------------|
| Servo drive at full load, with its control | 10.55 A    | 11.85 A    | 10.55 A    | `Manual_ASDA-B3.pdf`, p. 942                  |
| Same, in the heaviest cut                  | 3.8 A      | 3.5 A      | 3.8 A      | Estimate, see below                           |
| VFD, spindle motor at full load            | 5.0 A      | 5.0 A      | 5.0 A      | Nameplate, and `Manual_MS300.pdf`, p. 203     |
| 24 V supply at full load                   | 1.4 A      | 1.4 A      |            | Phoenix Contact, p. 3, at 240 V               |
| Heat exchanger                             |            |            | 0.7 A      | Nameplate                                     |
| Control transformer                        | 1 A        | 1 A        | 1 A        | Assumption: 120 W of load and its own losses  |
| **Everything at full load**                | **18.0 A** | **19.3 A** | **17.3 A** |                                               |
| **Heaviest cut**                           | **11.2 A** | **10.9 A** | **10.5 A** |                                               |

- **VFD:** it draws 9.9 A for 9 A of output, so 4.55 A for the motor
  ([finding](spindle-motor.md)) takes about 5.0 A.
- **Heaviest cut:** 8 kN on all three axes at once, 1 Nm of friction per motor and the weight of the
  table, at 1.5 m/min. That is a motor speed of 1200 rpm and at most 430 W per motor. The input
  current is taken as proportional to the power. At part load it can be somewhat higher.
- **Full load does not occur in normal use.** The servo motors would need their rated torque at 2000
  rpm, all three at once. That is the speed at rapid traverse, 2.5 m/min, when nothing is cut.
- **The hydraulic pump** (1.2 A) does not count: it only runs while the spindle is stopped (C18).
- The sums add the currents as if their peaks coincide, so the real values are lower.

These speeds are the limits in LinuxCNC, as on the original machine: 1.5 m/min for feed and 2.5 m/min
for rapid traverse. The estimate does not hold above them.

## The limit

The machine may draw 12.8 A per phase for long periods, 80% of 16 A. Breakers side by side in a small
box heat each other, and the Schneider catalog then uses a factor of 0.8 (p. 735). The breaker is from
ABB, so this is a guide value.

That leaves about 1.6 A per phase. The coolant pump of C21 fits: its original protection was set
between 0.25 and 0.4 A. A fourth axis needs a new calculation.

## The phases stay as drawn

Each servo drive has a phase of its own, and the three differ by 0.7 A in the heaviest cut. Moving
the 24 V supply on L1 to L3 would raise the highest phase from 11.2 to 11.9 A.

## The neutral conductor

The breaker protects three of its four poles (data sheet, p. 1), so nothing guards the neutral
conductor. The servo drives and 24 V supplies draw their current in short peaks. In the neutral
these need not cancel out, as in a normal three-phase load, and the current can exceed that of a
phase (Schneider catalog, p. 47).

When the peaks do not overlap, the neutral carries the root of the sum of the squares: about 8 A in
the heaviest cut, and 21 A with everything at full load. T63 measures it. See
[H12](../../hazards.md#hazards).

## Switching on

A B breaker trips at once somewhere between 3 and 5 times its rating (Schneider catalog, p. 46):
48 to 80 A.

| Load                      | Peak                                        | Source                                              |
|---------------------------|---------------------------------------------|-----------------------------------------------------|
| Control transformer       | 88 to 176 A: 20 to 40 times its rated 4.4 A | `tesys_catalog_2025.pdf`, p. 310; original sheet 03 |
| Each servo drive, control | 24.9 A, as soon as the main switch closes   | `Manual_ASDA-B3.pdf`, p. 942                        |
| Each servo drive, main    | 12.5 A                                      | `Manual_ASDA-B3.pdf`, p. 942                        |
| Each 24 V supply          | 25 A, very short                            | Phoenix Contact, p. 3                               |
| VFD                       | Not given, "may be large" (p. 38)           | `Manual_MS300.pdf`                                  |

The peak of the transformer does not depend on its load, and differs each time: it depends on the
moment of switching on. A trip is a nuisance and not a hazard.

**The original machine sometimes tripped this breaker.** The cause is not known. Transformer `7T1` of
the old servo drives, 5 kVA, is a likely one: it was switched on directly by the main switch (sheet
04), and it disappears. The control transformer was switched on at the same moment (sheets 01 and
03), so the past does not clear it.

LinuxCNC therefore switches on one part at a time, 1 second apart: the control transformer, the VFD,
and then each servo drive. Each has its own output, so the schematic does not change. After a power
failure nothing switches on by itself. Before switching a drive on again it waits one minute, as Delta
asks for repeated switching (`Manual_ASDA-B3.pdf`, p. 5).

## When the control transformer has to go

Only its 110 V is still used, for the spindle brake and the lubrication pump (sheet 10). It is replaced
when one of these happens:

- the breaker trips when it is switched on ten times (T87);
- the spindle brake gets less than 108 V (T47).

A transformer of about 250 VA with 115 V then takes its place, and
[ADR-0001](../adr/0001-keep-original-transformer-for-110-v.md) is replaced. Its rated current on 400
V is about 0.6 A, so its peak is far below the 48 A. It must be a type to bolt down: the original
stands on a plate in the transformer compartment.

## Unknown

- The real currents, also in the neutral conductor. T63 and T66 measure them.
- The size of the supply cable up to the cabinet, and so what its neutral conductor can carry. Part
  of [#16](https://github.com/johanvergeer/maho-mh400e/issues/16).
- The inrush current of the VFD. T88 shows whether the breaker holds.
