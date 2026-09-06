# EtherCAT Motion Cell

A two-axis motion model with homing, following-error supervision and fault recovery.
The main question is whether a stopped sequence can restart without a deliberate reset
and a new home cycle. The regression exercises that behavior for network loss, encoder
failure, an emergency-stop input and loss of power.

The runnable version is Python. A Structured Text supervisor is included as a starting
point for TwinCAT integration; it has not been compiled or connected to EtherCAT hardware.

## Motion model

X travels 100 mm and Y travels 50 mm using the same 1 s cubic trajectory. Each axis has
a first-order response with a 20 ms time constant. The model trips at 8 mm following
error and accepts the endpoint when both axes are within 0.05 mm.

![Nominal position and following error](assets/trace.png)

The nominal run reaches READY with a peak following error of about 2.921 mm. That value
comes from the assumed plant response, not drive tuning. Sharing the trajectory and
response constant gives a 2:1 position relationship throughout the modeled move.

## Fault recovery

Each injected fault disables motion and invalidates home. Reset is accepted only with
enable, home and move released. The next sequence is re-enable, home, then move.
All four recovery runs finish at READY near the commanded endpoint.

On a fault, the model holds position immediately. A real axis may coast or require a
brake; stopping distance and load behavior need separate validation.

## Run

Python 3.10 or later, standard library only:

```sh
python -m unittest discover -s tests -v
python demo.py
```

The demo exports a nominal trace and four fault traces, each covering 4.5 s. Seven tests
check homing requirements, coordinated endpoints, fault inhibition, reset behavior,
following-error trips, repeatability and invalid parameters.

## Timing assumption

The task period is generated at 1 ms with a seeded ±10 µs perturbation. It is a repeatable
test stimulus, not measured EtherCAT jitter. Distributed-clock synchronization and FSoE
are outside the Python model. The [design notes](docs/DESIGN.md) describe what to capture
when an actual TwinCAT runtime and drives are available.

## Source and integration

- [Motion model](model.py) and [regression tests](tests/test_model.py)
- [ST supervisor draft](plc/FB_MotionSupervisor.st) and [I/O list](data/io.csv)
- [Proposed topology](assets/architecture.svg)
- [Test status](docs/EVIDENCE.md) and [commissioning plan](docs/COMMISSIONING.md)

The ST draft expects a motion adapter to supply both-axis Done/Error feedback. NC axis
configuration, command timeouts, coordinated-motion integration and TwinSAFE logic remain
open. See the [references](docs/REFERENCES.md) for the vendor documentation.

## Next revision

[Proposed parameters and regression plan](docs/REQUIREMENTS.md). These targets are separate from the current model results.
