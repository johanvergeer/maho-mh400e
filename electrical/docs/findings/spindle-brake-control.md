# How the VFD and the safety relay can control the spindle brake

Sources, with IDs from [`data/index.toml`](../../../data/index.toml):

- `exports.schematic`, `2025-12-29_1526`, sheets 07, 08, 22 and 43;
- `manuals.original-schematic`, sheets 08 and 19 (PDF page = sheet + 3);
- in `legal.documents`: `ifa-report-2-2017e-functional-safety-2019.pdf`, here "the IFA report";
- in `suppliers.documents`:
  - `delta_electronics/Manual_MS300.pdf`, here "the VFD manual" (printed page = PDF page - 9);
  - `delta_electronics/Instruction_sheet_CMM-EC02_03.pdf`, here "the EtherCAT manual" (PDF page =
    printed page);
  - `kendrion/operating-instructions-spring-applied-brake-BFK458.pdf`, here "the brake manual" (PDF
    page = printed page);
  - `kendrion/datasheet-electronic-modules-rectifiers-6-pole-BEG-16x-270-2024.04.pdf`, here "the
    rectifier data sheet" (one page);
  - `schneider_electric/tesys_catalog_2025.pdf`;
  - `abb/EN_ACS880-01_HW_V.pdf`.

Related to [#2](https://github.com/johanvergeer/maho-mh400e/issues/2). What the motor and the
brake can take is in [the finding on the spindle motor](spindle-motor.md).

**Relay output `RY1` of the VFD can release the brake with its function "RUN", but the manual does
not say literally what it does during STO. The safety relay therefore has to be able to close the
brake by itself. The brake must also be switched on the DC side, or it closes about 0.5 s late.**

## The output of the VFD

`RY1` is a relay output. It may switch 250 V AC, but only 30 V DC (VFD manual, PDF 59), and the
brake runs on 109 V DC. So `RY1` cannot switch the brake itself, only the coil of relay `=F1+L1-K2`.

| Function                | When the contact closes (VFD manual)                           | Fits                                                   |
|-------------------------|----------------------------------------------------------------|--------------------------------------------------------|
| 1, RUN                  | "when the drive is not in STOP" (PDF 327)                      | Yes                                                    |
| 29, frequency limit     | Output frequency at or above `Pr.02-34` (PDF 328)              | No: it opens each time the spindle reverses            |
| 33 and 34, zero speed   | Output frequency is 0 (PDF 329)                                | No: it says nothing about a coasting spindle           |
| 42, crane               | Current and frequency above a limit (PDF 333)                  | No: made for hanging loads                             |
| 68, safety output       | Always, except with STO or a fault in STO (PDF 330)            | No: it stays closed in a normal stop                   |
| 11, fault, the default  | When a fault occurs (PDF 326 and 328)                          | No, and dangerous: a fault would **release** the brake |

After a reset to factory settings `RY1` has function 11 again. Its setting, `Pr.02-13`, can be
read over EtherCAT as object `3002h`, sub-index `0Eh`. This follows from the rule on PDF 50 of the
EtherCAT manual.

### What it does during STO

During STO "the drive stops outputting", and the diagram shows "Outputs of the AC motor drive"
going from RUN to STOP (PDF 788, figure 17-5). That is the output to the motor. That `RY1` opens
too follows from its function, but the manual does not say it. T99 measures it.

### What it does at speed 0

Before the motor turns, the brake has to be open. The EtherCAT manual has a state in which the
drive is enabled without a speed (PDF 25 and 26). Whether `RY1` is already closed then is not in
either manual: T99. If not, `Pr.07-02` can hold the motor with direct current for a set time at
each start (VFD manual, PDF 400).

## The brake

- Releasing takes 115 ms, and closing 53 ms when it is switched on the DC side (brake manual, p.
  29).
- Switched on the AC side, closing takes 8 to 10 times longer (p. 29), so about 0.5 s. At 2880 rpm
  the motor makes more than 20 turns in that time (our calculation). Sheet 07 draws it that way.
- For emergency braking the manufacturer requires switching on the DC side (p. 30). AC only is
  allowed when a VFD stops the motor before the brake closes, but not for emergency braking (p.
  30).
- The reason: when only the AC is switched off, the current of the coil keeps circulating through
  the diodes of the rectifier and dies out slowly. A contact in the DC circuit breaks that loop.
  This is general electrical engineering: the brake manual only gives the times.
- Rectifier `=F1+L3-E1` is a 6-pole `BEG-161-270` (sheets 07 and 43). The maintainer has seen it,
  with its link, in the terminal box of the motor. Its data sheet draws both ways: the link on
  terminals 5 and 6 for "normal braking times", and a third contact there for "shortened braking
  times".
- **Spark suppressor:** for switching on the DC side one is needed (brake manual, p. 30). The
  rectifier has it inside, on terminals 5 and 6, to make the contact last longer (rectifier data
  sheet). A plain diode across the coil would make the brake slow again.
- **The original switched only the AC side:** contacts of `1K1` and `1K2` in the 110 V (sheet 08,
  paths 148 and 149), and just two wires to the brake, `150` and `170` (sheet 19). It shows no
  rectifier. The new design deviates from it on purpose.
- The limit of 24,000 J per stop (p. 29) equals a steel disc of 300 mm and 47 kg on the motor
  shaft at 2880 rpm (our calculation). The real energy is not known, but that is far more than a
  small motor, a belt and gears.

The gearbox has an idle position (operator manual, sheet 3.01-1, read in our translation in
`manuals/operator-manual/`). The spindle can then probably be turned by hand with the brake
closed, so a separate button to release the brake is not needed.

## The load on the gearbox

A brake that closes 0.5 s earlier does not brake harder: the spring decides the torque, not the
switching. The spindle hardly slows down in that 0.5 s, so the brake grips at almost the same speed.
With AC switching the torque may build up more gradually, but we found no figure for that.

- The brake gives 32 Nm at low speed and about 74% of that, 24 Nm, near 3000 rpm (brake manual, p.
  22 and 24). The rated torque of the motor is 7.3 Nm (our calculation: 2.2 kW at 2880 rpm). So
  the brake gives 3 to 4 times that.
- The gearbox does not get all of it: part of the torque stops the rotor of the motor itself. The
  rest grows with the inertia of the tool.
- The original braked this way at every stop, from full speed. The new design does so only in an
  emergency stop, a power failure and some faults. In a normal stop the VFD slows down first.
- **But motor and brake are not the original ones** ([finding](spindle-motor.md)). The torque of the
  original brake is not known, so it may have been lower.
- A brake of type E has a ring that lowers the torque, about 1.3 Nm per step (p. 22 and 64). That
  makes it close somewhat later (p. 30).

## The relay

| Property                               | Needed                               | `LP1K0601BD`, as drawn           | `CAD32BL`                                    |
|----------------------------------------|--------------------------------------|----------------------------------|----------------------------------------------|
| Switches the DC of the brake           | 40 W at 109 V                        | No rating for DC found (PDF 705) | 76 W at 125 V, a million times (PDF 625)     |
| Switches the AC                        | About 45 VA at 110 V, by estimate    | Yes (PDF 705)                    | 280 VA at 115 V, a million times (PDF 625)   |
| Normally open contacts                 | 3                                    | 3 (PDF 633)                      | 3 (PDF 609)                                  |
| Normally closed contacts               | 2: LinuxCNC and the tool clamp       | 1 (PDF 633)                      | 2 (PDF 609)                                  |
| These follow the others when one welds | Yes                                  | Not found                        | Yes, mechanically linked (PDF 624)           |
| Coil                                   | At most 2 A at 30 V DC through `RY1` | 24 V DC, 3 W (PDF 706)           | 24 V DC, 2.4 W, suppressed (PDF 609 and 623) |

Pages are those of `tesys_catalog_2025.pdf`. It writes the linked contacts for "CAD N32", which we
read as the same relay with 3 normally open and 2 normally closed contacts. AC and DC on different
contacts of one relay is not mentioned there, but the rectifier data sheet draws it that way, and
the insulation is rated at 690 V (PDF 622).

## STO for something other than an emergency stop

STO only means that the motor gets no energy to turn. Using it to keep a stopped motor from
starting is normal:

- the IFA report names it for "avoidance of unexpected start-up" (PDF 36), and starts it from a
  guard door in its examples (PDF 116 and 157). In one with a VFD, the VFD first stops the motor,
  and STO then prevents an unexpected start (PDF 184);
- ABB calls prevention of unexpected start-up a typical application of STO, next to the emergency
  stop (`EN_ACS880-01_HW_V.pdf`, PDF 363 and 364).

We found no source that uses it for a tool clamp. In the two-channel examples of the IFA report
that we read, a safety module usually sits between the contacts and STO. It also notices a stuck
contact.

## How it can fail

| Fault                                              | What happens                                                                                                                                                                             |
|----------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `RY1` stays closed                                 | The safety relay still closes the brake in an emergency stop. After a normal stop the brake stays open                                                                                   |
| `RY1` does not close, or a wire of the coil breaks | The brake stays closed. LinuxCNC sees that `-K2` is off and gives no speed                                                                                                               |
| `RY1` is back on function 11                       | LinuxCNC refuses to start. In an emergency stop the brake closes anyway                                                                                                                  |
| A contact of `-K2` welds                           | The brake can stay open. STO still removes the torque, and the spindle coasts. The normally closed contacts stay open: LinuxCNC refuses the next start, and the tool clamp stays blocked |
| 110 V or a wire of the brake is lost               | The brake closes against the motor. LinuxCNC sees the loss of 110 V (C41), but not a broken wire to the brake                                                                            |
| The brake is worn                                  | The spindle coasts. The time in the tool clamp interlock is longer than that                                                                                                             |
| The VFD loses its mains while turning              | `RY1` should open and the brake close: T99                                                                                                                                               |

## Unknown

- Whether the rectifier on the motor is the same version as the data sheet of 2024. Its label
  shows the type: T106.
- What `RY1` does during STO, at speed 0, after a fault and without mains. T99 shows it.
- What torque the gearbox and the milling head can take, and the torque of the original brake. T48
  builds up the braking step by step.
- Whether the brake is of type E, with the adjustment ring: T107.
- How long the spindle coasts without the brake. T103 shows it.
- Whether the two contacts in the STO wires of the VFD open close enough together. If not, it
  reports `STL1` or `STL2`, which only a power cycle clears (VFD manual, PDF 790). T105 shows it.
