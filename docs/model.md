# Scheduling design

The core is a pure function of local minute t, plan configuration and the
simulated reservoir status. For a daily window beginning at s and lasting d
minutes, it is active iff (t-s) mod 1440 < d. A pulsed output additionally
requires ((t-s) mod 1440) mod period < on_duration. The daily origin is preserved
when the window crosses midnight.

A plan evaluates the independent outputs and applies a simulated low-reservoir
pump interlock. It can be inspected one minute at a time, reduced to state
transitions, or summarized. Energy is constant-rated-power arithmetic, not a
measurement. Include auxiliary losses separately.

## Example validation

The example specifies a 12-hour light window, 20 minutes of fan in each
hour of that window, and 10 pump minutes per hour across a full day.
Expected active minutes: light 720, fan 240, pump 240. If the simulated
reservoir is low throughout, the predicted pump active minutes are zero.

## Future hardware integration

An actual controller needs explicitly measured equipment ratings and cycles,
a time source robust to resets, hardware safety behavior, fault detection,
independent verification of pump and relay operation, plus physical testing.
Do not treat a simulated boolean as evidence that fluid is flowing.
