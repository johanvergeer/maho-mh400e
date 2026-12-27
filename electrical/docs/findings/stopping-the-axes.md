# How the axes stop when STO removes the torque

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- in `suppliers.documents`: `delta_electronics/Manual_ASDA-B3.pdf`, here "the manual", and
  `delta_electronics/Catalog_ASDA_B3.pdf`, here "the catalog";
- `exports.schematic`, sheets 11 and 15;
- `calculations/servomotorCalculations.ipynb`, here "the calculation". It calls the vertical axis Y;
- `legal.documents`: `dguv-fbhm-005-gravity-loaded-axes-2021-08-17.pdf`, here "the DGUV sheet", from
  the German accident insurers;
- in `suppliers.documents`: `phoenix_contact/db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf`, here
  "the relay data sheet", and the data sheets of `LP1K0910BD` and `RSB1A120BDPV` in
  `schneider_electric`.

Related to [#20](https://github.com/johanvergeer/maho-mh400e/issues/20) and
[#4](https://github.com/johanvergeer/maho-mh400e/issues/4).

**STO removes the torque and nothing else. The horizontal axes then coast for a few centimetres at
most, by estimate. The vertical axis sinks unless its mechanical brake holds it. That brake may
hold, but not stop, a moving axis, so the motor has to stop it before STO. As drawn, the drive
cannot switch the contactor of the brake, and one stuck contact keeps the brake released. Whether
the drive brakes the motor after STO is not proven.**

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
- The motor has "no user-replaceable parts", and opening it voids the warranty (p. 50). The manual
  and the catalog name no spare brake, so a worn brake means a new motor.

The DGUV sheet accepts a single motor brake when only the upper limbs can be under the axis for a
short time, with an automatic brake test (p. 6, 7 and 9):

- at 1.3 times the load, at least every 8 hours or every shift, with the axis in a safe position;
- after a failed test the axis goes to a safe position and the control asks for a repair;
- the first time, a failed brake is simulated to check the reaction (p. 10).

A passed test does not prove that the brake still stops a moving axis as fast as before (p. 2 and
3). For work under the axis, support it (p. 8).

### Two ways to stop it

The DGUV sheet prefers a controlled stop, also for an emergency stop and "if permitted by the risk
assessment", to prevent needless wear (p. 9). The choice is in
[ADR-0011](../adr/0011-controlled-stop-for-the-vertical-axis.md). Estimates at 2.5 m/min, going
down:

|                     | STO and brake at once | Controlled stop, then STO                   |
|---------------------|-----------------------|---------------------------------------------|
| Distance            | About 1 cm            | A few mm. About 2 cm if the drive pushes on |
| Energy in the brake | 60 to 80 J            | Almost none                                 |
| Torque gone after   | About 30 ms           | About 0.4 s, set on the safety relay        |

- The energy follows from 0.0028 kg·m² at the motor (axis plus motor with brake) and 2000 rpm, plus
  the weight of the table.
- The delay of the relay can be 20% off (the relay data sheet, p. 5): 0.4 s means 0.32 to 0.48 s.
  Its delayed contacts reach PL d (p. 1).
- The motor needs a command for the controlled stop, "quick stop" over EtherCAT (the manual, p. 777
  and 791). STO itself cannot do it.
- Without EtherCAT data the drive switches off by itself: `AL3E3`, by default after 4 cycles, and
  `AL180`, by default after 255 ms (`P3.022`, p. 497 and 498). This does not notice wrong commands.

### Control of the brake

- **As drawn, the drive cannot switch contactor `=F7=F2+L1-K1`.** An output of the drive may carry
  less than 40 mA (p. 121). The coil of an `LP1K` takes 3 W, which is 125 mA (data sheet of
  `LP1K0910BD`; ours is the `LP1K0601BD` of the same series). The output can fail, or stick with the
  brake released. Relay `RSB1A120BDPV` takes 0.45 W, about 19 mA, and switches 12 A at 28 V DC. The
  brake takes 21.5 W, 0.9 A (the catalog, p. 47).
- **One fault is enough to drop the table.** Only output `DO3` of the drive controls that contactor
  (sheet 15; our drive has no `DO3`, so it becomes `DO2`:
  [finding](voltage-separation.md#the-output-for-the-brake)), and the 24 V does not pass the safety relay (sheets 11 and 15). When the output or the
  contactor sticks, STO removes the torque while the brake stays released.
- **As drawn, the brake cannot be tested.** The drive releases the brake whenever it is switched on
  (p. 70), while the test needs a closed brake and a motor that pushes.
- `P1.043` sets when the drive closes the brake. A negative value appears to close it before the
  torque goes away. The manual does not say this outright; it follows from the notes on p. 430 and
  434. After an alarm or an emergency stop a negative value counts as 0 (p. 434).

### When the belt breaks

The brake is in the motor, so the toothed belt sits between brake and screw. When it breaks, no
brake holds the table, and the brake test does not notice. By estimate the table sinks 5 cm in the
first second, and faster after that: 300 kg, 5 mm pitch, 0.016 kg·m² for the screw with its pulley,
and no friction. The DGUV sheet asks that the transmission withstands twice the weight (p. 9).

## Unknown

- The weight of the table and the friction of the guideways. Both can be measured at the machine.
- Whether a counterweight or spring carries part of the table. Can be checked at the machine.
- How long the controlled stop takes, and so how short the delay of STO can be: T75.
- How much energy the motor brake may absorb. Delta gives no limit.
- Whether Delta or the supplier repairs the brake. The supplier can be asked.
- The type of the belt, and what its manufacturer prescribes for tension and inspection.
- How the drive builds the short circuit. Delta can be asked.
