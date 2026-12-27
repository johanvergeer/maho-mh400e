---
status: accepted
date: 2025-12-22
formerly: MDR-001
---

# Keep the original transformer for the 110 V loads

The central lubrication pump and the spindle motor brake still need 110 V AC. The original
transformer keeps supplying them: it works, it is reliable, and a new one costs a lot without a
technical benefit.

## Considered options

- **New 110 V transformer:** adds cost, effort and risk, and improves nothing.
- **Convert the loads to another voltage:** means modifying or replacing parts that work.

## Consequences

- The cabinet keeps a legacy voltage, so its wiring and documentation need extra care.
- The transformer can still be replaced if it fails, or if it trips the supply breaker or gives the
  spindle brake too little voltage ([finding](../findings/supply-load.md#when-the-control-transformer-has-to-go)).
