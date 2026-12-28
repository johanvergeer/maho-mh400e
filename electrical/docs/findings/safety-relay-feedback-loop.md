# What the feedback loop of the safety relay adds

Sources, with IDs from [`data/index.toml`](../../../data/index.toml). Page numbers are PDF pages:

- `exports.schematic`, `2025-12-29_1526`, sheets 07, 22 and 36;
- in `suppliers.documents`:
  - `phoenix_contact/db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf`, here "the relay data sheet";
  - `delta_electronics/Manual_ASDA-B3.pdf`, here "the drive manual";
  - `delta_electronics/Manual_MS300.pdf`, here "the VFD manual".

Related to [#6](https://github.com/johanvergeer/maho-mh400e/issues/6). The choice is in
[ADR-0015](../adr/0015-no-feedback-loop-on-the-safety-relay.md).

**The loop `Y1`/`Y2` lets the safety relay refuse a reset while an external contactor is stuck. Our
drives do not need it for PL d, the VFD has no contact for it, and the drives and the VFD already
report a lost channel themselves. Without a loop, `Y1` and `Y2` must be bridged, or the relay never
switches on.**

## What `Y1`/`Y2` does

- It is the feedback circuit. The normally closed contacts of external contactors or extension
  devices with force-guided contacts go in it, or in the wire of the reset button (relay data sheet,
  p. 17).
- When nothing external is monitored, `Y1` and `Y2` are bridged (p. 17, figure 12, variant 4).
- The relay needs it closed to switch on. It does not have to stay closed after that: the contacts of
  the monitored contactors open as soon as the relay switches on. This follows from the examples (p.
  20 and 21).
- The data sheet gives no voltage, current or polarity for `Y1`/`Y2`.

## What the drives and the VFD can report

| State                      | Contact EDM of a drive (drive manual, p. 162 and 182) | Alarm of the drive      | VFD (VFD manual, p. 784) |
|----------------------------|-------------------------------------------------------|-------------------------|--------------------------|
| Both channels on           | Open                                                  | None                    | None                     |
| Both channels off          | Closed                                                | `AL500`                 | `STO`                    |
| Only the first channel off | Open                                                  | `AL501`, after 1 second | `STL1`                   |
| Only the second one off    | Open                                                  | `AL502`, after 1 second | `STL2`                   |

- **The drives fit such a loop in principle.** Delta draws the EDM outputs of three drives in series
  to a safety relay (drive manual, p. 186), as sheet 22 does.
- **The VFD does not.** Its manual shows no contact for the state of STO (p. 59 and 784). Sheet 22
  draws a contact of the VFD with the note "set VFD feedback contact terminal numbers".
- **EDM is not a dry contact, but a transistor.** Current flows only from pin 7 to pin 8, with up to
  1.5 V lost per drive (drive manual, p. 175 and 186). As drawn, `Y2` must then be the positive side.
  Nothing says that it is.
- The manual contradicts itself on what EDM may switch: 24 V and 50 mA (p. 175), or 80 V and 0.5 A (p.
  179). It depends on the certification of the drive, and which one we have is not known.

## Is it required?

Not for PL d, which is our goal ([ADR-0010](../adr/0010-safety-functions-at-pl-d.md)). A drive reaches
PL d without monitoring of EDM, and PL e only with it (drive manual, p. 161). The VFD reaches PL d with
its two inputs (VFD manual, p. 783).

## A stuck channel shows itself in an emergency stop

When a contact or wire keeps one channel at 24 V, an emergency stop switches off only the other one.
That still removes the torque. The drive then reports `AL501` or `AL502` after 1 second, and the VFD
`STL1` or `STL2`. Only a power cycle clears these (drive manual, p. 937; VFD manual, p. 790).
`AL500` and `STO` can be cleared without one.

A check by LinuxCNC has to take this into account:

- **It must wait.** For the first second a drive can report `AL500`, also with one channel stuck
  (drive manual, p. 164). The vertical axis gets STO later than the others (C25), so the time counts
  from there.
- **The error code over EtherCAT is not enough.** Object `603Fh` gives `9000h` for `AL500` to `AL503`
  (p. 819). Object `2001h`, which is parameter `P0.001`, gives the alarm itself (p. 398 and 743). The
  VFD has a number for each: 72 for `STL1`, 76 for `STO` and 77 for `STL2` (VFD manual, p. 791).
- **`P1.120` must be 1 or 3.** Otherwise there is no `AL500` (drive manual, p. 162). The default is
  3 (p. 165).

## How it can fail without the loop

| Fault                                          | What happens                                                                                                |
|------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| One channel stays at 24 V                      | The other one stops the motor. Drives and VFD report it, and LinuxCNC refuses                               |
| The same, and the mains is switched off and on | The report should come back, because only one channel is off. The manuals do not say this: T108             |
| The same, and LinuxCNC skips the check         | After a power cycle the machine can be used until the next emergency stop. The other channel still stops it |
| Both channels stay at 24 V                     | No STO. That takes two faults. A loop would not prevent it, only refuse the next reset                      |
| The reset follows within 1 second              | The drives cannot see a stuck channel yet. LinuxCNC refuses and asks for a longer emergency stop: T109      |
| The bridge comes loose                         | The relay does not switch on. That is safe                                                                  |

A loop through the drives would stop the third case without software, but only for the axes, not for
the spindle.

## Unknown

- What voltage, current and polarity `Y1`/`Y2` has. Phoenix Contact can be asked. Only needed when a
  loop is used after all.
- Whether the drives and the VFD report a stuck channel again after a power cycle: T108.
- Whether LinuxCNC can read `2001h` during operation. The bench test can show it:
  [#28](https://github.com/johanvergeer/maho-mh400e/issues/28).
