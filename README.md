# HydroCycle

**Experiment with irrigation, lighting and ventilation schedules before deploying a garden controller.**

HydroCycle is a dependency-free, deterministic offline scheduler. Model
independent timed outputs, midnight-spanning windows, low-reservoir policy,
daily duty cycles and energy estimates, and export transitions to CSV.

![Illustrative light, pump and fan schedule](docs/schedule.png)

## Origin

The physical inspiration is a vertical PVC-column hydroponic garden built by
Felipe and a classmate. The build had a wooden frame, reservoir, grow lights,
fan, circulating pump, Arduino and custom printed plant holders. The original
controller used timed circulation and lighting, plus a floating water-level
indicator. A later home aquaponics experiment circulated water but had leaks
and noise and was stopped before sustained plant growth.

HydroCycle is a new AI-assisted software model of the scheduling problem, not
the recovered Arduino firmware. No actual duty-cycle settings, plant outcomes
or electrical measurements are assumed. The low-reservoir input is a new,
simulated fail-off policy, not a claim about the original hardware automation.



<img src="docs/photos/garden.png" alt="The collaborative vertical hydroponic garden." width="360">

*The collaborative vertical hydroponic garden.* [More original photos](docs/photos/).

## Quick start

Python 3.10 or newer; no third-party runtime dependencies.

```bash
python -m pip install .
python -m unittest discover -s tests -v
hydrocycle examples/vertical-garden.json summary --light-watts 40 --fan-watts 5 --pump-watts 8
hydrocycle examples/vertical-garden.json at 06:25
hydrocycle examples/vertical-garden.json transitions > schedule.csv
hydrocycle examples/vertical-garden.json --low-reservoir summary
```

The JSON sample is illustrative (not an agronomic recommendation or the
prototype's old settings). Watts must be measured or supplied by the user.

```python
from hydrocycle import Window, Cycle, Plan
plan = Plan(
    light=Window(start=360, duration=720),
    fan=Cycle(Window(360,720),on=20,period=60),
    pump=Cycle(Window(0,1440),on=10,period=60),
)
print(plan.daily_minutes())
print(plan.at(360, reservoir_ok=False))
```

The day is a repeating 1440-minute clock. Windows start inclusively and end
exclusively, can cross midnight, and may span a full day. Each pulse cycle is
anchored to its window start; a partial last cycle is truncated at the window
end. No daylight-saving or wall-clock sync behavior is modeled.

| Feature | Output |
|---|---|
| Independent schedules | Light, fan and pump booleans at each simulated minute |
| Reservoir policy | Simulated low-water signal disables pump only |
| Transition export | State changes and midnight row, ready to plot or inspect |
| Duty-cycle summary | Active minutes per output |
| Energy estimate | Rated/supplied watts × active hours ÷ 1000 |

[Design and commissioning considerations](docs/model.md)

## Status and limits

Local software tests cover time boundaries, overnight scheduling,
truncated pulses, energy, invalid configuration and low-reservoir simulation.
This is not a real-time hardware controller and does not drive relays or
implement sensor debouncing, dry-run protection, electrical isolation, fault
recovery, waterproofing or agricultural optimization. Treat any deployment
as a new hardware engineering project. Electricity around water requires
appropriate certified equipment and qualified setup.

Original group hardware is credited as collaborative; no team CAD or third-party
firmware is included. Code and new documentation: MIT; project photographs: CC BY 4.0.
See [CONTRIBUTING.md](CONTRIBUTING.md).
