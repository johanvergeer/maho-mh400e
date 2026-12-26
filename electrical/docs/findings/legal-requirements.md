# What the law requires of the rebuilt machine

Sources, read on 2026-12-26, saved in `legal.documents` (ID from
[`data/index.toml`](../../../data/index.toml)). The PDF page is also the printed
page, unless given otherwise:

- "the Regulation": `regulation-2023-1230.pdf`,
  [Regulation (EU) 2023/1230](https://eur-lex.europa.eu/eli/reg/2023/1230) on machinery,
  14 June 2023, OJ L 165;
- "the corrigendum": `regulation-2023-1230-corrigendum-2023-07-04.pdf`, OJ L 169, printed p. 35
  (PDF p. 1);
- "the guide": `guide-machinery-directive-2006-42-ed2.3.pdf`,
  [Guide to application of the Machinery Directive 2006/42/EC](https://ec.europa.eu/docsroom/documents/60145),
  edition 2.3, April 2024. It explains the law and is not binding;
- "the decree": `stb-2026-261-warenwetbesluit-machines-2026.pdf`,
  [Warenwetbesluit machines 2026](https://zoek.officielebekendmakingen.nl/stb-2026-261.pdf),
  Staatsblad 2026, 261, with its explanatory notes;
- "the Arbobesluit": `arbobesluit-2026-08-01.xml`,
  [Arbeidsomstandighedenbesluit](https://wetten.overheid.nl/BWBR0008498), the Dutch rules on safety
  at work, version of 2026-08-01, cited by article;
- "the work instruction": `nla-werkinstructie-gewijzigde-machines-2024-04-19.pdf`,
  [Beoordelen van gewijzigde machines](https://www.nlarbeidsinspectie.nl/documenten/richtlijnen/2022/05/23/werkinstructie-beoordelen-van-gewijzigde-machines),
  Dutch Labour Inspectorate, 19 April 2024. It covers machines for professional use only (p. 4), and
  quotes a draft of the Regulation instead of the final text (p. 8 and 9).

Related to [#14](https://github.com/johanvergeer/maho-mh400e/issues/14). This is a reading of the
legal texts, not legal advice.

**For private use after 20 January 2027 the law puts no manufacturer's obligations on the owner who
rebuilds the machine, so it does not require guard switches. Paid work needs guarding in any case, and
the exception for private use cannot be relied on for it. The owner can then do the CE assessment
without an inspection body.**

## Is the rebuild a substantial modification?

**Assume yes.** The Regulation calls a modification substantial when the manufacturer did not plan it,
and it creates a new hazard or increases a risk, which requires one of these (art. 3(16), p. 14):

- guards or protective devices that make it necessary to modify the safety control system;
- additional measures for stability or mechanical strength.

The rebuild replaces the control, the drives and the emergency stop circuit. No source names this
case. It follows from the definition that "not substantial" would be hard to defend.

## Does the exception for non-professional use apply?

A substantial modification makes a person the manufacturer, with all obligations. A "non-professional
user" who modifies their own machine for their own use is exempt (art. 18, p. 25).

- **Private use only: yes**, in our reading.
- **Also paid work: do not rely on it.** The Regulation gives no definition of a non-professional user
  and no lower limit for occasional work. It only describes a consumer as one (recital 11, p. 2).

**What speaks against it:** a person who *manufactures* a machine for their own use is a manufacturer
(art. 3(18)(b), p. 14). The notes to the decree also count someone who rebuilds a machine into a new
product to use it (p. 20). Our reading is that art. 18 comes first, because it deals with
modification specifically. No source confirms this.

## Before and after 20 January 2027

The Regulation applies from that date (art. 54, p. 39). The original text says 14 January; the
corrigendum changed it.

| First use of the rebuilt machine | Law                                                                                                                         | Exception for private use                      |
|----------------------------------|-----------------------------------------------------------------------------------------------------------------------------|------------------------------------------------|
| Before                           | Directive 2006/42/EC, when the rebuild is so extensive that the machine counts as new. No precise limit (guide, §72, p. 62) | None found. Own use counts (guide, §80, p. 66) |
| From that date                   | The Regulation                                                                                                              | Art. 18                                        |

The obligations start at first use for the intended purpose. Testing during construction does not
count as that (guide, §73, p. 63). So do not use the machine for work before 20 January 2027.

## Paid work

Part of the Arbobesluit also applies to a self-employed person without staff (art. 9.5(1)(f)),
with or without CE marking:

- moving parts that are dangerous have guards or protective devices that prevent the danger as far as
  possible (art. 7.7(1));
- an emergency stop is fitted where the hazards and the stopping time require one (art. 7.16).

An employer must also meet the other rules, such as those for a safe control system (art. 7.13).

**CE marking without an inspection body.** A metalworking milling machine is not in the list of
Annex I (from p. 40). The manufacturer then uses module A (art. 25(4), p. 28; Annex VI, p. 88):
assess the machine, compile the technical file, sign the declaration of conformity and affix the CE
marking. The manufacturer is fully responsible, and keeps the file for at least 10 years.

**Guard switches.** The CE route covers the whole of Annex III. Moving parts that remain a risk need
guards or protective devices (1.3.7, p. 53). A movable guard with interlock must prevent the start
while open, and stop the machine when it opens (1.4.2.2, p. 55).

**A turning spindle with a guard open is not always forbidden**, for example with an edge finder. The
selector for the mode must be lockable in each position, and with a guard open it must do all of this
at once (1.2.5, p. 51):

- disable all other modes, except the emergency stop;
- allow dangerous movements only while the operator holds a control;
- allow them only at reduced risk, and prevent hazards from linked sequences;
- prevent a sensor from starting a dangerous movement.

If that is not possible, other protective measures must make the working area safe. The Regulation
gives no speed limits.

## Selling the machine later

- "Making available on the market" requires a commercial activity (art. 3, p. 14). A single private
  sale falls outside it, in our reading. A sale through a business probably does not.
- The Regulation does not say what happens to the exception for own use after a sale.
- A rebuild with the aim of selling is not for own use, so the exception does not apply.
- A buyer with staff must meet the Arbobesluit. A technical file makes that easier to show.

## Technical file: what to prepare now

Annex IV, part A (p. 83) lists the contents. These can grow with the design:

| Part                                                           | Where it comes from                                       |
|----------------------------------------------------------------|-----------------------------------------------------------|
| Description of the machine and its intended use                | Still to be written                                       |
| Risk assessment, with the requirements of Annex III that apply | Still to be written, for the old parts too                |
| Drawings and schematics, with explanation                      | Schematic export, `electrical/changes.md`, ADRs           |
| Standards applied, and which parts of them                     | Findings and ADRs                                         |
| Calculations and test results                                  | Findings, and the measurement plan for the first power-up |
| Declarations of conformity of built-in parts                   | `suppliers.documents`                                     |
| Instructions for use, in Dutch (decree, art. 4(3), p. 2)       | Still to be written                                       |

Start with the risk assessment: it decides which protective measures are needed.

## Unknown

- Whether occasional paid work ends the exception for the whole machine, and what applies when private
  use changes to professional use later. The Labour Inspectorate can be asked.
- How the Commission explains "substantial modification" under the Regulation. Its guide to the
  Regulation is [expected in 2027](https://single-market-economy.ec.europa.eu/sectors/mechanical-engineering/machinery_en).
- Which harmonised standards for milling machines count under the Regulation, and the speed limits
  that ISO 16090-1 (milling machines) sets with a guard open. Only its free preview was read.
- Liability under civil law after an accident or a sale. This was not investigated.
