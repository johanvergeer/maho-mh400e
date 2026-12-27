---
status: accepted
date: 2026-12-27
---

# One earth bar, two earth wires per servo drive, and earthed 110 V and 24 V

All protective earth (PE) wires come together on one copper bar in the cabinet. Each wire has its
own screw, and no part gets its earth through another part. One side of the 110 V and the 0 V of
the 24 V are linked to that bar, each at one point. Sources are in [the
finding](../findings/protective-earthing.md).

| Part                                                                                     | PE                                                              |
|------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| Servo drives                                                                             | Two wires of 4 mm² each                                         |
| VFD, mains filters, supply cable                                                         | 4 mm²                                                           |
| Other parts, and cabinet, mounting plate, door, transformer compartment, panel and frame | As thick as the phase, and at least 2.5 mm² for a separate wire |
| Motors and pumps outside the cabinet                                                     | The PE wire in their own cable                                  |

The metal parts keep their earth bolts and their original wires, when these are undamaged.

## Deviation from the manual of the servo drives

Delta prescribes one wire of at least 10 mm². We use two of 4 mm², because:

- it is one of the ways to meet IEC 61800-5-1, according to ABB and SEW. Delta refers to that
  standard, but names only the thick wire;
- it also protects against a loose screw, which one thick wire does not;
- 10 mm² needs lugs and a crimping tool that nothing else on this machine needs.

The drive has two earth screws. The first wire goes on one, and the second on the other, together
with the PE of the motor cable. At the bar each has its own screw.

## Considered options

- **Distribution block `-X5` of the schematic:** takes flexible wire up to 4 mm², is green instead
  of green/yellow, and has 12 connections, too few.
- **One wire of 4 mm² per servo drive:** one broken wire or loose screw is then enough for a shock.
- **All wires on the bolts in the cabinet:** loosening one nut then takes the earth away from
  several parts.
- **An extra earth wire of 10 mm² to the distribution board:** not needed for a CEE plug with 4 mm²,
  as long as the leakage stays below 10 mA.
- **110 V and 24 V without a link, with insulation monitoring:** an extra device, to keep running
  after a fault. This machine may stop.

## Conditions

- An electrician measures the leakage current before the machine is used. Above 10 mA the supply
  cable alone is not enough, and an extra measure is needed first.
- The plug, the strain relief and the PE are checked
  [every 3 months](../../commissioning.md#every-3-months).
- Residual current protection that suits the drives:
  [#16](https://github.com/johanvergeer/maho-mh400e/issues/16).
