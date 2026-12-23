---
status: accepted
date: 2025-12-22
formerly: MDR-002
---

# Use Beckhoff I/O over EtherCAT

The machine I/O uses Beckhoff hardware, with EtherCAT as the main fieldbus. EtherCAT is
deterministic enough for CNC and works with LinuxCNC, which
[stays the CNC layer](../../../docs/adr/0001-keep-linuxcnc-as-cnc-layer.md). Beckhoff offers a
complete range (I/O, motion, safety, power distribution) with clear documentation and long-term
availability.

## Considered options

- **Hardwired I/O with little or no fieldbus:** more wiring, harder to extend and maintain.
- **Another fieldbus, such as CAN or Profinet:** less suited to hard real-time motion here, or a
  worse fit with LinuxCNC.
- **Vendor PLC/CNC instead of LinuxCNC:** does not match the project goals, and adds scope and cost.

## Consequences

- The hardware costs more up front, and EtherCAT and Beckhoff have to be learned.
- Axes, I/O and peripherals can be added later without a redesign.
