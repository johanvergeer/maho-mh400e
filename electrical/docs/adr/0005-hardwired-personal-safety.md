---
status: proposed
date: 2025-12-22
formerly: MDR-S1
---

# Personal safety is hardwired, machine protection may be software

The original machine mixes both in relay logic, which is hard to change and to debug. We separate
them. **Personal safety** is hardwired, uses safety-rated parts (safety relay, STO), fails safe on
power loss, wire break or component failure, and never depends on LinuxCNC, a PLC or the fieldbus.
**Machine protection** (axis limits, controlled braking, interlocks, sequences and timing) may be
done in software, which is easier to adapt and diagnose.

Hardwired safety can always override software. A software fault may stop the machine, but must never
cause unsafe motion.

## Consequences

- Beckhoff I/O modules that matter for safety get their power through a safety-controlled supply.
  Software can ask for something, but the safety hardware decides whether there is power.
- When machine protection fails, personal safety must still bring the machine to a safe state.

## Before this is accepted

Was `Accepted` as MDR-S1. A safety decision here also needs a source with page number, an active
search for ways it can fail, and a described test on the machine.
