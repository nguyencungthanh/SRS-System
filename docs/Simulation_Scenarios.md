# Simulation scenarios

A scenario sets the starting elevator positions, planned passenger trips, and any scripted faults or special requests. All times below are **simulated time**. The **Speed** control changes how quickly that clock runs on screen. [Scenario model](../simulation/scenario.py)

**For a fire-alarm demo, add the alarm to a live scenario using the Building events buttons.** The dedicated scripted fire cases, `SY-10` and `SY-30`, are automated tests. The live walkthrough below uses `AT-01`, which makes it easy to see an existing trip continue while a new call waits. [Fire walkthrough](#how-to-demonstrate-the-fire-alarm) · [Automated fire scenarios](#automated-fire-scenarios)

## Run a scenario

1. From the repository root, run `python -m app --dispatch real --cabin real --cc real` and open `http://localhost:8000/`.
2. Set **Acting as** to **Operator**. Open **Simulation**, pick a **Scenario**, and click **Reset**.
3. Click **Start scenario** to run the scripted inputs. Use **Pause** to read the fleet, call, mission, or event displays. Before starting the script, pressing a hall or cabin button opens a manual session using that scenario’s starting car positions. [App controls](../web/index.html) · [Manual session behavior](../app/runner.py)

For a terminal run, use a scenario name from this guide. [Headless runner](../app/headless.py)

```text
python -m app.headless --scenario AT-01 --dispatch real --cabin real --cc real
python -m app.headless --scenario RANDOM --seed 7 --dispatch real --cabin real --cc real
```

## All 19 selectable scenarios

### Scripted scenarios

These seven scenarios use fixed inputs. Changing the seed leaves those inputs the same. [Scenario registry](../scenarios/__init__.py) · [Acceptance scripts](../scenarios/acceptance.py) · [DEMO script](../scenarios/demo.py)

| Scenario | Run length | What to watch |
| --- | ---: | --- |
| `DEMO` | 60 min | Twelve passengers arrive between 2 and 95 seconds. Watch several cars work at once, then inspect waits, call owners, and wear counters. |
| `AT-01` | 80 s | One passenger calls **27 DOWN** and rides to floor 5. P1 picks up at **8 s**, reaches floor 5 at **58 s**, and closes its doors at **64 s**. Its trip counter reaches **26 floors**, including the empty trip to pickup. |
| `AT-02` | 100 s | Two **DOWN** calls on floors 27 and 29 share P1. P1 serves floor **29 at 4 s** and floor **27 at 14 s**. The extra stop delays the original floor-27 pickup by six seconds, within the 10-second limit. |
| `AT-03` | 100 s | A medical mission requests pickup at floor 2 and delivery to floor 30. P2 has the earliest feasible pickup at **20 s** and is selected. P3 is in maintenance and G1 cannot take medical missions. Watch the **Missions** table before the scripted load confirmation at **22 s** changes the status from `RESERVED` to `IN_PROGRESS`. |
| `AT-04` | 130 s | G1 is in maintenance, so P1 handles freight. It finishes its passenger drop-off at **44 s**, reaches the freight pickup at **58 s**, and delivers at **122 s**. The script provides the loading and unloading confirmations. |
| `AT-05-ack-lost` | 80 s | The simulator drops P1’s first route acceptance (`ACK`). Dispatch checks what P1 accepted before offering the call elsewhere. P1 serves the call, and it never has two owners. |
| `AT-05-unsafe` | 80 s | P1 starts with conflicting sensor readings. Control Center shows the sensor alert and P2 takes the floor-27 call, serving it at **14 s**. |

### Generated traffic scenarios

The traffic generator averages one passenger arrival every **12 seconds** and picks distinct starting and destination floors. The last **five minutes** of each run are for serving outstanding calls after new arrivals stop. A **seed** is the number that lets the generator produce the same schedule again. [Traffic generator](../scenarios/traffic.py) · [Traffic settings](../contracts/config.py)

| Scenario names | Arrival period | What they are for |
| --- | ---: | --- |
| `TRAIN-1`, `TRAIN-2`, `TRAIN-3`, `TRAIN-4`, `TRAIN-5` | 30 min | Five fixed schedules, using seeds 1–5, for choosing dispatch grouping settings. Each full run lasts 35 minutes. |
| `HOLDOUT-101`, `HOLDOUT-102`, `HOLDOUT-103`, `HOLDOUT-104`, `HOLDOUT-105` | 30 min | Five separate fixed schedules, using seeds 101–105, for testing how the chosen settings perform on new traffic. Each full run lasts 35 minutes. |
| `QUICK-1` | 10 min | A shorter fixed schedule using seed 1. Use it to see several cars and calls on screen without running a full traffic trace. The run lasts 15 minutes. |
| `RANDOM` | 30 min | A 35-minute run that uses the **Seed** entered when you reset. Reuse that seed to repeat the passenger schedule or change it for different traffic. |

The `TRAIN`, `HOLDOUT`, and `QUICK-1` choices use the fixed seed in their name. The `AT-06` tuning comparison and the wear study run multiple simulations through their own commands. [Scenario registry](../scenarios/__init__.py) · [AT-06 results](../results/optimization.md) · [Wear-study results](../results/wear.md)

## How to demonstrate the fire alarm

1. As **Operator**, reset to `AT-01` and click **Start scenario**. Use **1×** or **0.5×** so there is time to click. Wait until about **t=20 s**, when P1 is carrying its passenger toward floor 5.
2. In **Simulation → Building events**, click **Fire alarm on**. The fleet reports `FIRE` mode for available cars, and **Control Center → Alerts** shows a fire alert. P1 can continue its accepted trip while its safety checks allow movement.
3. In **Hall panel**, press **UP on floor 15**. Return to **Simulation → Hall calls and who owns them**. Floor 15 should be `PENDING` with an empty owner field.
4. Click **Fire alarm off** around **t=30 s**. Watch the pending call get assigned. In the verified run, P2 took it. P1 still delivered its passenger to floor 5. The fire alert remains in Control Center for acknowledgement. [Building events controls](../web/index.html) · [Fire policy D-24](../DECISIONS.md) · [Alert handling](../control_center/center.py)

### Automated fire scenarios

| Test case | Scripted inputs and what the test proves |
| --- | --- |
| `SY-10` · Fire during passenger traffic | Alarm on at **20 s**, off at **90 s**. Checks for a fire alert and verifies that new ordinary calls receive no assignments during the alarm. Everyone arrives by the end of the run. [System scenario](../tests/cabin/test_system_scenarios.py#L260) |
| `SY-30` · Medical request during a fire alarm | Alarm on at **0 s**, medical request at **5 s**, alarm off at **60 s**. The integrated test verifies that the request is approved and the mission ultimately completes. [Mission scenario](../tests/cabin/test_system_missions_ops.py#L297) |

```text
python -m pytest -q tests/cabin/test_system_scenarios.py::test_SY_10_D_24_fire_alarm_suspends_new_work_then_service_resumes
python -m pytest -q tests/cabin/test_system_missions_ops.py::test_SY_30_D_24_MED_04_medical_request_during_a_fire_alarm
```

The fire policy covers a temporary service restriction. Full building recall and evacuation procedures are outside the scope of this simulator. [Fire policy D-24](../DECISIONS.md)

## Recorded stories on `/demo/`

These recordings let you step through the messages and decisions from real-module runs. Use the live scenario menu when you want to change inputs. [Recorded explainer](../README.md#explainer-demo-how-the-code-works) · [Story definitions](../app/demo.py)

| Story | What it shows |
| --- | --- |
| **A normal minute** | A section of `DEMO`, showing multiple cars and how the modules exchange messages. |
| **One hall call, step by step** | `AT-01` from hall-button press to assignment, boarding, and the destination. |
| **Picking someone up on the way** | `AT-02` and the extra delay checked before adding the floor-29 pickup. |
| **A medical emergency** | `AT-03` with the candidate pickup times and reasons for excluding P3 and G1. |
| **Case A: the medical car breaks down** | A `SY-24`-based recording in which a car faults on the way to a medical pickup and another car takes over. |
| **Case B: a crowd bigger than one car** | A `SY-04`-based recording that includes a scripted overload and shows how service resumes after a passenger exits. |

The test suite includes further cases for morning and evening peaks, full cars, blocked doors, sensor faults, maintenance, and lost messages. [Whole-system test catalog](../tests/cabin/SYSTEM_EDGE_CASES.md#3-the-scenarios) · [Cabin test catalog](../tests/cabin/EDGE_CASES.md#3-the-scenarios) · [SRS implementation Q&A](SRS_Implementation_QA.md)
