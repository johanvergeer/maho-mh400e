---
status: accepted
date: 2026-12-26
---

# Run the spindle from a VFD

The original switched the spindle motor with contactors. We use a VFD (frequency inverter), the Delta
`VFD9A0MS43AFSAA` with EtherCAT card `CMM-EC02`. The 18 gears stay and still set the speed.

The VFD:

- turns the spindle slowly in both directions during a gear change. The original needed two extra
  contactors and a 3x90 V supply for that ([finding](../findings/spindle-motor.md));
- ramps the motor up. Started directly it draws 5 to 7.5 times its rated current, about 23 to 34 A,
  on a B16 supply (`tesys_catalog_2025.pdf`, PDF 285);
- has two-channel STO, Category 3 PL d (`Manual_MS300.pdf`, PDF 783, printed 774);
- reports status, current and faults to LinuxCNC over EtherCAT.

## Considered options

- **Contactors, as in the original:** no leakage current and no interference, and the brake may stop
  the spindle from full speed. But it takes four contactors plus the 90 V supply, and gives a high
  starting current, no speed control and no STO.

## Limits

- Speed between 80 and 100% of the selected gear, never above 50 Hz. Only a gear change goes slower.
- In a normal stop the VFD slows the spindle down, and then the brake holds it.
- LinuxCNC warns when the motor runs too long under heavy load, because the VFD does not guard the 30%
  duty of the motor.

## Consequences

- STO removes the torque but does not brake. The brake closes at the same moment
  ([ADR-0013](0013-spindle-brake-closes-at-once.md)).
- The "zero speed" outputs of the VFD follow its output frequency (functions 33 and 34, PDF 329,
  printed 320). It can also estimate the motor speed, but the manual does not say that this works
  while the output is off. After STO it can report zero while the spindle still coasts, so this must
  not be the only signal for the tool clamp interlock
  ([ADR-0014](0014-tool-clamp-interlock-by-time-and-sto.md)). A pulse sensor on input `MI7` would
  measure the real speed (`Pr.02-47` and `Pr.10-00`, PDF 334 and 440, printed 325 and 431).
- Residual current protection must be Type B (PDF 41, printed 32):
  [#16](https://github.com/johanvergeer/maho-mh400e/issues/16).
- The motor cable is shielded, at most 20 m for EMC class C2 (PDF 104, printed 95).
- Motor protection and ramp settings:
  [#22](https://github.com/johanvergeer/maho-mh400e/issues/22).
