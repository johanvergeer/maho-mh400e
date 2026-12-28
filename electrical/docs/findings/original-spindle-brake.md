# How the original machine controlled the spindle brake

Source: `manuals.original-schematic` in [`data/index.toml`](../../../data/index.toml), sheets 01, 03,
07, 08, 09, 14, 15 and 19 (PDF page = sheet + 3). Related to
[#2](https://github.com/johanvergeer/maho-mh400e/issues/2).

**The brake engaged at the moment the motor was switched off. No timer delayed it.** The timer
that exists, 1K6, only delayed the signal "spindle stopped".

## The brake

Brake 1Y1 is part of spindle motor 1M1 and works on 110 V AC (sheets 08 and 19).

- Its coil gets power through an auxiliary contact of 1K1 (clockwise) or 1K2 (counterclockwise), the
  contactors that also switch the motor (sheet 08, paths 148 and 149).
- So the coil has power while the motor runs. The schematic does not say how the brake works, but
  it follows from this that power releases it and a spring applies it.
- When the contactor drops out, motor and brake coil lose power together. The spindle brakes from
  full speed, with the motor disconnected.

An emergency stop has the same effect. S1 cuts the 110 V supply of both contactors and the brake
(sheet 07, path 127). A trip of motor protection 1Q1 does too.

## During a gear change

Relay 11K8 (start gear change) switches the brake coil to another supply. The brake is then released
as long as 1K7 reports the spindle as stopped (sheet 08, paths 143 to 149). This lets 11K1 and 11K2
jog the motor so that the gears can mesh.

## The timer

Relay 1K6 is parallel to the brake circuit and is delayed on release (sheet 08, path 150). It keeps
relay 1K7 energized for a set time after the contactor drops out (sheet 15, path 284). Only then does
1K7 drop out and:

- report "spindle stopped" to the CNC (sheet 14, path 263);
- allow the tool clamp to be released (sheet 09, path 178);
- allow the motor to jog for a gear change (sheet 08, path 145).

So "stopped" was a matter of time, not a measurement.

An emergency stop is an exception. It also drops out 7K2 (sheet 07, path 133), which cuts the +24 V
supply of 1K7 (sheet 03, path 45). 1K7 then drops out at once, without the delay.

## Unknown

- The time set on 1K6. It is not in the schematic, and the cabinet has been emptied.
- How long the brake takes to stop the spindle. The schematic does not give it.

## What this means for the new design

The choices that followed are in [ADR-0013](../adr/0013-spindle-brake-closes-at-once.md) and
[ADR-0014](../adr/0014-tool-clamp-interlock-by-time-and-sto.md).

- The original gives no example of a delayed brake.
- The brake must also be released while the motor jogs for a gear change, not only while milling.
- The original disconnected the motor when the brake engaged. With a VFD that is not a given.
