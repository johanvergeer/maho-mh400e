# Electrical

The electrical design of the retrofit, with the control cabinet and safety.

## Language

**Cabinet**:
The original control cabinet of the machine, reused with its door. It does not include the
transformer compartment.
_Avoid_: Enclosure

**Transformer compartment**:
The space, separate from the cabinet, that holds the original transformer and the brake resistors.
_Avoid_: Trafo room, transformer room

**Tool clamp**:
The spring-loaded device in the spindle that holds the tool. Hydraulic pressure releases it.
_Avoid_: Tool clamper, drawbar

**Safety function**:
A function that protects people and that must work also when something fails, such as the emergency
stop.
_Avoid_: Safety feature

**Machine protection**:
A function that only prevents damage to the machine or the workpiece.
_Avoid_: Safety

**Performance level (PL)**:
How unlikely it is that a safety function fails when it is needed, from `a` (low) to `e` (high).

**STO**:
Safe Torque Off. Removes the torque of a motor. It does not brake, hold or isolate.
_Avoid_: Safe stop, power off

**EDM**:
External Device Monitoring. An output of a servo drive that closes only when both STO channels are off.
_Avoid_: STO output

**Feedback loop**:
The circuit through which a safety relay checks, before it switches on, that external contactors have
dropped out.
_Avoid_: Safety loop, reset circuit

**SS1**:
Safe Stop 1. The motor first brakes itself to a standstill, and then STO removes the torque.
_Avoid_: Soft stop, delayed STO

**Motor brake**:
The mechanical brake inside the motor of the vertical axis. It closes without power, and is for holding.
_Avoid_: Holding brake, Z brake

**Spindle brake**:
The mechanical brake inside the spindle motor. It closes without power, and may stop the spindle from
full speed.
_Avoid_: Motor brake, which is the one of the vertical axis

**Dynamic brake**:
Braking a servo motor by short-circuiting its windings. It has no effect at standstill.
_Avoid_: Motor brake, which is the mechanical brake

**Protective earth (PE)**:
The green/yellow conductor that connects metal parts to earth, so that a fault to such a part switches
off the supply instead of making it live.
_Avoid_: Ground, GND, mass

**Earth bar**:
The one place in the cabinet where all protective earth wires come together.
_Avoid_: Earth block, PE rail

**Earth link**:
The connection between one side of a low-voltage circuit and protective earth. It can be opened for
measuring.
_Avoid_: Earthing bridge, jumper

**Overload**:
Somewhat more current than a wire or part may carry, for a long time, without a fault in the wiring.
_Avoid_: Overcurrent, which also covers a short circuit

**Short circuit**:
A connection with almost no resistance between two points of different voltage, with a very high current.
_Avoid_: Overload

**Leakage current**:
Current that flows to earth in normal use, without a fault, for example through a mains filter.
_Avoid_: Fault current

**Enabling switch**:
A control that allows movement only while the operator holds it halfway.
_Avoid_: Dead man's switch

**Setting mode**:
The operating mode for setting up a workpiece with a guard open, with only slow movement by hand.
_Avoid_: Manual mode, override

**DGUV**:
Deutsche Gesetzliche Unfallversicherung, the umbrella organisation of the German statutory accident
insurers. Its information sheets are expert advice, not law.
_Avoid_: The standard, the DGUV norm
