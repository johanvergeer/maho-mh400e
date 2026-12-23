---
status: superseded by ADR-0004
date: 2025-12-27
formerly: MDR-004
---

# Separate N from 0 V by wire color

IEC 60445 reserves blue for the AC neutral, but does not tell light blue from dark blue. The cabinet
holds both AC neutral and 24 V DC return, so "blue" alone is ambiguous. We therefore give each its
own color and use explicit color codes in the schematic, reports, labels and orders.

| Function                | Color             | Code |
|-------------------------|-------------------|------|
| Protective earth        | Green/yellow      | GNYE |
| AC phase                | Black             | BK   |
| AC neutral              | Light blue        | LB   |
| 24 V DC return, 0 V     | Dark blue/white   | DBWH |
| +24 V DC                | Red               | RD   |
| Signals and I/O         | White             | WH   |
| Blue, not specified     | Blue              | BU   |

Avoid BU where AC and DC are mixed. A striped wire is coded as base color plus stripe color.

## Considered options

- **Strict IEC, BU for every blue wire:** ambiguous.
- **Identify only by label or signal name:** the difference must be visible on the wire itself.

## Consequences

- This deviates from IEC 60445 and must be documented.
- Wires must be ordered in these exact colors, and the convention must not be applied partly.
