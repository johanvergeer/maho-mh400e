# Changes to the schematic

The SolidWorks Electrical export `2025-12-29_1526` (`exports.schematic` in
[`data/index.toml`](../data/index.toml)) is frozen until there is a licence again. This file lists
where the real design differs from it. Read both: where they disagree, this file wins.

- **Design**: the design itself changes, so parts or wiring change too.
- **Label**: only a name, description or number is wrong.

Both are grouped by subject. A change keeps its number, and a new one gets the next free number.

Once a change is in the schematic, name the export that contains it under the entry.

## Design

### Spindle and tool clamp

#### C1: One contactor for the spindle brake, not two

Sheet 07. The coil is drawn as `=F1+L1-K2` (column 7) and the contacts that switch the brake as
`=F1+L1-K3` (column 9). They are the same contactor, `-K2`. `-K3` disappears. `-K2` becomes a
control relay `CAD32BL` (C46). Of the four `LP1K0601BD` in the bill of materials one is left after
C28: `=F6+L1-K1`.

#### C2: The VFD and the safety relay control the spindle brake

Sheets 07 and 22 ([ADR-0013](docs/adr/0013-spindle-brake-closes-at-once.md)). As drawn, LinuxCNC
controls `-K2` through output O2 of the `EL2002` (`DO_SPINDL_BREAK`).

- The coil of `-K2` gets its 24 V from the wire that also feeds the `EL9100`, behind contact 13/14
  of the safety relay (C27, C38), and then through contact `RA`-`RC` of `RY1` on the VFD.
  `Pr.02-13` becomes 1.
- Output O2 becomes spare.
- One normally closed contact of `-K2` goes to a new input, so that LinuxCNC sees whether the
  brake is released. LinuxCNC checks before each start that it is not, because a welded `-K2` always
  reports "released". Part of [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

#### C46: The spindle brake is also switched on the DC side

Sheet 07. As drawn, `-K2` only switches the 110 V AC before rectifier `=F1+L3-E1`, as the original
did. The brake then closes about 0.5 s later, and the manufacturer does not allow that for
emergency braking ([finding](docs/findings/spindle-brake-control.md#the-brake)).

- Two contacts of `-K2` stay in the 110 V AC, to terminals 2 and 3 of the rectifier.
- The third one switches the DC. It goes on terminals 5 and 6, in the place of the link "BRIDGE".
  Remove that link. The wires from the rectifier to the brake stay as they are.
- `-K2` becomes a control relay `CAD32BL`. For the `LP1K0601BD` there is no rating for DC.
- No separate spark suppressor: the rectifier has one inside, on terminals 5 and 6.

This takes two more wires to the motor (C22), and two terminals on `-X410`.

#### C18: Interlock between spindle and tool clamp

Sheets 07, 08 and 22. Not in the schematic. As drawn, only software prevents a tool from being
released while the spindle turns
([ADR-0014](docs/adr/0014-tool-clamp-interlock-by-time-and-sto.md)).

- **Pump:** a time relay with a delay on switching on. The other normally closed contact of `-K2`
  feeds it from the 24 V that stays on in an emergency stop, so it counts while the brake is
  closed. Its contact goes between output O1 of the `EL2002` and coil `=F3+L1-K1`. A second
  contact goes to a new input.
- **Spindle:** two normally closed contacts on `=F3+L1-K1`, one between block `-X1` and `S1` of
  the VFD, and one between block `-X2` and `S2`. The servo drives are not affected.

The types are part of [#25](https://github.com/johanvergeer/maho-mh400e/issues/25), the input of
[#24](https://github.com/johanvergeer/maho-mh400e/issues/24). Whether a second time relay or a
safety module is needed is part of [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

#### C22: Shielded cable for the spindle motor, and a separate one for its brake

Sheets 07 and 47. Cable `W1` has no type yet, and carries both the motor and the 110 V supply of the
brake.

- `W1` becomes a shielded motor cable with its own PE conductor, with the shield grounded at both
  ends and at most 20 m long. The output of the VFD causes interference, which can disturb the
  encoders and EtherCAT. The manual asks for shielded wire or conduit (`Manual_MS300.pdf` in
  `suppliers.documents`, PDF 41, printed 32), and rates the drive for EMC class C2 up to 20 m (PDF
  104, printed 95).
- The brake gets a cable of its own. In `W1` its wires (`W1\4` and `W1\5`) run next to the motor
  wires, and can carry the interference into the cabinet. It needs four wires and PE (C46).

Type and cross-section of both cables are open.

### Axes

#### C3: Brake resistor for the vertical axis

Sheet 15. The drive `=F7=F2+L1-G1` is wired to a brake resistor `=F7=F2+L1-R1`, but no type has been
selected, so it is missing from the bill of materials. It goes in the transformer compartment, so its
location becomes `+L1+L2`.

Which resistor is open: [#3](https://github.com/johanvergeer/maho-mh400e/issues/3). It needs its own
thermal overload relay, as in C40.

#### C25: The safety relay stops the vertical axis with a delay, and can apply its brake

Sheets 11, 15 and 22. In an emergency stop the motor stops this axis first, and the torque goes away
after that ([ADR-0011](docs/adr/0011-controlled-stop-for-the-vertical-axis.md)). As drawn, STO acts
at once, and one stuck contact keeps the brake released.

- Both STO channels of drive `=F7=F2+L1-G1` come from delayed contacts of the safety relay, no
  longer from blocks `-X1` and `-X2`.
- A third contact with the same delay goes in the +24 V wire of the brake itself, between
  `=F6+L1-G2` and `-X450`. In the wire of the coil it would not help when the contact of `-K1`
  sticks.
- The relay on sheet 22 has two delayed contacts, so it does not fit. Which one replaces it is open:
  [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

When the cost gets out of hand, the fallback is STO and brake at once. The relay on sheet 22 is then
enough: STO keeps its contacts, and one delayed contact goes in the wire of the brake.

#### C28: A small relay switches the brake of the vertical axis

Sheet 15. Contactor `=F7=F2+L1-K1` (`LP1K0601BD`) becomes relay `RSB1A120BDPV`, because the drive
cannot switch the coil of the contactor
([finding](docs/findings/stopping-the-axes.md#control-of-the-brake)).

- Its contact goes in the 0 V wire of the brake, and the contact of the safety relay in the +24 V
  wire (C25). Each of them can apply the brake by itself, also when one wire of the brake has a
  short circuit to 24 V or 0 V.
- Module `=F7=F2+L1-V1` disappears: the relay has its own protection. Check the polarity of its coil
  before connecting it.
- The coil of the brake itself has no suppression in the schematic. That is part of
  [#27](https://github.com/johanvergeer/maho-mh400e/issues/27), because a plain diode makes the
  brake slower.

#### C29: LinuxCNC can apply the brake of the vertical axis, and sees its supply

Sheets 11 and 15. Not in the schematic.

- **One output** feeds the coil of `-K1`, instead of `=F6+L1-Q2`. The brake then releases only when
  the drive and LinuxCNC both ask for it. LinuxCNC can apply it, for the brake test, but never
  release it alone. This output stays on in an emergency stop, so its module goes before the
  `EL9100` (C27).
- **Two inputs**, on both brake terminals of `-X450`. With the brake released the first must be 24 V
  and the second 0 V. One input is not enough: it sees only one of the two contacts. They also show
  a stuck contact and a broken wire to the brake.
- For these inputs the 0 V of `=F6+L1-G2` is connected to that of `=F6+L1-G1`: C43.

The modules are part of [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

#### C42: Pins of `CN1` on the servo drives

Sheets 13, 15 and 17. The sheets use the pins of the `-L` model, but our drives are the `-E` model
([finding](docs/findings/voltage-separation.md#the-wrong-pins-on-cn1)). **Do not wire `CN1` as drawn:
24 V then reaches the wrong pins, which probably destroys the drive.**

| Signal                                             | Drawn       | Becomes                          |
|----------------------------------------------------|-------------|----------------------------------|
| `COM+`, to 0 V                                     | 11          | 5                                |
| `DI2`, limit switch                                | 10          | 7                                |
| Brake relay `=F7=F2+L1-K1`, only the vertical axis | `DO3`, 3, 2 | `DO2`, 17 for `+` and 18 for `-` |
| `GND`, not connected                               | 19          | 10, not connected                |

`DO2` needs the setting `P2.019` = `0x0108`. Set and measure it before the relay is connected (T95).

#### C13: Limit switch override selectors on the door

Sheets 14, 16 and 18. The selectors `=F7=F1-S2`, `=F7=F2-S2` and `=F7=F3-S2` (`XB5AD25`) move from
inside the cabinet to the door, so their location becomes `+L1+L3`. Inside the cabinet, someone would
have to open the door next to live drives to use them.

Each selector has four connections to terminal strip `-X211`, so twelve wires go to the door. There
is no cable for them in the cable list yet. The selectors stay in position, so the control must show
clearly when an override is on.

What the control allows while an override is on is open:
[#8](https://github.com/johanvergeer/maho-mh400e/issues/8).

### Safety circuit

#### C19: Reset button with a light

Sheet 22. Reset button `-S3` gets a built-in light that shows that the drives are released. The safety
relay switches it, not LinuxCNC. The button stays a physical button: a key on the keyboard would make
the PC part of the safety circuit. The type is open:
[#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

#### C20: Terminals for guard switches, setting mode and a second emergency stop

Sheet 22. Add terminals in the safety circuit for the guard switches, the key switch for the setting
mode, and the emergency stop and enabling switch of a hand control unit. Labelled jumpers close the
stop circuits until the parts are fitted. The enabling switch gets no jumper: without it, moving with
a guard open is not released. See [ADR-0008](docs/adr/0008-guard-switches-later.md).

#### C26: Two test buttons for the STO channels

Sheet 22. Add a push button with a normally closed contact in channel A, between contact `-S1:24`
and distribution block `-X1`, and one in channel B, between contact `-S1:34` and block `-X2`. Each
button interrupts one channel of all drives and the VFD at once. It cannot bridge a channel. The STO
wires of the vertical axis no longer pass these blocks (C25), so each button needs a second contact
for them.

An emergency stop opens both channels at once, so it does not prove that each one works alone. The
drives and the VFD do report a channel that stays at 24 V
([finding](docs/findings/safety-relay-feedback-loop.md)). The buttons make the
[test every 3 months](commissioning.md#every-3-months) possible without touching the wiring.
They go inside the cabinet if everything there is safe to touch while it is live, and otherwise
behind a lockable cover on the door. Type and place are part of
[#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

#### C47: A bridge on `Y1`/`Y2` instead of the feedback loop

Sheet 22. The loop through the three servo drives and the VFD, wires `SR24-001` to `SR24-005`,
disappears. A wire bridge connects `Y1` to `Y2` on `=F36+L1-S1`: without it the relay never switches
on. Pins 7 and 8 of `CN10` on the drives stay empty, and the contact drawn for the VFD does not exist
([ADR-0015](docs/adr/0015-no-feedback-loop-on-the-safety-relay.md)).

When [#21](https://github.com/johanvergeer/maho-mh400e/issues/21) chooses a relay with a contact
extension, the contacts of that extension go here instead of the bridge.

#### C27: Which modules lose their 24 V in an emergency stop

Sheets 07, 14, 16, 18 and 22. The modules behind the `EL9100` lose their 24 V in an emergency stop.
The schematic does not show which those are. They must match the
[list of what an emergency stop switches off](hazards.md#what-an-emergency-stop-switches-off):

- **Behind the `EL9100`:** the outputs of the hydraulic pump, the lubrication pump and the gearbox
  motors.
- **Before it:** all inputs, including `ESTOP_ACTIVE`, and the outputs of the contactors for the
  mains of the drives (`EL2004`, `=F7-N1-N6`), the VFD (`=F1+L1-K1`) and the control transformer.
  Also the output for the brake of the vertical axis (C29): the brake must not close while the motor
  still stops the axis.
- **Conflict on sheet 07:** the spindle brake and the mains contactor of the VFD are on the same
  `EL2002`. The mains stays on, but the brake has to engage. C2 solves this: the brake no longer
  runs through this module.

The order of all modules is part of [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

### Supply and cooling

#### C35: Main switch on the wall

Sheet 06. Not in the schematic. The main switch is an ABB `BW425TPSN` of 25 A, between the CEE plug
and the cabinet. It is there already. It switches L1, L2, L3 and N, and PE runs through on its own
terminal. It can be padlocked in the off position
(`1SCC340015C0201_enclosed_switches_catalog_en.pdf` in `suppliers.documents`, PDF 5 and 21).

It is on the wall because the cabinet is not always within reach, so the cabinet can be opened while
it is live. The maintainer accepts that ([H8](hazards.md#hazards)) on three conditions:

- the door opens only with a key or a tool;
- a label on the door says: switch off, padlock, and wait until the drives are discharged;
- parts that are live with the door open are covered against touch.

#### C11: Protective earth of the heat exchanger

Sheet 21. The heat exchanger `=F26+L1+L3-M1` has a protective earth, but its `PE` terminal is drawn
unconnected and cable `W20` is listed without a PE conductor (2x0.75 mm²). `W20` becomes a cable
with a PE conductor, through a PE terminal on `-X440` to the earth bar (C30).

#### C30: One earth bar instead of block `-X5`

Sheet 06. Distribution block `=F0+L1-X5` (`PTFIX 12X4 GN`) disappears. A copper earth bar on the
mounting plate replaces it, with one screw per wire: about 28 now, plus spare ones for C21. The PE
of the supply goes from `-X001` to this bar. Every earth symbol in the schematic means a wire of
its own to the bar, and no part gets its earth through another part
([ADR-0012](docs/adr/0012-one-earth-bar-and-earthed-secondary-circuits.md)).

The type of the bar is part of [#26](https://github.com/johanvergeer/maho-mh400e/issues/26).

#### C31: Protective earth of the servo drives and their filters

Sheets 13, 15 and 17, and the wire list. As drawn, each drive gets its earth through its filter.

- Each drive gets two wires of 4 mm² to the bar: one on each of its two earth screws. The PE of the
  motor cable shares the second screw. This deviates from Delta, which asks for one wire of 10 mm²
  ([ADR-0012](docs/adr/0012-one-earth-bar-and-earthed-secondary-circuits.md)).
- Each filter gets its own wire of 4 mm² to the bar.
- The wire list ends the PE of `=F7=F1+L1-G1` on `CN1 (I/O)` and that of `=F7=F2+L1-G1` on
  `CN2 (Encoder)`. Both must end on the earth screws. Do not wire them from the list.

#### C32: Protective earth of the other parts

Each of these gets a wire of its own to the bar, or a PE terminal that does:

| Sheet     | Part                                                                                 | PE                                                              |
|-----------|--------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| 07        | VFD `=F1+L1-J1`                                                                      | 4 mm²                                                           |
| 07        | Brake resistor `=F1+L1+L2-R1`                                                        | 4 mm²                                                           |
| 15        | Brake resistor `=F7=F2+L1-R1`                                                        | 2.5 mm², or as thick as its wires                               |
| 08        | Hydraulic pump, terminal `-X420-4`                                                   | 2.5 mm², and the PE wire in `W2`                                |
| 09        | Lubrication pump, new PE terminal on `-X430`                                         | 2.5 mm², and the PE wire in `W3`                                |
| 10        | Transformer `=F6+L1+L2-T1`, both `GND` terminals                                     | 2.5 mm² each                                                    |
| 11        | 24 V supplies `=F6+L1-G1` and `-G2`                                                  | 2.5 mm² each                                                    |
| Not drawn | Mounting plate, cabinet, door, transformer compartment, control panel, machine frame | At least 2.5 mm² in a duct, 4 mm² outside; flexible to the door |

The metal parts keep their earth bolts, with bare metal under the lug, and their original wires when
these are undamaged. The gearbox motors run on 24 V and get no wire of their own.

#### C36: The mains only on `U`, `V` and `W` of the control transformer

Sheet 10. The wires to terminals `1`, `2` and `3` of `=F6+L1+L2-T1` disappear. As drawn, they
short-circuit part of the winding ([finding](docs/findings/circuit-protection.md#the-control-transformer)).

Cover terminals `1` to `3` and the ±5% terminals: they are not used, but are live.

#### C37: Settings of the breakers

| Sheet      | Breaker                                       | Setting                      |
|------------|-----------------------------------------------|------------------------------|
| 07         | VFD, in `=F1+L1-K1`                           | 10 A, instead of 12 A        |
| 10         | Control transformer, `=F6+L1-Q1`              | 6 A, no setting on the sheet |
| 13, 15, 17 | Servo drives, `-Q1` of `=F7=F1`, `=F2`, `=F3` | 10 A, instead of 12 A        |

The types stay the same ([finding](docs/findings/circuit-protection.md)).

#### C38: Outputs of the 24 V protection `=F6+L1-Q2`

Sheets 11, 13, 15, 17 and 22. The outputs get this order and these settings:

| Output | Feeds                                                                             | Setting |
|--------|-----------------------------------------------------------------------------------|---------|
| 1      | Safety relay                                                                      | 0.5 A   |
| 2, 3   | STO channel A and channel B                                                       | 0.5 A   |
| 4      | Limit switches of all three axes. As drawn, each axis has its own output          | 0.5 A   |
| 5      | EtherCAT coupler, field side (C17)                                                | 2 A     |
| 6      | Spare, for example for the machine light (C21)                                    | 0.5 A   |
| 7      | Contact 13/14 of the safety relay, and then the `EL9100` (C27). Free through C29  | 4 A     |
| 8      | EtherCAT coupler, electronics (C17)                                               | 2 A     |

- **Output 7:** as drawn, the contact is fed straight from `=F6+L1-G1`, and a short circuit can weld
  it ([finding](docs/findings/circuit-protection.md#24-v-with-the-protection-at-the-end)). Protection `=F0+L1-X130`
  (`PTCB E1 24DC/4A NO`) disappears.
- **Output 4:** when it fails, all axes see a limit switch, and stop.
- The 2 A is provisional: [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

#### C39: Protection of the brake of the vertical axis at the supply

Sheets 11 and 15. The `PTCB E1 24DC/4A NO` moves from `-X450` to directly behind `=F6+L1-G2`, before
the contact of the safety relay (C25). As drawn, the wires and that contact have no protection.
`-X450` becomes an ordinary terminal. When the protection trips, the brake closes.

#### C40: Thermal overload relay for the brake resistor of the VFD

Sheet 07. Not in the schematic. A thermal overload relay in the circuit of `=F1+L1+L2-R1`, set to
about 2.2 A. Its contact goes in the wire of the coil of `=F1+L1-K1`, so it switches off the mains of
the VFD also without LinuxCNC. Without it, a fault in the VFD can set the resistor on fire
([finding](docs/findings/circuit-protection.md#the-brake-resistor-of-the-vfd)).

The type is part of [#25](https://github.com/johanvergeer/maho-mh400e/issues/25). The brake resistor of the vertical axis (C3) needs the same.

#### C41: LinuxCNC sees the 110 V and a tripped 24 V output

- **Sheet 10:** a relay with a 110 V AC coil on blocks `=F6+L1-X1` and `-X2`, so behind `-F1`. Its
  contact takes the place of contact 13/14 of `=F6+L1-K1` on input `I1`. Without 110 V LinuxCNC stops
  the spindle, because its brake then closes. The type is part of [#25](https://github.com/johanvergeer/maho-mh400e/issues/25).
- **Sheet 11:** signal contact 13/14 of `=F6+L1-Q2` goes to a new input, part of [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

#### C33: One side of the 110 V linked to earth

Sheet 10. Not in the schematic. Link block `=F6+L1-X1`, the side of transformer terminals 11 and
13, to the earth bar with a labelled link that can be opened for measuring. An earth fault in the
other wire then switches off `=F6+L1-F1`. Block `-X1` comes before the contactors, so the link
always works. The original had this link too
([finding](docs/findings/protective-earthing.md#earth-links)).

Cover the unused terminals 4 to 10 of the transformer: they are live. C36 covers the other side.

#### C34: 0 V of the 24 V linked to earth

Sheet 11. Not in the schematic. Link block `=F6+L1-X3` to the earth bar with a labelled link that
can be opened for measuring, and nowhere else. The 0 V of `=F6+L1-G2` gets its earth through the wire
of C43, and has no link of its own.

#### C43: One 0 V for both 24 V supplies

Sheet 11. Not in the schematic. A wire of 1.5 mm² runs from `-` of `=F6+L1-G2` to block
`=F6+L1-X3`, so that LinuxCNC can measure the brake (C29). The +24 V of the two supplies are never
connected ([finding](docs/findings/voltage-separation.md#the-0-v-of-the-two-24-v-supplies)).

#### C17: 24 V supply for the EtherCAT coupler

The coupler `=F16+L1-N1` (`EK1100`) is in the bill of materials and the cabinet layout, but on no
schematic sheet and in no wire. Without 24 V no Beckhoff module works. Feed it from `=F6+L1-Q2`, and
not through the safety relay, so that it stays on in an emergency stop: its electronics from output
8, and its field side from output 5 (C38). A short circuit in one sensor wire then does not take down
all of EtherCAT.

#### C23: Two thermostats in the cabinet

Sheet 21. The heat exchanger runs all the time, and nothing notices when it fails.

- The first thermostat switches the heat exchanger directly, not through LinuxCNC, so that the cabinet
  is also cooled while the PC is off. Place it high in the cabinet, near the opening where the heat
  exchanger takes in the warm air, and not in the stream of cooled air.
- The second reacts at a higher temperature and only warns, through a new input. It opens when it is
  too hot, so that a broken wire also warns. Place it beside the drives, at the hottest one. It must
  not share a part with the first, or a defect would stay hidden.

Neither may touch a hot part, such as a brake resistor. These places follow from what the parts do:
no source prescribes them. Delta advises to stay below 45 °C for long use, and allows 55 °C at most
beneath and beside the drive (`Manual_ASDA-B3.pdf` in `suppliers.documents`, PDF 46, printed 2-3).

Types and temperatures are open and follow from the heat calculation. The input is part of
[#24](https://github.com/johanvergeer/maho-mh400e/issues/24). See
[the finding](docs/findings/philips-432-monitoring.md).

### Lubrication

#### C14: Separate strip for the lubrication signals

Sheets 09 and 31. Terminal strip `=F4+L1-X430` carries both the 110 V supply of the lubrication pump
and its 24 V signals. The signals move to a new strip `-X220`, next to the other 24 V signals.

| Now       | Wire       | Function                    | Becomes   |
|-----------|------------|-----------------------------|-----------|
| `-X430-1` | `P110-004` | 110 V                       | unchanged |
| `-X430-2` | `N110-004` | 110 V neutral               | unchanged |
| `-X430-3` | `U24-010`  | Lubrication pressure        | `-X220-1` |
| `-X430-4` | `U24-012`  | Lubrication reservoir level | `-X220-2` |
| `-X430-5` | `U24-011`  | 24 V supply of the signals  | `-X220-3` |

Cable `W3` stays. It is the original one, and it carried 110 V and 24 V then too. Its insulation is
measured first (T94), and it is replaced when that fails
([finding](docs/findings/voltage-separation.md#different-voltages-in-one-cable-or-strip)).

### Later phase

#### C21: Room for parts of a later phase

Not in the schematic. Reserve terminals, cabinet space and I/O, and fit the parts later:

| Part                                | Reserve                                                                  |
|-------------------------------------|--------------------------------------------------------------------------|
| Coolant pump (M8)                   | Output, contactor, motor protection, its share of the B16                |
| Valve of a mist unit (M7)           | 24 V output that drops in an emergency stop, for a normally closed valve |
| Buttons for pump and mist           | Two inputs, and two outputs for their lights                             |
| LED machine light, 24 V DC          | Protected supply that stays on in an emergency stop                      |
| Hand control unit                   | Cable entry, 8 inputs, module for the handwheel                          |
| Tool setter, to measure tool length | 2 inputs, 24 V and a cable entry                                         |
| Pulse sensor on the spindle motor   | Input `MI7` of the VFD and a cable entry                                 |

Choose a hand control unit with an emergency stop and an enabling switch, a control that the operator
holds down to allow movement. With a guard open, letting go must stop the spindle and the axes
([finding](docs/findings/legal-requirements.md)). Both must be wired to the safety circuit: a signal
that only reaches LinuxCNC, for example over USB, does not count
([ADR-0005](docs/adr/0005-hardwired-personal-safety.md)). The type and the wiring are
part of [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

The tool setter is a switch on the table that the tool touches with the spindle stopped. LinuxCNC
then reads the position of the vertical axis, so nobody holds a piece of paper under the tool. The
second input is for a contact that warns when the switch is pressed in too far, if the chosen type has
one.

The pulse sensor is optional: it measures the real motor speed, which the VFD cannot do while the
spindle coasts ([ADR-0009](docs/adr/0009-spindle-with-vfd.md)). The maintainer decides when the motor
is connected, so the tool clamp interlock (C18) must work without it.

Which modules this takes is open: [#24](https://github.com/johanvergeer/maho-mh400e/issues/24).

## Label

### Names, numbers and wire colors

#### C4: Swap the axis names Y and Z

All sheets. The schematic appears to use the names of the original Maho documentation: the motor
with the brake is on `=F7=F2`, "Y-axis". In this project the vertical axis is Z. This affects sheet
titles, functions, locations `+L5` and `+L6`, signals, cables, terminal strips and HAL pins.

Until then, check at the machine which axis a drive, cable or limit switch belongs to before
connecting it.

#### C5: `CN1_COM` signals of two drives

Sheets 15 and 17. `=F7=F2` (Y-axis) carries `Z_AXIS_CN1_COM`, and `=F7=F3` (Z-axis) carries
`Y_AXIS_CN1_COM`. These two already match the new axis names. Leave them as they are when you do C4.

#### C6: Control transformer signals

Sheet 10. The names of the input and the output are swapped, and one has a typo.

| Now           | Terminal       | HAL pin                      | Should be     |
|---------------|----------------|------------------------------|---------------|
| `DO_TRF_CRTL` | EL1002, input  | `control-trafo.power-ok`     | `DI_TRF_CTRL` |
| `DI_TRF_CTRL` | EL2002, output | `control-trafo.power-enable` | `DO_TRF_CTRL` |

#### C7: "Break" instead of "brake"

Sheet 07. `DO_SPINDL_BREAK` becomes `DO_SPINDL_BRAKE`, and the HAL pin `spindle.break-release`
becomes `spindle.brake-release`.

#### C12: Supply wires of the heat exchanger

Sheet 21. The heat exchanger runs on 220 V, and is fed from L3 and N. Wires `P110-001` and
`P110-009` are named and colored as 110 V. They are mains phase L3: name them as `L3` wires and make
them black, as in [ADR-0004](docs/adr/0004-wire-colors-as-in-the-schematic.md).

Source for the voltage: the nameplate, `heat_exchanger/20261223_164717.jpg` in `photos.machine`.

#### C15: Signal wires named as 0 V

These wires are named and colored as 0 V (`DBWH`), but carry 24 V when a contact closes:

| Sheet | Wires                | From                                                                   |
|-------|----------------------|------------------------------------------------------------------------|
| 08    | `U0-003`, `U0-004`   | Contacts of the hydraulic pump, to the `EL1002`                        |
| 10    | `U0-007`             | Relay of C41, drawn as contact `-K1:13`, to input `I1` of the `EL1002` |
| 20    | `U0-019` to `U0-033` | The gearbox switches, to the `EL1809`                                  |

Give each a free `U24` number and the color of the other 24 V wires, dark blue (`DB`).

Do not connect them to 0 V by their name: a closing contact would then short-circuit the 24 V.

#### C44: Wires of the gearbox motors and the spindle brake

- **Sheet 19:** `P0-002`, `P0-003` and `P0-004` are named and colored as 0 V, but carry 24 V when the
  motor turns the other way. Give each a free `P24` number and the color dark blue (`DB`). Do not
  connect them to 0 V.
- **Sheet 07, column 10:** `N110-001` is the DC wire from rectifier `=F1+L3-E1` to the coil of the
  spindle brake, not the return of the 110 V. Give it a name of its own, and do not connect it to the
  other `N110` wires.

#### C45: Labels and colors of the distribution blocks

Sheets 06, 10, 11 and 22. `-X1`, `-X2` and `-X3` each occur in more than one function: `-X3` is L3 on
sheet 06 and 0 V DC on sheet 11
([finding](docs/findings/voltage-separation.md#blocks-that-look-alike)).

- The label on each block has the full name and the voltage, such as `=F6-X3 / 0 V DC`.
- `=F0+L1-X4`, the N, becomes `PTFIX 12X4 BU`. The parts list has it in brown, like L2.
- `=F6+L1-X3`, the 0 V, gets another color than the blue of the N. Blue/white matches its wires. The
  type is part of [#26](https://github.com/johanvergeer/maho-mh400e/issues/26).

#### C16: Location of the X-axis limit switch

Sheet 14, column 2. Limit switch `=F7=F1+L4-S1` is drawn in a frame with location `+L5`. The frame
must say `+L4`, the X-axis: the switch itself is named that way, and its cable `W10` runs to `+L4`.

### Lists and layout

#### C8: Cable list

- `W9` and `W10` (to `+L4`, X-axis) and `W17` and `W18` (to `+L6`, Z-axis) are all described as
  "Limit switch Y-axis".
- The brake cable is listed twice, and neither runs from the cabinet to the motor with the brake:
  `W13` runs from `+L1` to `+L1`, `W29` from `+L4` to `+L4`.
- Some cables look like leftovers, because the same connection is listed again: `W7` and `W26`,
  `W8` and `W27`, `W15` and `W23`, `W16` and `W24`.

#### C9: Part numbers

| Now              | Should be        |
|------------------|------------------|
| `NF-10-IPH-DLC`  | `NF-10-1PH-DLC`  |
| `ES-B3-01-050+A` | `ES-B3-01-050-A` |
| `ES-B3-01-030+A` | `ES-B3-01-030-A` |

The number of spindle motor `=F1+L3-M1` must be `UD 1609/1854124-001-003`, not
`UD 1609/1954124-001-003`. Source: the nameplate, `spindlemotor/20250315_150102.jpg` in
`photos.machine`.

#### C10: Ignore the cabinet layout

Sheet 23. The layout is an abandoned draft. Do not take positions, dimensions or parts from it.

#### C24: STO wires of one drive in the wire list

Wire list, sheets 36 and 37. The wires `STO-A-006`, `STO-A-RT-005`, `STO-B-006` and `STO-B-RT-005` of
drive `=F7=F3+L1-G1` end at `CN2 (Encoder)`, pins 3 to 6. They must end at `CN10 (STO)`, pins 3 to 6,
as sheet 17 draws them and as on the other two drives.

Do not wire this drive from the wire list: 24 V would go to the encoder connector, and STO would not
work on this axis.

`STO-A-RT-005` and `STO-B-RT-005` are also used for drive `=F7=F2`. Give the wires of `=F7=F3` the free
number `006`, so that each wire has its own number.
