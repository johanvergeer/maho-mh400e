# Protective earthing and the earth links

Sources: sheets 06 to 21 of `exports.schematic` and its wire and cable lists; sheets 01, 03 and 17
of `manuals.original-schematic` (PDF page = sheet + 3); and in `suppliers.documents`:
`Manual_ASDA-B3.pdf` and `Manual_MS300.pdf` (`delta_electronics`), `EN_ACS880-01_HW_V.pdf` (`abb`,
a drive we do not use, but its manual explains the standard), and
`Steuerstromkreise_HSellner_EN.pdf` (`bender`). Photos in `photos.machine`. All IDs are in
[`data/index.toml`](../../../data/index.toml). Answers
[#15](https://github.com/johanvergeer/maho-mh400e/issues/15).

**No: as drawn, most metal parts have no protective earth (PE) that ends on a terminal, and the 110
V and 24 V circuits are not linked to earth, while the original machine had both.** The solution is
in [ADR-0012](../adr/0012-one-earth-bar-and-earthed-secondary-circuits.md).

## What the schematic shows

| Sheet          | Part                                                                 | PE as drawn                                                               |
|----------------|----------------------------------------------------------------------|---------------------------------------------------------------------------|
| 06             | Supply                                                               | From `-X001` to an earth symbol. Block `-X5`, for PE, has no wires        |
| 07             | VFD                                                                  | To an earth symbol, without a terminal                                    |
| 07, 15         | Brake resistors                                                      | None                                                                      |
| 07             | Spindle motor                                                        | Right: through `-X410-4` to the VFD                                       |
| 08             | Hydraulic pump                                                       | Stops at `-X420-4`                                                        |
| 09             | Lubrication pump                                                     | To an earth symbol. No PE terminal on `-X430`                             |
| 10             | Transformer, core and screen                                         | Two `GND` terminals, not connected                                        |
| 11             | 24 V supplies `-G1` and `-G2`                                        | `PE` terminal not connected                                               |
| 13, 15, 17     | Mains filters                                                        | To an earth symbol, without a terminal                                    |
| 13, 15, 17     | Servo drives                                                         | Only through the filter: without the filter the drive has no earth        |
| 13, 15, 17     | Servo motors                                                         | Right: a PE wire in the motor cable, 4 x 1.5 mm² (`MS-B3-01-xxx-A_S.pdf`) |
| 21             | Heat exchanger                                                       | `PE` terminal not connected                                               |
| Not on a sheet | Mounting plate, cabinet, door, transformer compartment, panel, frame | None                                                                      |

The wire list ends the PE of two drives on signal connectors: `=F7=F1+L1-G1.CN1 (I/O):GND` and
`=F7=F2+L1-G1.CN2 (Encoder):GND`. The sheets draw it on the `GND` terminal beside the mains.

The original has PE terminals for motors and pumps `1M1` to `3M1`, the axis motors `8M1` to
`10M1`, the mounting plate, the cabinet, the transformer compartment and the housing of the
control station (sheet 17). It shows none for the gearbox motors. The photos show earth wires with
ring lugs on bolts in the cabinet (`control_cabinet/20261223_164534.jpg`).

## Size of the PE

| Where                                               | Rule                                                                          | Source                          |
|-----------------------------------------------------|-------------------------------------------------------------------------------|---------------------------------|
| In a cable, phase up to 16 mm²                      | As thick as the phase                                                         | `EN_ACS880-01_HW_V.pdf`, PDF 88 |
| A separate wire                                     | At least 2.5 mm² with mechanical protection, such as in a duct, 4 mm² without | The same page                   |
| Servo drive, leaks more than 3.5 mA in normal use   | At least 10 mm² copper                                                        | `Manual_ASDA-B3.pdf`, PDF 5     |
| The same leakage, according to ABB on IEC 61800-5-1 | 10 mm², **or** a second PE wire of the same size as the first                 | `EN_ACS880-01_HW_V.pdf`, PDF 88 |
| The same leakage, behind an IEC 60309 connector     | 2.5 mm² is enough in a cable with strain relief                               | The same page                   |
| VFD `VFD9A0MS43AFSAA`, earth terminal               | 4 mm², as minimum and as maximum                                              | `Manual_MS300.pdf`, PDF 49      |
| VFD, casing to earth                                | 10 mm² or an earth leakage breaker is recommended                             | `Manual_MS300.pdf`, PDF 41      |

SEW gives the same two alternatives for leakage from 3.5 mA:
[Leakage currents](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55911255819.html)
(edition 11/2025, read on 2026-12-27). The standard itself was not read.

The 10 mm² is not for the current. A drive leaks also when nothing is wrong, so one broken PE wire
is enough to give a shock. With a pump, a second fault is needed. The wire must therefore hardly
ever fail, by being thick or by being double.

### The supply cable

The machine has a red CEE plug, 5 pins, 16 A, and a cable of 5 x 4 mm² (stated by the maintainer).
That meets the rule for an IEC 60309 connector. The sources differ about large leakage:

- ABB and SEW give no upper limit for this rule.
- Beckhoff accepts it only below 10 mA, and asks for a fixed connection of at least 10 mm² above
  that: [AX8000, leakage
  currents](https://infosys.beckhoff.com/content/1033/ax8000_ba/7920006155.html) (read on
  2026-12-27).

The total leakage is unknown. Each drive leaks more than 3.5 mA and each filter 3.2 mA (`Netfilters
datasheet NF-XX-1PH-DLC.pdf`), but the drives are on different phases, so part of it can cancel out.
It has to be measured.

If the cable is pulled out of the strain relief, PE must be the last wire to break (ABB, PDF 88).

## Earth links

Sheet 03 of the original links one side of each secondary circuit of the transformer to PE:
terminals 50 (24 V AC), 52 (220 V) and 150 (110 V), and 0 V of both 24 V DC circuits, 201 and 203.
Without the link it asks for insulation monitoring.

- **With a link**, an earth fault in the other wire is a short circuit, and the protection switches
  off (Bender, PDF 2).
- **Without a link**, the first earth fault does nothing and stays unnoticed. A second one can start
  something or keep it from stopping (Bender, PDF 2 and 3).

In the new design this concerns 110 V, with the spindle brake and the lubrication pump, and 24 V,
with all inputs, contactors and the brake of the vertical axis. Bender itself, a manufacturer of
insulation monitors, prefers unearthed circuits with monitoring, mainly to keep a plant running
after a fault. That is no goal here: this machine may stop.

The 24 V supplies are suitable for an earthed 0 V, called PELV
(`db_en_trio_ps_2g_1ac_24dc_10_105901_en_00.pdf`, PDF 5). The manual of the safety relay forbids
mixing circuits with and without a link, SELV and PELV
(`db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf`, PDF 12). So when 0 V of `=F6+L1-G1` is earthed,
that of `-G2` must be too.

## What can still go wrong

- **A PE wire comes loose:** the drives have a second one. Every other part needs a second fault
  before it is dangerous, and the check every 3 months must find it.
- **The PE in the supply cable or the plug breaks:** then all metal can get live through the
  leakage of the drives. The residual current protection should then protect, but the present one
  does not suit the drives, see below.
- **A second link** between 0 V or 110 V and earth: current then flows through PE, and removing the
  link for a measurement no longer separates the circuit. The test looks for this.
- **The other windings of the transformer** (terminals 4 to 10) are not used, but are live. They
  must be covered.

## Residual current protection

The photo `b16_automaat_meterkast/20261227_132602.jpg` shows the breaker of the supply: ABB
`DS203NC`, B16, 30 mA, type A. Delta asks for type B with a delay, and at least 200 mA
(`Manual_ASDA-B3.pdf`, PDF 58), and for the VFD type B (`Manual_MS300.pdf`, PDF 41). It may trip
without a fault, and a drive fault with direct current may keep it from tripping. This is worked
out in [#16](https://github.com/johanvergeer/maho-mh400e/issues/16).

## Measuring

- **PE:** the standard for machines gives no number for the resistance, according to [Forum
  Verlag](https://www.forum-verlag.com/fachwissen/elektrosicherheit-und-elektrotechnik/pruefen-von-maschinen-nach-din-en-60204-1-vde-0113-1-uebergangsfrist-pruefprotokoll-und-grenzwerte)
  (2021-11-24, read on 2026-12-27). Compare it with the resistance of the wire. Our own calculation
  for copper: 4.6 mΩ per metre at 4 mm², and 7.4 mΩ at 2.5 mm².
- **Insulation:** at least 1 MΩ at 500 V DC for mains and 110 V, and 0.5 MΩ at 250 V DC for 24 V,
  with the electronics disconnected. These are the values for fixed installations, VDE 0100-600
  (`Isolationswiderstand_pruefen_messen_ueberwachen_de_m_Literaturhinweis.pdf` of Bender, PDF 2).
- **Fault loop:** at most 0.69 Ω for the drive of 1.5 kW and 0.75 Ω for those of 1 kW, in a TN
  system (`Manual_ASDA-B3.pdf`, PDF 58). Whether the house has a TN or TT system is not known.

## Unknown

- The total leakage current. Measured when the drives first get mains.
- TN or TT, and the loop impedance. An electrician can measure both.
- Whether two lugs fit under one earth screw of the drive. The drive of the X-axis is there to try.
