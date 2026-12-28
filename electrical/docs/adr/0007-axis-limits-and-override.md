---
status: needs review
date: 2025-12-22
formerly: MDR-S3
---

# Axis limit switches are a last resort, with a manual override

The limit switches are hardwired and only protect the machine against overtravel. They are not used
for homing or normal motion. When one trips, the axis stops at once and the machine goes into a fault
state, without automatic recovery. The operator uses an override switch to move away from the limit,
restricted in distance and direction, so that recovery is always deliberate.

This is machine protection, not personal safety. It is separate from the emergency stop, and must
never inhibit or replace it.

## Considered options

- **Use the feedback circuit Y1/Y2 of the safety relay:** rejected in MDR-S3. It monitors contactors,
  not limit switches: [ADR-0015](0015-no-feedback-loop-on-the-safety-relay.md).

## Consequences

- Recovery is slower than an automatic one, and operators must know the procedure.
- The software gets more complex, the hardware stays simple.

## Needs review

What the control allows while an override is on is open:
[#8](https://github.com/johanvergeer/maho-mh400e/issues/8).
