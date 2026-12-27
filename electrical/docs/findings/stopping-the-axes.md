# How the axes stop when STO removes the torque

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- in `suppliers.documents`: `delta_electronics/Manual_ASDA-B3.pdf`, here "the manual", and
  `delta_electronics/Catalog_ASDA_B3.pdf`, here "the catalog";
- `exports.schematic`, sheets 11 and 15;
- `calculations/servomotorCalculations.ipynb`, here "the calculation". It calls the vertical axis Y;
- `legal.documents`: `dguv-fbhm-005-gravity-loaded-axes-2021-08-17.pdf`, here "the DGUV sheet", from
  the German accident insurers.

Related to [#20](https://github.com/johanvergeer/maho-mh400e/issues/20) and
[#4](https://github.com/johanvergeer/maho-mh400e/issues/4).

**STO removes the torque and nothing else. The horizontal axes then coast for a few centimetres at
most, by estimate. The vertical axis sinks unless its mechanical brake holds it, and as drawn one
stuck contactor is enough to keep that brake released. Whether the drive brakes the motor after STO
is not proven.**

## What the manual says

- STO cuts the current within 10 ms on drives certified by TÜV SÜD (p. 162), and within 20 ms on
  those certified by TÜV Rheinland (p. 182 and 505). Which one we have is not known.
- After STO "the servo drive can no longer stop or decelerate the motor" (p. 160).
- The drive stays connected to the mains, so there is a risk of electric shock (p. 160).
- STO reaches PL d without monitoring of the EDM signals, and PL e only with it (p. 161). It must be
  tested at least every 3 months, each channel on its own (p. 160 and 178).

## The dynamic brake

The dynamic brake short-circuits the motor windings. The turning motor then works as a generator and
brakes itself. It needs no supply, but it has no effect at standstill, so it cannot hold the table.
The original machine did the same with resistors ([finding](original-functions.md)).

Setting `P1.032`, or object `605Bh` over EtherCAT, chooses between the dynamic brake and coasting when
the drive is switched off or gives an alarm (p. 430, 493 and 779). It also works "when power to the
servo drive is lost" (p. 31).

**Whether it works after STO is not stated.** For it: STO gives an alarm and switches the drive to
"Servo Off" (p. 183 and 885), which is when `P1.032` applies. Against it: the sentence on p. 160. The
defaults contradict each other too: `P1.032` = 0 brakes, `605Bh` = 0 coasts. The bench test answers
it: [#28](https://github.com/johanvergeer/maho-mh400e/issues/28).

## How far the horizontal axes coast

An estimate without the dynamic brake, for a 5 mm pitch and a 4:1 belt:

| Speed                                                            | Distance    |
|------------------------------------------------------------------|-------------|
| 1.5 m/min, highest feed (operator manual, our translation)       | 0.4 to 2 cm |
| 2.5 m/min, original rapid traverse (operator manual, same place) | 1 to 5 cm   |

It uses 0.0017 kg·m² for the axis (the calculation) and 0.00078 kg·m² for the 1 kW motor (the catalog,
p. 47). The friction, 0.2 to 1 Nm at the motor, is an assumption. T38 measures the real distance.

## The vertical axis

- **A ball screw is not self-locking.** The calculation uses an efficiency of 90%, so the weight can
  turn the screw. The table, estimated at 300 kg, then puts about 0.5 Nm on the motor.
- Without a brake, and without friction in the guideways, it sinks about 2 cm in the first second, and
  faster after that.
- The brake in the motor holds 10 Nm and needs at most 110 ms to engage (the catalog, p. 47). From
  standstill the table then sinks less than 1 mm.
- That brake is "for holding, not for stopping the motor" (the manual, p. 50). Pressing the emergency
  stop while the motor runs may damage it (p. 71).
- **One fault is enough to drop the table.** Only output `DO3` of the drive controls brake contactor
  `=F7=F2+L1-K1` (sheet 15), and its 24 V does not pass the safety relay (sheets 11 and 15). When the
  output or the contactor sticks, STO removes the torque while the brake stays released.

The DGUV sheet accepts a single motor brake when only the upper limbs can be under the axis for a
short time, with an automatic brake test (p. 6, 7 and 9):

- at 1.3 times the load, at least every 8 hours or every shift, with the axis in a safe position;
- after a failed test the axis goes to a safe position and the control asks for a repair;
- the first time, a failed brake is simulated to check the reaction (p. 10).

For work under the axis, support it (p. 8). The sheet prefers a controlled stop over stopping with the
mechanical brake (p. 9).

## Unknown

- The weight of the table and the friction of the guideways. Both can be measured at the machine.
- Whether a counterweight or spring carries part of the table. Can be checked at the machine.
- When exactly the brake must engage: [#4](https://github.com/johanvergeer/maho-mh400e/issues/4).
- How the drive builds the short circuit. Delta can be asked.
