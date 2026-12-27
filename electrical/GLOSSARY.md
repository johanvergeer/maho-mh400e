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

**Dynamic brake**:
Braking a servo motor by short-circuiting its windings. It has no effect at standstill.
_Avoid_: Motor brake, which is the mechanical brake

**Enabling switch**:
A control that allows movement only while the operator holds it halfway.
_Avoid_: Dead man's switch

**Setting mode**:
The operating mode for setting up a workpiece with a guard open, with only slow movement by hand.
_Avoid_: Manual mode, override
