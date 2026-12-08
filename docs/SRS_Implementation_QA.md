# Smart Elevator System implementation and Q&A

Group 3 · Software Construction · Implementation of Group 2’s Smart Elevator System SRS v1.1

## Five questions to prepare for after the presentation

### What was the hardest non-functional requirement to implement?

> The hardest was wear balancing, the requirement added by the professor. Counting floors was straightforward. The hard part was sharing work fairly over time without making passengers wait too long, especially when a car had been out for maintenance. We gave less-used cars a limited preference. Both ordinary runs passed our team’s 5% check in the two-hour test months, but they missed the requested under-2% target in nine of 14 month ends. A returning car pushed the spread to 25.55%. That shows where the current rule still needs work.

If asked about the **original SRS**, use **NFR-02, protecting promised stops**. Every new stop had to stay within 10 seconds of each existing stop’s original ETA. For example, a stop originally due at 20 seconds can move to 26, but a later proposal for 32 exceeds the cap. Tracking the original estimate prevents a series of small changes from adding up to a large delay. [Wear experiment](#what-did-we-implement-for-the-professors-wear-requirement) · [Delay measurement decision D-63](../DECISIONS.md#offline-tuning-an-03an-07)

### What was the hardest functional requirement to implement?

> I’d pick medical dispatch, MED-01 through MED-05. Control Center checks who requested the mission, Dispatch estimates when each eligible car can reach the pickup after finishing its onboard trips, and the Cabin checks that the handoff and route are safe. We also had to handle a car breaking down on its way to the patient. In that case the system must try another car, or show that no car is currently available.

For a concrete example, **AT-03** picks P2 with a **20-second** estimate. P1 and P4 need **90** and **58 seconds** because they have passengers to drop off. **SY-24** tests the handoff to another car after a breakdown before pickup. [SRS §4.4](SRS-Group2-v1.1.pdf) · [Acceptance scenarios](../scenarios/acceptance.py) · [Medical breakdown test](../tests/cabin/test_system_missions_ops.py#L153)

### How does the fire alarm work?

> The operator turns it on under Simulation → Building events. Control Center shows a fire alert, and new hall calls stay pending. Cars can continue already accepted trips as long as their own safety checks allow movement. When the operator turns the alarm off, Dispatch can assign those waiting calls again. That is the project’s simulated fire policy. A full building recall or evacuation is outside this model’s scope.

For a live example, use **AT-01**. Turn on the alarm once P1 is heading to floor 5 and press **UP on floor 15**. The floor-15 call waits until the alarm clears while P1 can finish its passenger’s trip. [Fire walkthrough and automated tests](Simulation_Scenarios.md#how-to-demonstrate-the-fire-alarm) · [Fire policy D-24](../DECISIONS.md#missions-and-capabilities)

### How does Dispatch work?

> When someone presses a hall button, Dispatch receives the floor and direction and looks for a passenger car that can safely add the stop. It checks the car’s direction, the grouping limits, and the 10-second limit on delaying stops it already promised. Among legal choices it compares pickup time with a small penalty for cars that have traveled more. It reserves the call for the car with the lowest score, and the Cabin checks the proposal before confirming the assignment.

If asked for numbers, default grouping uses a **3-floor span** and a **5-second request window**. In **AT-02**, picking up at floor 29 first adds **six seconds** to the original pickup at floor 27. [Dispatch steps](#how-does-the-main-dispatch-algorithm-work) · [AT-02](../scenarios/acceptance.py)

### What was the most challenging aspect of the project?

> Getting the modules to agree when we put them together was the most challenging part. Each person could build and test a module against stand-ins, but in the real simulation a message might arrive late or go missing. For example, if the Cabin accepted a route and its reply was lost, Dispatch had to ask what the Cabin actually accepted before offering that call to another car. Shared message rules and tests with real modules let us reproduce and check those cases.

The lost-reply case is **AT-05-ack-lost**. The team’s message rules also specify how to replay the same command and check a car’s accepted route version. [Ownership decision D-17](../DECISIONS.md#dispatch-and-ownership) · [AT-05 scripts](../scenarios/acceptance.py) · [Team workflow](../PROJECT_PLAN.md#3-working-model-one-framework-three-independent-modules)

## What did we build?

We turned Group 2’s Software Requirements Specification (SRS) into a working elevator simulator. The building has **40 floors**, four passenger elevators (**P1–P4**), and one goods elevator (**G1**). A passenger can call a car, get in, and choose a floor. An operator can watch the fleet, request authorized medical or freight service, and test what happens when a car breaks down. We also compared scheduling settings and added a way to measure how evenly the cars are used. [Group 2 SRS v1.1](SRS-Group2-v1.1.pdf) · [Project scope](../PROJECT_PLAN.md#1-goal-and-scope)

## How is the code organized?

**Dispatch chooses a car. Cabin checks the route and moves the car. Control Center checks permissions and shows problems to the operator.** They communicate by sending messages through the simulator. For example, Dispatch sends a proposed route and Cabin sends back an acceptance or refusal. The browser shows the latest state reported by the simulator. [Repository diagram](diagrams/structure.svg) · [Module interfaces](../contracts/interfaces.py) · [Message routing](../contracts/routing.py) · [Snapshot contract](../contracts/ui.py)

| Code | Responsibility |
| --- | --- |
| [`contracts/`](../contracts/) | The common names, message formats, and settings that every module agrees to use |
| [`dispatch/`](../dispatch/) | Handles hall buttons, chooses routes, records the car responsible for each call, and picks cars for special missions |
| [`cabin/`](../cabin/) | Contains one controller per car. It checks routes, runs the doors, moves the car, handles faults, and counts floors traveled |
| [`control_center/`](../control_center/) | Checks who may request a mission, displays alerts, and records supervisor decisions |
| [`simulation/`](../simulation/) and [`scenarios/`](../scenarios/) | Run the clock, deliver messages, generate passengers, set up test cases, and collect measurements |
| [`app/`](../app/), [`api/`](../api/), and [`web/`](../web/) | Run the simulator from a terminal or the browser. The browser has a live control room and a recorded explainer |
| [`optimization/`](../optimization/) and [`results/`](../results/) | Compare dispatch settings and wear policies. Store reports and the numbers behind them |
| [`fakes/`](../fakes/) and [`tests/`](../tests/) | Simple stand-ins let developers test one component before the others are ready. Other tests check the real system together |

## Which functional requirements are implemented?

Functional requirements describe **what the simulator should do**. The IDs below come from SRS sections 4 and 7. Section 9 links them to acceptance scenarios. [SRS v1.1](SRS-Group2-v1.1.pdf)

| SRS requirements | Observable behavior |
| --- | --- |
| **SYS, REQ, DC** · Hall calls and car assignment | A hall call gives a floor and direction. The system rejects requests such as DOWN at floor 1. Two people pressing the same active button share one request. The control room shows which car is assigned. [Dispatch controller](../dispatch/controller.py) |
| **CB, MOVE, DOOR, SEN, SAF** · Cabin safety | A car moves only with doors closed and locked, a safe load, valid sensor readings, and no fault that blocks movement. If something obstructs a closing door, the door reopens. People can enter or leave only at a floor with the doors fully open. [Cabin controller](../cabin/cabin.py) · [Route checks](../cabin/proposal.py) |
| **CC, MED, FRT** · Medical and freight | The Control Center checks the requester’s role. The selected car finishes trips already onboard. Once staff confirm loading, the car takes the mission directly to its destination. An unavailable mission stays visible for operator action. [Control Center](../control_center/center.py) · [Mission planning](../dispatch/missions.py) |
| **EMG, SAF** · Faults and recovery | A serious fault can stop a car between floors with its doors locked. Unpicked hall calls can be sent to another car while retaining their original request times. A supervisor authorizes recovery, and the Cabin checks readiness. A passenger alarm raises an alert. [Decisions D-19 and D-62](../DECISIONS.md) · [Recovery and fault tests](../tests/cabin/test_system_missions_ops.py) |
| **SIM, UI, LOG** · Controls and records | The operator can start, pause, reset, and replay. The browser shows where each car is, what it is serving, and what happened. The event log records decisions so they can be checked later. [Simulation engine](../simulation/engine.py) · [Control room](../web/index.html) |
| **OPT-01–06** · Comparing settings | Try different grouping settings, compare their results on separate test traffic, and let a supervisor approve a new setting. [Optimization reporting](../optimization/report.py) · [Policy approval](../control_center/center.py) |

The whole simulator runs as one program. Its parts use the message interfaces described in the SRS. The UI lets testers select a role, and the API and Control Center check what that role may do. The fire model pauses new ordinary assignments while cars finish their current leg safely. Real elevator hardware, production login, real gRPC transport, and a full fire-recall procedure are outside this prototype’s scope. [SRS §3.4 and §5.3](SRS-Group2-v1.1.pdf) · [Scope decisions](../PROJECT_PLAN.md#scope-decisions) · [Decisions D-23, D-24, D-53](../DECISIONS.md)

## How does the main dispatch algorithm work?

The default policy, `COMMITMENT`, asks **which car can pick this person up soon while keeping the stops it already promised?** ETA means the estimated time to arrive. Dispatch learns the passenger’s destination after boarding. [Dispatch controller](../dispatch/controller.py) · [Virtual passenger flow](../simulation/passengers.py)

1. **Check the request.** Repeated presses for the same active button reuse the call and its original time. Calls waiting for **60 simulated seconds** get priority when Dispatch looks for a car.
2. **Find cars that can stop safely.** Use only suitable passenger cars. At **900 kg or more**, a car skips new ordinary pickups. A moving car needs enough room to stop, with a one-floor cutoff. Under the default settings, nearby same-direction calls can share a route if they span at most **3 floors (`R`)** and arrive within **5 seconds (`W`)** of the earliest call in the group. Dispatch starts looking immediately.
3. **Keep promises to existing passengers.** Driving one floor takes **2 simulated seconds**. A normal stop takes **6 seconds** for the doors. Adding a pickup can delay an already promised stop by at most **10 seconds** from its original estimate. If the original ETA was 20 seconds, a revised ETA of 26 is allowed and 32 is rejected.
4. **Compare the possible pickups.** Dispatch adds the wear preference described below to each car’s best pickup ETA and chooses the lowest score. Equal scores are resolved by pickup ETA, stop count, and car order.
5. **Ask the car to accept.** Dispatch first reserves the call. A Cabin acceptance (`ACK`) confirms the route. A refusal (`NACK`) leaves the previous route in place. If the reply goes missing, Dispatch asks the Cabin what it accepted before freeing the call for another car. Sending the same command twice returns the saved answer.

[Route and ETA calculations](../dispatch/planning.py) · [Ownership and scoring](../dispatch/controller.py) · [Cabin proposal checks](../cabin/proposal.py) · [Dispatch decisions D-10–D-18](../DECISIONS.md#dispatch-and-ownership)

**How do special missions differ?** An authorized medical request is considered first. Dispatch estimates when each eligible car can arrive after dropping off the people already onboard. The closest car by floor can take longer if it has passengers to drop off. Freight uses G1 when available, with passenger cars as a fallback. A serious fault before pickup can send the mission to another car. After loading, the mission is held for safe recovery. [SRS §4.4–4.6](SRS-Group2-v1.1.pdf) · [Mission routing](../dispatch/missions.py) · [Decision D-62](../DECISIONS.md)

## What do the non-functional requirements mean here?

Non-functional requirements describe **how well and how reliably** the simulator should do its job. [SRS §5.1–5.5](SRS-Group2-v1.1.pdf)

| SRS §5.1 | Implementation and interpretation |
| --- | --- |
| **NFR-01 · Respond promptly** | A valid hall button press receives an immediate reply and assignment attempt in simulation time. It can stay pending if all choices are unsafe or unavailable. |
| **NFR-02 · Limit added delays** | Check the 10-second limit when changing a promised route. Track actual late stops separately, since door problems or later passenger actions can add time after Dispatch makes its decision. |
| **NFR-03 · Measure waits** | Report the average, median, P95, and longest pickup wait. The 60-second rule gives an old call priority when looking for a car. A pickup still depends on a feasible car being available. |
| **NFR-04 · Measure computation and service** | Record how many milliseconds the Dispatch code takes to run on the computer, including the median and longest observed time. Count calls left open at the end and calls assigned to a different car after a fault. |
| **NFR-05 · Reproduce decisions** | Replay the same scenario, inputs, seed, and policy. Compare a SHA-256 fingerprint of the decision log. Pausing the simulator changes when you watch the events and is excluded from the fingerprint. |
| **NFR-06 · Record tuning results** | Save which settings were tried, the input seeds, the results, and any rejected runs. Save the approval status so the operator can see when a recommendation becomes active. |

The SRS also calls for safe behavior, role checks, and parts that can be tested separately. In practice, the Cabin can refuse a dangerous route, the API records a refused request, and the engine lets a tester inject the same fault at the same simulated time. [Run observer](../simulation/metrics.py) · [Evaluation metrics](../optimization/metrics.py) · [Requirement tests](../tests/engine/test_requirements.py)

## What are we simulating, and why?

A scenario is a set of starting conditions and events. It says where the cars start, when people press hall buttons, and whether a fault or a lost message should occur. The engine runs the events in simulated time. When events share a timestamp, safety events come first, and equal-priority events follow the order they were queued. You can pause the browser and inspect what the cars were doing at that moment. The `/demo/` page steps through recorded runs of the same modules. [Bus](../simulation/bus.py) · [Engine and replay](../simulation/engine.py) · [Passenger simulation](../simulation/passengers.py) · [Recorded explainer](../README.md#explainer-demo-how-the-code-works)

| Type of experiment | What we did | Question it answers |
| --- | --- | --- |
| **Scripted acceptance cases** | Give the simulator specific instructions, such as “press DOWN on floor 27 while P1 is on floor 31.” | Does the result match the behavior and timing expected by the SRS? |
| **Dispatch tuning** | Generate the same passenger schedules for several dispatch settings. Choose settings on one set of schedules and measure them on another. | Which settings gave the lowest waits on the test traffic? |
| **Wear study** | Use the same traffic with wear balancing on and off, then add a case where one car spends time in maintenance. | Did the cars travel similar distances, and how did passenger waits and maintenance affect the result? |

**How do we count waits?** Start the clock when a hall call is accepted and stop it when a car serves that call. **Mean wait** is the average. **P95** is the wait at or below which about 95% of served calls finish waiting. Several people can share one hall call, so passenger arrivals and accepted hall calls are different counts. The simulator gives cars **five extra minutes without new arrivals** to finish outstanding calls. Calls still open at the end count as unserved. [Metric definitions D-30–D-35](../DECISIONS.md#metrics-and-optimization) · [Traffic generation](../scenarios/traffic.py)

## What did the scripted acceptance tests show?

| Case | Expected behavior and observed result |
| --- | --- |
| **AT-01 · Ordinary trip** | P1 travels from 31 to pick up at floor 27 at **8 s**, arrives at floor 5 at **58 s**, and closes its doors at **64 s**. The pickup and destination are separate events. |
| **AT-02 · Same-direction grouping** | P1 serves floor 29 at **4 s**, then floor 27 at **14 s**. The floor 27 call takes six seconds longer than its direct pickup at eight seconds, within the 10-second cap. |
| **AT-03 · Medical selection** | P1, P2, and P4 have modeled pickup ETAs of **90 s**, **20 s**, and **58 s**. P2 wins. P3 is in maintenance and G1 is ineligible. The scripted load confirmation records `MISSION_PICKUP_DONE` at **22 s**. |
| **AT-04 · Freight** | With G1 in maintenance, P1 drops its passenger at **44 s** and finishes the stop at **50 s**. It arrives at the freight pickup at **58 s**, receives loading confirmation at **60 s**, departs at **64 s**, and delivers at **122 s**. |
| **AT-05 · Uncertain or unsafe assignment** | P1 serves the request after its first ACK is dropped and the assignment is reconciled. In the unsafe-cabin variant, P1’s conflicting sensors make it ineligible and P2 serves at **14 s**. Both variants preserve single ownership. |
| **AT-06 · Policy evaluation** | The committed study records valid scores or rejections, compares the fixed policy, grid, SATSA, and two operational baselines, and evaluates on separate held-out traffic. All 55 grid pairs were valid on the study’s traces. |

The repository records **671 passed and 1 skipped** in its full test run. Each of the **89 original requirement IDs** appears in a test name, so it is possible to find the test for a requirement. For example, the ghost-elevator test traps a car halfway between floors 22 and 23. When the passenger tries to exit, the test checks that the doors stay closed and locked and the passenger stays inside. [Acceptance scenarios](../scenarios/acceptance.py) · [Recorded test status](../README.md#status) · [Cabin edge-case report](../tests/cabin/EDGE_CASES.md#4-defects-found-and-fixed)

## What did the optimization experiment show?

**What are we tuning?** We try different values for the floor span `R` and time window `W` used to group nearby calls. Grid search tries **all 55 pairs** (`R=1…5`, `W=0…10`). SATSA tries up to **30 different pairs**. It tries settings near promising ones, searches farther when progress stalls, and uses a refinement method called Nelder–Mead. It rounds its proposals to valid whole numbers and reuses results for pairs it has already tried. The main comparison uses SATSA seed 0. The simulator rejects a setting if a test run breaks a checked rule such as the delay cap or single ownership. [SRS §4.8](SRS-Group2-v1.1.pdf) · [SATSA implementation](../optimization/satsa.py) · [Evaluator validity rules](../DECISIONS.md#offline-tuning-an-03an-07)

**How did we make it a fair comparison?** A seed is the number used to generate a repeatable passenger schedule. For every setting, we used the same five schedules to choose the best pair (seeds **1–5**) and a separate five schedules to test it (seeds **101–105**). Each schedule contains **30 simulated minutes** of arrivals, with one passenger roughly every **12 seconds** and randomly chosen start and destination floors. Each run earns a score of `average wait + half the P95 wait + 100 seconds × fraction of calls left unserved`. `J` averages those scores across the test runs. It measures service and waiting time. Wear is measured in its own experiment below. [Traffic generator](../scenarios/traffic.py) · [Objective](../optimization/metrics.py) · [Recorded AT-06 comparison](../results/optimization.md)

| Held-out policy | `(R, W)` | J ↓ | Mean wait | P95 wait | Unserved calls |
| --- | --- | ---: | ---: | ---: | ---: |
| Fixed `COMMITMENT` | (3, 5) | 117.9 | 54.1 s | 127.8 s | 0/700 |
| Grid best | (5, 7) | 112.3 | 51.3 s | 122.0 s | 0/699 |
| SATSA best, seed 0 | (2, 8) | 120.7 | 54.7 s | 131.9 s | 0/699 |
| Directional `SWEEP` | Grouping bounds unused | 102.6 | 45.6 s | 113.9 s | 0/706 |
| `FIRST_IDLE` | Grouping bounds unused | 316.8 | 165.1 s | 303.4 s | 0/613 |

**What was the result?** Lower is better. Grid search lowered `J` by about **4.75%** from the fixed setting. SATSA tried fewer pairs, and the one it chose scored worse than the fixed setting on the separate test traffic. It found the grid’s best training score in **13 of 20** searches using the saved training results. `SWEEP`, which serves calls along a car’s direction of travel, had the lowest `J` in this comparison. All five settings had zero measured Dispatch delay-cap violations in the test runs. [Held-out results and robustness](../results/optimization.md)

## What did we implement for the professor’s wear requirement?

**What does “wear” mean here?** We use distance traveled as a simple way to measure how much a car is used. A trip from floor 27 to floor 5 adds **22 floors** to the car’s counter. Empty travel counts too. In AT-01, P1 first travels four empty floors to pick up the passenger, so its counter ends at **26 floors**. The building still has 40 floors. A counter can reach thousands as the car goes up and down repeatedly. We compare **P1–P4** because G1 has a different freight workload. [Wear configuration](../contracts/config.py) · [Wear observer](../simulation/metrics.py) · [Decisions D-71–D-79](../DECISIONS.md#wear-leveling-new-non-functional-requirement-17112026)

**How is the percentage calculated?** At month end, take the gap between the most-used and least-used cars and divide it by the most-used car’s counter. The counters build up from month to month. At the end of month six, measure the spread first and then reset the counters to zero. The reset starts a fresh accounting window. The browser also displays a live percentage, which can reach **100%** in a short demo where only P1 has moved and the month is still open. [Wear observer](../simulation/metrics.py) · [Reset rule](../simulation/engine.py)

**How does Dispatch spread the work?** It gives a small preference to the car that has traveled less. For each legal choice, it adds **0.2 seconds per extra floor** compared with the least-traveled eligible car, up to **8 seconds**. If P1 can reach a call in 2 seconds and carries an 8-second penalty, its score is 10. If the less-used P2 can reach it in 4 seconds with zero penalty, P2 wins. The penalty changes the estimated pickup comparison for that decision. Medical and freight use their own selection rules. [Dispatch scoring](../dispatch/controller.py) · [Wear tests](../tests/engine/test_wear.py)

**Why does the team check 5% each month?** The professor asked for **under 2% monthly** and **at most 5% at six months**. The team chose **at most 5% at every month end** because it judged that pushing cars toward a tighter spread could increase passenger waits. The team’s interpretation is awaiting confirmation. In an early trial, the current dispatch rule added **0.0 and 2.1 seconds** to average wait across two traffic schedules. The first rule, which picked the least-used car within four seconds of the fastest car, added **2.7 and 4.4 seconds** and reached similar spreads. That trial helps explain the dispatch rule. The waiting-time cost of a rule that consistently achieves under 2% is still unknown. Changing `WEAR_MONTH_LIMIT` changes which results pass the report. Dispatch uses the separate ETA penalty to choose cars. [Decisions D-76 and D-78](../DECISIONS.md#wear-leveling-new-non-functional-requirement-17112026)

### What did we actually run?

The simulator normally uses a **30-day simulated month**. For this study we shortened a month to **two hours of simulated traffic**. Each run contains **seven test months**, so it covers **14 hours of arrivals** and the reset at the end of month six. A passenger arrives about every **12 seconds**, or about **600 arrivals per two-hour month**. Seed 1 scheduled **612 arrivals** in the first month and seed 2 scheduled **593**. The short windows let us observe several month-end checks and a reset. Performance over full 30-day months remains unverified. [Study setup](../optimization/wear.py) · [Traffic generator](../scenarios/traffic.py)

We ran **five cases**. We generated two passenger schedules, called **seed 1** and **seed 2**. Each schedule was run once with the wear penalty on and once with it off. The fifth case reused seed 1 with balancing on and took P3 out for maintenance during month two. The paired runs let us compare the two dispatch choices under the same planned arrivals. The maintenance case asks whether the other cars’ extra travel can be made up after P3 returns. [Wear report and run data](../results/wear.md) · [Run definitions](../optimization/wear.py)

### How far did the cars travel in one month?

In the first **two-hour test month**, the four cars together traveled **10,543.7 floors** in balanced seed 1 and **10,393.7 floors** in balanced seed 2. That is roughly **2,600 floors per car**. Fractional floors appear when a car is partway through a move at the time the counter is recorded. The table adds the saved P1–P4 counters. [Saved counters](../results/wear_runs.jsonl)

| Balanced run, first test month | P1 | P2 | P3 | P4 | Total floors across P1–P4 | Month-end spread |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seed 1 | 2,632.0 | 2,648.0 | 2,639.4 | 2,624.3 | **10,543.7** | 0.89% |
| Seed 2 | 2,569.0 | 2,632.1 | 2,607.6 | 2,585.0 | **10,393.7** | 2.40% |

For example, in seed 2 the most-used car was **P2 at 2,632.1 floors** and the least-used was **P1 at 2,569.0**. The gap was **63.1 floors**. Dividing by **2,632.1** gives about **2.40%**, which passes the team’s 5% check and misses the professor’s under-2% target. The combined distance is useful for explaining how much work the cars did. The wear percentage uses the highest and lowest individual counters. [Seed 2 results](../results/wear.md#balanced-seed-2)

### How do the totals change across the seven months?

**Floors in the month** is the distance added by all four cars during that two-hour period. **Total since reset** adds up all periods in the current window. For example, seed 1 added **10,476.7 floors** in month two, bringing its running total to **21,020.4**. Each cell shows **seed 1 / seed 2**. The spread compares individual running counters at that month end. [Saved monthly counters and spreads](../results/wear_runs.jsonl)

| Test month | Floors in that month | Total floors since reset | Spread |
| --- | ---: | ---: | ---: |
| 1 | 10,543.7 / 10,393.7 | 10,543.7 / 10,393.7 | 0.89% / 2.40% |
| 2 | 10,476.7 / 10,287.2 | 21,020.4 / 20,680.9 | 2.38% / 3.92% |
| 3 | 10,444.4 / 10,306.6 | 31,464.8 / 30,987.5 | 2.66% / 3.05% |
| 4 | 10,319.3 / 10,495.2 | 41,784.1 / 41,482.7 | 2.04% / 2.35% |
| 5 | 10,035.1 / 10,336.0 | 51,819.2 / 51,818.7 | 1.41% / 2.11% |
| 6 · before reset | 10,228.5 / 10,659.9 | **62,047.7 / 62,478.6** | **1.08% / 1.99854%** |
| 7 · after reset | 10,548.3 / 10,612.9 | 10,548.3 / 10,612.9 | 1.63% / 3.53% |

By the end of month six, each of the four cars in the ordinary balanced runs had traveled roughly **15,400–15,800 floors**. Both runs passed the professor’s **5% six-month** target in these test windows. Seed 2 is also slightly under 2% at month six, even though the rounded report displays **2.00%**. Month seven starts a new counter window, which is why its total is smaller. [Month-six measurements](../results/wear_runs.jsonl)

### Did balancing help, and what happened to waiting time?

| Run | Worst month-end spread | Months missing `<2%` | Months missing `≤5%` | Average wait | P95 wait |
| --- | ---: | ---: | ---: | ---: | ---: |
| Balanced, seed 1 | 2.66% | 3/7 | 0/7 | 54.8 s | 136.5 s |
| Balanced, seed 2 | 3.92% | 6/7 | 0/7 | 58.5 s | 150.3 s |
| Balancing off, seed 1 | 6.15% | 6/7 | 1/7 | 55.4 s | 134.0 s |
| Balancing off, seed 2 | 3.50% | 1/7 | 0/7 | 58.1 s | 142.7 s |
| Balanced with P3 maintenance | 25.55% | 4/7 | 3/7 | 70.7 s | 210.5 s |

For **seed 1**, turning on balancing lowered the worst spread from **6.15% to 2.66%**. For **seed 2**, the worst spread rose from **3.50% to 3.92%**. Both ordinary balanced runs passed the team’s 5% monthly check, but they missed the professor’s under-2% monthly target **nine times across 14 month ends**. Average waits changed by less than a second in either direction on the two paired runs. P95 wait rose with balancing in both runs, even though the averages stayed close. All five runs reported zero accepted hall calls left open after the drain period. [Comparison table](../results/wear.md#summary)

### Why did the maintenance case reach 25.55%?

P3 was taken out during month two. Its logged counter rose by only **29.6 floors**, from **2,639.4 to 2,669.0**, while the other cars added roughly 2,500 floors each. When P3 returned to service at the start of month three, it was still excluded from that month’s comparison because it entered the month in maintenance. In month four, with all four cars counted again, P3 had traveled **7,939.4 floors** since the reset and P2 had traveled **10,664.5**. That gap was about **2,725 floors**, or **25.55%** of P2’s counter. [P3 maintenance results](../results/wear.md#maintenance-seed-1) · [Saved counters](../results/wear_runs.jsonl)

The capped preference did not make up a month of missed travel. The spread was still **20.56%** in month five and **17.07%** at the end of month six. After all counters restarted, month seven measured **1.19%** in a fresh window. That shows the effect of resetting the measurement. How to handle a car returning from a long maintenance break, whether G1 belongs in the comparison, and whether the monthly check should use running totals remain decisions to confirm. [Maintenance and reset decisions](../DECISIONS.md#wear-leveling-new-non-functional-requirement-17112026) · [Month-by-month results](../results/wear.md)

## How did the team use AI and verify the work?

An built the common parts and ran the experiments. Thanh worked on Dispatch, Hai on Cabin, and Huy on Control Center and the browser. The team agreed on message formats and tests first so each person could work with AI on one part at a time. Simple stand-ins let them try a module before the other real parts were ready. The team then ran the real parts together and investigated failures. The log shows concrete changes, including how the team fixed replay after pausing and how measured waits led to a new wear rule. [Project work packages](../PROJECT_PLAN.md#5-ownership-and-work-packages) · [AI context](../AI_CONTEXT.md) · [An’s development log](../ai-log/an.md) · [Dispatch development notes](../dispatch/README.md#ai-development-notes)

## How can we reproduce the main examples?

Run these from the repository root with the project dependencies installed. `--modules real` or the three explicit real-module flags select the implementation used for the acceptance runs. The experiment commands write new reports into separate output folders. [Setup and commands](../README.md#commands)

```text
python -m app --dispatch real --cabin real --cc real
python -m app.headless --scenario AT-01 --dispatch real --cabin real --cc real
python -m app.headless --scenario AT-03 --dispatch real --cabin real --cc real --trace at03_trace.jsonl
python -m app.headless --replay at03_trace.jsonl
python -m optimization --method compare --modules real --out results/reproduced_tuning
python -m optimization.wear --out results/reproduced_wear
```

Use `http://localhost:8000/` for the live control room and `/demo/` for the recorded explainer. For Q&A screenshots and the live sequence, see the [slide revision](../Checkpoint_1_Presentation_Revision.md) and [screenshot index](../presentation_screenshots/README.md).
