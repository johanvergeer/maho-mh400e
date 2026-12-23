# Calculations

Servo motor sizing, timing belts and power use, in Kotlin notebooks. Imported from the former
`brainvault` repository.

- `servomotorCalculations.ipynb`: inertia, torque and radial shaft load per axis
- `powerCalculations.ipynb`: power use of the pumps, spindle brake, VFD and one servo drive

The units and formulas are in `libs/mechanics`. The notebooks load them from the local Maven
repository, so publish them first, and again after each change:

```bash
./gradlew :mechanics:publishToMavenLocal
```

Run the tests with `./gradlew check`.

The servo motor calculation is checked and leading. The notebooks use the original axis names: Y is
the vertical axis. `powerCalculations.ipynb` still uses older values than
`servomotorCalculations.ipynb`.
