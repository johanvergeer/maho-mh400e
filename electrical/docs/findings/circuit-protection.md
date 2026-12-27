# Protection of every circuit

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- `exports.schematic`, sheets 06 to 22, with its wire list and parts list;
- `manuals.original-schematic`, sheets 01 and 03 (PDF page = sheet + 3);
- in `suppliers.documents`:
  - `siemens/iecstandards-technicalguide-icp-us_2017-10.pdf`, here "the Siemens guide": it quotes
    IEC 60204-1. The standard itself was not read;
  - `delta_electronics/Manual_ASDA-B3.pdf` and `delta_electronics/Manual_MS300.pdf`;
  - in `phoenix_contact`: `phoenix-contact-2905744-en.pdf` (`-Q2`),
    `db_en_trio_ps_2g_1ac_24dc_10_105901_en_00.pdf` (24 V supplies) and
    `db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf` (safety relay);
  - `schneider_electric/Laagspanningssystemen en -componenten 2013.pdf`, here "the Schneider
    catalog";
  - `epa/Netfilters datasheet NF-XX-1PH-DLC.pdf`.

Answers [#18](https://github.com/johanvergeer/maho-mh400e/issues/18).

**No. As drawn, the control transformer is short-circuited, the brake resistor of the VFD can
overheat unnoticed, and two 24 V circuits have their protection at the wrong end. Changes C36 to C41
in [`changes.md`](../../changes.md) solve this. The other circuits are right, some with a lower
setting.**

## The rule

The current of the load must be below the setting of the protection, and that setting below what the
wire may carry (Siemens guide, p. 143). In a duct at 40 °C (p. 140), and with nine equally loaded
circuits together, a factor of 0.5 (p. 142):

| Wire     | One circuit | Nine circuits |
|----------|-------------|---------------|
| 0.75 mm² | 8.6 A       | 4.3 A         |
| 1.0 mm²  | 10.3 A      | 5.2 A         |
| 1.5 mm²  | 13.5 A      | 6.8 A         |
| 2.5 mm²  | 18.3 A      | 9.2 A         |
| 4 mm²    | 24 A        | 12 A          |

The wire sizes themselves are checked against every terminal in
[#29](https://github.com/johanvergeer/maho-mh400e/issues/29).

## Per circuit

| Sheet      | Circuit                              | Protection             | Verdict                                                                                                                                    |
|------------|--------------------------------------|------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|
| 06         | Supply, 4 mm²                        | B16                    | Right                                                                                                                                      |
| 07         | VFD, 2.5 mm²                         | `GV2ME16` at 12 A      | Set to 10 A. The VFD takes at most 9.9 A (`Manual_MS300.pdf`, p. 68)                                                                       |
| 07         | Brake resistor of the VFD            | None                   | [Wrong](#the-brake-resistor-of-the-vfd)                                                                                                    |
| 08         | Hydraulic pump, 1.5 mm² and `W2`     | `GV2ME06` at 1.2 A     | Right                                                                                                                                      |
| 10         | Control transformer, 400 V           | `GV2ME14`, 6-10 A      | [Wiring wrong](#the-control-transformer), type right. Set to 6 A                                                                           |
| 10         | 110 V, 0.75 mm²                      | `=F6+L1-F1`, C4        | Right. The original also had 4 A with 0.75 mm² (sheet 03)                                                                                  |
| 11         | 24 V supplies, mains side, 1.5 mm²   | B16                    | Right. The supply allows 6 to 16 A in front of it, and has a fuse of 6.3 A inside (p. 3)                                                   |
| 11         | Outputs of `=F6+L1-Q2`               | 0.5 to 10 A per output | Settings were missing: C38                                                                                                                 |
| 11, 22     | 24 V that drops in an emergency stop | 4 A, at the end        | [Wrong](#24-v-with-the-protection-at-the-end)                                                                                              |
| 11, 15     | Brake of the vertical axis           | 4 A, at the end        | [Wrong](#24-v-with-the-protection-at-the-end)                                                                                              |
| 13, 15, 17 | Servo drives, 2.5 mm²                | `GV2ME16` at 12 A      | Set to 10 A, see [below](#servo-drives)                                                                                                    |
| 21         | Heat exchanger                       | `=F26+L1-F1`, C2       | Right. In front of it, 1.0 mm² has only the B16. That is allowed below 3 m in a duct (Siemens guide, p. 121). Its wire size is part of #29 |
| 22         | STO wires, 0.25 mm²                  | `-Q2`, 0.5 A           | Right with the factory setting of 0.5 A (p. 2). The electronics limit the current to about 1 A (p. 2)                                      |

The breakers with one phase are wired well: the phase runs through two poles and N through the
third, so all three carry current.

## The control transformer

**Sheet 10 connects each phase to two terminals of the same winding:** L1 to `U` and `1`, L2 to `V`
and `2`, L3 to `W` and `3`. In the original only `U`, `V` and `W` are the input (sheet 03).
Terminals `1` to `3` are taps on that winding that **supply** 3x90 V, through wires `2L1` to `2L3` to
contactors `11K1` and `11K2`, for turning the spindle slowly (sheet 01). The VFD does that now.

With both on one phase, the part of the winding between them is short-circuited. The protection then
trips when the transformer is switched on, and the winding may be damaged. T87 would then have led to
the wrong conclusion that the transformer has to go.

- Terminals `1` to `3` stay live, and have no isolation from the mains: they are part of the same
  winding. The ±5% terminals are too.
- **`U`, `V` and `W` stay the input**, although they are for 380 V. On 400 V the 110 V becomes about
  116 V without load (our calculation). That helps the spindle brake, which needs at least 108 V. If
  it turns out too high, the +5% terminals, for 399 V, lower it to 110 V. This use of the ±5%
  terminals follows from their names; no description by Maho was found.

**Setting of `-Q1`:** the transformer is rated 4.4 A, below the range of the `GV2ME14`.

- A `GV2ME10` (4-6.3 A) fits that better, but trips at once at 78 A ± 20% (Schneider catalog,
  p. 566), and [switching on](supply-load.md#switching-on) takes 88 to 176 A. The `GV2ME14` trips at
  138 A ± 20%, so only the highest peak may trip it. T87 shows that.
- An overload can only come from the 110 V, the only winding in use. `-F1` trips there at 4 A, which
  is about 0.7 A on 400 V. `-Q1` is then only needed for a short circuit.
- A fault inside the transformer between 4.4 and 6 A goes unnoticed until it grows. The original
  accepted more: its transformer was behind `Q2`, 10-16 A.

## Servo drives

- **The mains filters are rated 10 A**, so 12 A does not protect them.
- The heaviest cut takes about 4 A per drive ([finding](supply-load.md)). Full load, 10.4 or 11.7 A,
  does not occur for long, and short peaks do not trip a thermal protection.
- In a short circuit the breaker trips at once at 170 A, but the B16 already at 48 to 80 A. The whole
  machine then goes off, not only that drive. That is a nuisance and not a hazard.
- An earth fault may draw too little current for any breaker. The residual current protection covers
  that: [#16](https://github.com/johanvergeer/maho-mh400e/issues/16).

## 24 V with the protection at the end

Each 24 V supply delivers 10 A, and 15 A for 5 seconds (its data sheet, p. 4). A contact of the
safety relay may carry 6 A, and needs a fuse in front of it (its data sheet, p. 5).

- **24 V that drops in an emergency stop:** it runs from `=F6+L1-G1` through contact 13/14 of the
  safety relay, and only then to the protection `=F0+L1-X130`. A short circuit before `-X130` can
  weld the contact. The pumps and the gearbox motors then keep their 24 V in the next emergency
  stop. The spindle and the axes do stop, through STO. The relay notices a welded contact only at the
  next reset.
- **Brake of the vertical axis:** the same, from `=F6+L1-G2` to the protection at `-X450`. The other
  contact, in the 0 V wire (C28), can still apply the brake, but one of the two safeguards is gone.

In both cases the protection moves to the front. `-Q2` switches a short circuit off in 0.02 s (p. 3).

## The brake resistor of the VFD

`=F1+L1+L2-R1` turns the braking energy of the spindle into heat. It may take 500 W. When the
switching transistor in the VFD fails and stays on, it gets the full DC voltage: about 565 V on
100 Ω, or 3.2 kW (our calculation).

- The VFD cannot switch off its own failed transistor.
- The mains current is then about 5 A per phase, so neither the `GV2ME16` nor the B16 reacts.
- An emergency stop does not help: the mains of the VFD stays on.

Delta advises a thermal overload relay that switches off the mains contactor, and forbids using it to
disconnect the resistor itself (`Manual_MS300.pdf`, p. 65). At 500 W the resistor carries 2.2 A, so
that is the setting. The same goes for the resistor of the vertical axis
([#3](https://github.com/johanvergeer/maho-mh400e/issues/3)).

## Protection that trips unnoticed

- **110 V:** without it the spindle brake closes while the VFD keeps turning the motor. LinuxCNC only
  sees that contactor `=F6+L1-K1` is closed, also when `-Q1`, the transformer or `-F1` fails.
- **24 V:** `-Q2` has a signal contact for 1 to 100 mA (p. 3) that is not connected on sheet 11.

## Unknown

- How fast a thermal overload relay trips when the transistor fails, and whether the resistor
  survives that. Part of [#25](https://github.com/johanvergeer/maho-mh400e/issues/25). When it is too
  slow, a temperature switch on the resistor is needed.
- The data sheet of the 4 A protection `PTCB E1 24DC/4A NO`: only its drawing is in
  `suppliers.documents`. Part of [#26](https://github.com/johanvergeer/maho-mh400e/issues/26).
- The current of the Beckhoff modules, so the 2 A of outputs 5 and 8 of `-Q2` is provisional:
  [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).
- Whether the signal contact of `-Q2` is closed when all is well. The data sheet does not say it
  literally. T17 shows it.
