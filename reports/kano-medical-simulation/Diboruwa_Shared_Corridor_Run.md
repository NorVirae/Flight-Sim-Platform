# Quiver + Longshot mission simulation

**Kano medical delivery pilot · 7 December 2026 · Prepared for Alex**

**Headline.** With 4.5 kg aboard in standard urban conditions, the model gives a **7.7 km service radius** on one pack or **13.8 km** with a fresh pack at the receiver. Under the Kano pilot assumptions, a **20 km** route carrying 3 kg of goods plus a 0.5 kg box completes four scheduled calls using two relays and a destination box. With one aircraft the urgent call takes **154 minutes**. With a second aircraft available it takes **36 minutes**.

## 1. Calibration and urban range

Quiver PT3 with Longshot 14S9P weighs 20.48 kg before payload. The harness fits five ranch figure-eight flights at 9.46 m/s. On 7 December Arrow endorsed estimating Longshot pack energy from ESC telemetry divided by 0.92. Applying that to log 115 yields **2,045 Wh** to the land stage, or **1,636 Wh** available with a 20% reserve. This rerun uses the published flight summaries. Raw speed-ladder power from log 104 was unavailable.

| Ranch log | Pack | Takeoff kg | Source or derived W | Fitted W |
|---|---|---:|---:|---:|
| 103 | Tattu 30 Ah | 20.94 | 2,884 | 2,917 |
| 105 | Tattu 30 Ah | 24.96 | 3,907 | 3,855 |
| 107 | Tattu 20 Ah | 17.21 | 2,166 | 2,132 |
| 111 | Longshot | 20.48 | 2,779 | 2,815 |
| 115 | Longshot | 24.98 | 3,840 | 3,860 |

The fit is within 1.6% at these five calibration points. Log 115 flew for 31.8 minutes. Power at 12–16 m/s is extrapolated. The telemetry correction comes from a Tattu charger cross-check and remains an estimate for Longshot. [Arrow’s flight-data review](https://github.com/Arrow-air/project-quiver/issues/250#issuecomment-7491439455)

![Fitted pack power and urban radius](figures/urban-range.png)

**A. One pack, out and back.** At 12 m/s with 4.5 kg delivered, the straight-line radius is **7.70 km calm** or **5.97 km in a 5 m/s along-route wind**. The aircraft drops its payload and returns empty. The route is 1.25 times the straight-line distance, with a 60 m climb and a 60-second delivery hover. Vector reported 7.40 and 5.74 km. These independent return estimates differ by about 4%.

## 2. Swap-box hops and destination swaps

**B. Multiple hops.** Each intermediate station supplies a fresh Longshot. These one-way examples assume 4.5 kg throughout, calm air, a new pack, 12 m/s cruise and a 20% landing reserve. Time runs from departure to final landing and includes intermediate swaps.

| Distance | Loaded hops | 3-minute swaps | 8-minute swaps | Energy left per landing |
|---|---|---:|---:|---:|
| 30 km | 3 × 10.0 km | 64 min | 74 min | 40.0% |
| 50 km | 4 × 12.5 km | 103 min | 118 min | 26.7% |
| 80 km | 6 × 13.3 km | 165 min | 190 min | 22.3% |

![Energy remaining across three urban hop chains](figures/swap-chains.png)

**Reading the chart.** Each vertical rise is a fresh pack fitted at a box. The dashed line is the reserve. At 80 km the model leaves only 2.3 percentage points above reserve per landing, even in calm conditions.

**C. Swap at the destination.** A fresh pack for the empty return increases the calm service radius from **7.70 to 13.76 km**. With a 5 m/s outbound headwind, the limiting loaded hop falls to **8.03 km**. Vector reported 13.89 and 8.10 km respectively.

**Engineering limit.** The 3- and 8-minute swap times are planning inputs. Arrow has an open issue documenting damage during a Longshot insertion. Confirm the electrical interface and time a supervised swap with Arrow before treating either turnaround as achievable. [Arrow insertion incident](https://github.com/Arrow-air/project-quiver/issues/290)

## 3. Kano network with operating margins

**5 kg / 20 km benchmark.** Five kilograms gives **25.48 kg at takeoff**, 0.48 kg above the reported limit. The rows below are a model comparison only. The pilot carries 3 kg of goods and caps the combined payload and packaging at 4.5 kg.

**Margins.** An 85%-capacity pack with a 20% reserve gives **1,390 Wh** per pack for route planning. Urban segments use 60 m and a 1.30 route multiplier, rural segments 80 m and 1.10. Loaded legs face a headwind, empty return legs a crosswind. The design case combines 42 °C, 7 m/s wind and a 10% cruise-energy uplift. This harness uses a fixed 16 m/s cruise. Vector selected airspeed per leg up to 16 m/s.

| Maximum one-way service radius with 5 kg | Harmattan | Hot dry | Rainy | Design |
|---|---:|---:|---:|---:|
| Direct return on one pack | 5.6 km | 5.9 km | 4.9 km | 4.5 km |
| Swap at destination | 9.3 km | 10.0 km | 7.9 km | 7.0 km |
| One relay + destination swap | 18.5 km | 20.0 km | 15.9 km | 14.1 km |
| Two relays + destination swap | 27.8 km | 30.0 km | 23.8 km | 21.1 km |

![Kano radius by layout and weather case](figures/kano-layouts.png)

**Takeaway.** Of these four layouts, two relays plus a destination box is the smallest that reaches 20 km in the design case. The script spaces relays equally, charges the urban routing and landing overhead on each leg, and checks the most energy-intensive pack interval. A longer attainable radius in one season does not establish year-round availability.

## 4. Diboruwa pilot and urgent service

**Proposed network.** One Kano hospital or medical-store hub serves three hypothetical receivers on the same route. Swap stations sit at 6.67 and 13.33 km. The 20 km receiver also has a swap box. Requests arrive at minutes 0, 15, 180 and 360. Only medical and NGO calls are included. Ibrahim still needs to confirm sites and demand.

![Shared corridor and time from each request to handover](figures/pilot-network.png)

| Request | One aircraft | Two aircraft |
|---|---:|---:|
| NGO supplies, 20 km | 67 min | 67 min |
| Urgent blood, 10 km | 154 min | 36 min |
| Clinic supplies, 15 km | 81 min | 57 min |
| NGO supplies, 20 km | 67 min | 67 min |

**Why 154 minutes?** The first aircraft is away until minute 133. The blood request arrives at minute 15, waits 118 minutes, then takes 36 minutes to reach handover. A second aircraft can launch immediately. Both fleets finish the four calls.

**Packs and power.** The base case needs **8 packs for one aircraft or 10 for two**. For two aircraft, allocate two packs onboard and eight on the ground: hub 2, first relay 3, second relay 2, destination 1. Assume full starting stock and one continuously powered 2 kW charger at each site. Daily-energy sizing gives **2.90, 1.94 and 0.82 kWp** at the three remote sites. The proposed 0.6–0.9 kWp kit falls short at both relays. Recharge taper, maintenance spares and hourly solar availability remain unverified.

**Margins and next measurement.** Lowest arrival charge is **30.7%** with a 0.5 kg box or **26.0%** with a 1.5 kg box. At 8 m/s headwind the heavier case falls to **17.8%**, below the 20% reserve. Obtain route bearings, measured swap and recharge times, and log 104 power before quoting guaranteed service. The seasonal scenarios use fixed winds independently of the available 2025 ERA5 extract.

**Reproduce.** Install the repository requirements, run `python scenarios/quiver_nigeria_network.py`, then `python scenarios/quiver_mission_figures.py`. Dispatch and station CSVs are under `outputs_shared_corridor/`; baseline and stress results are under `outputs_quiver_pilot/`. [Scripts and review](https://github.com/NorVirae/Flight-Sim-Platform/pull/1)
