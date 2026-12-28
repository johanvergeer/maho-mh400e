# What the spindle motor and its brake can take

Sources, with IDs from [`data/index.toml`](../../../data/index.toml):

- the nameplates in `photos.machine`: `spindlemotor/20250315_150102.jpg` (motor) and
  `spindlemotor/20250315_150112.jpg` (brake);
- `manuals.original-schematic`, sheets 01, 03 and 08 (PDF page = sheet + 3);
- in `suppliers.documents`:
  - `delta_electronics/Manual_MS300.pdf`;
  - `kendrion/operating-instructions-spring-applied-brake-BFK458.pdf`, BA 14.0168, 06/2021, here "the
    operating instructions" (PDF page = printed page);
  - `kendrion/brochure-spring-applied-brake-bfk458-2022.10.pdf`, here "the brochure" (PDF page =
    printed page).

Related to [#12](https://github.com/johanvergeer/maho-mh400e/issues/12) and
[#2](https://github.com/johanvergeer/maho-mh400e/issues/2).

**The motor is not the original one, and its brake may stop the spindle from full speed. At full load
the motor may only run 30% of the time, and the motor protection of the VFD does not guard that.**

## The motor

| Property | Fitted now                | Original (parts list) |
|----------|---------------------------|-----------------------|
| Type     | MEZ `7AA90L02`            | Siemens               |
| Number   | `UD 1609/1854124-001-003` |                       |
| Power    | 2.2 kW                    | 2.2 kW                |
| Voltage  | 230/400 V, delta/star     | 380/660 V             |
| Current  | 4.55 A at 400 V           | 4.8 A (sheet 01)      |
| Speed    | 2880 rpm at 50 Hz         | 3000 rpm (sheet 01)   |
| Duty     | `S3 30%`                  | Not given             |

On 400 V the motor must be connected in star. The nameplate also allows 60 Hz: 3480 rpm, at 460 V.

**Duty.** `S3 30%` means intermittent use: at full load, on for 30% of the time. The nameplate gives
no cycle time and no rating for continuous use.

**Protection by the VFD.** The MS300 can estimate the heating of the motor from current, frequency and
time (`Pr.06-13`, PDF 380 to 382, printed 371 to 373):

- It is **off** by default. Setting 1 is for a motor with the fan on its shaft.
- Its curve never trips at 100% load and 50 Hz: it only starts above about 110%. It assumes a motor
  that may run continuously, so it does not guard the 30%. This follows from the diagram on PDF 382.
- Its count is lost when the VFD loses power.

## The brake

INTORQ `BFK458`, 32 Nm, 40 W, 109 V DC / 120 V AC ±10%. The label gives no size, but among the
listed torques 32 Nm occurs only at size 12 (operating instructions, p. 22).

- **Braking from full speed is allowed.** The brochure rates size 12 up to 32 Nm as a service brake
  and up to 46 Nm as a holding brake (p. 7). The limit of 500 emergency stops there is for holding brakes.
- One stop may take 24,000 J (operating instructions, p. 29), up to 3600 rpm (brochure, p. 7).
- **The supply is tight.** The brake needs at least 108 V AC, and the transformer gives 110 V (sheet
  03). With a small voltage drop the brake may not release fully, and then it drags.
- Switching on the AC side makes it engage about 10 times slower. The manufacturer requires switching
  on the DC side for emergency braking (operating instructions, p. 30). Sheet 07 of the export draws
  AC-side switching.

## Turning during a gear change

The original did not jog the motor on 380 V. Contactors `11K1` and `11K2` connected it to 3x90 V
(sheet 01), taken from transformer `6T1` (sheet 03).

## Unknown

- The energy of one stop. The inertia of motor, belt and gearbox is not known. The limit is far away:
  [finding](spindle-brake-control.md#the-brake).
- The lining of the brake and its wear. Can be checked at the machine.
- The voltage at the brake under load. Can be measured once the transformer is connected.
- Whether the fan is on the motor shaft. Can be checked at the machine.
- Whether the gearbox can take an input speed above that at 50 Hz.
