---
status: accepted
date: 2026-12-23
---

# Use the wire colors of the schematic

The schematic moved away from the colors in
[ADR-0003](0003-wire-colors-separate-n-from-0-v.md) without a record: +24 V and the I/O signals are
dark blue, and red is used for 110 V AC. The schematic is leading, so its colors count. The reason
for ADR-0003 still holds: N and 0 V each have their own color.

| Function                      | Color           | Code |
|-------------------------------|-----------------|------|
| Protective earth              | Green/yellow    | GNYE |
| AC phase, mains               | Black           | BK   |
| AC neutral, also of 110 V AC  | Light blue      | LB   |
| 110 V AC, phase               | Red             | RD   |
| +24 V DC and 24 V signals     | Dark blue       | DB   |
| 24 V DC return, 0 V           | Dark blue/white | DBWH |

The wires behind the safety relay use the same colors as the other 24 V wires. Source: the wire list
of export `2025-12-29_1526`.

## Consequences

- Red no longer means 24 V. Anyone who works from ADR-0003 would take a 110 V wire for a 24 V wire.
- Nine 24 V wires (`U24`) have no color in the wire list. They follow this table: dark blue.
