---
status: accepted
date: 2025-12-22
formerly: MDR-003
---

# Keep LinuxCNC as the CNC layer

The machine keeps LinuxCNC instead of moving to a vendor CNC. It is open and can be debugged down to
HAL, logs and source, which matters in a retrofit with many unknowns. It can deal with parts that are
specific to Maho, such as the switching logic and interlocks, and it supports EtherCAT, so it works
with the [Beckhoff I/O](../../electrical/docs/adr/0002-beckhoff-io-over-ethercat.md).

## Considered options

- **Vendor CNC, for example Beckhoff:** higher cost, paid training, much initial configuration, and
  limited or unclear documentation for some modules.
- **Fully proprietary CNC platform:** vendor lock-in, uncertain long-term support, and less room for
  Maho-specific hardware.

A well-known vendor CNC might raise the resale value. That is uncertain and not a main goal.

## Consequences

- The machine depends on a PC with a real-time kernel, which may not be easy to replace.
- Integration and debugging are our own work, which costs time.
