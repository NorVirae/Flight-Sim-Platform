# Diboruwa medical pilot simulation | 7 December 2026

The four-call pilot compares one and two aircraft dispatched from a single Kano hospital or medical-store hub. The hub is represented by kilometre zero. The two shared swap stations sit at 6.67 and 13.33 km, with the destination station at 20 km. The 10 and 15 km receivers share the corridor without adding swap stations. Site locations and order times are illustrative.

## Time from request to completed handover

| Request time from opening | Shipment | Distance one way | One aircraft | Two aircraft |
|---|---|---:|---:|---:|
| 0 min | NGO supplies | 20 km | 67.11 min | 67.11 min |
| 15 min | Urgent blood | 10 km | 154.35 min | 36.49 min |
| 180 min | Clinic supplies | 15 km | 81.03 min | 56.93 min |
| 360 min | NGO supplies | 20 km | 67.11 min | 67.11 min |

Both fleets completed all four calls. With one aircraft the urgent request waited for the first aircraft to return. These timings include a one-minute handover and assume immediate dispatch when an aircraft and station slots are available.

## Energy and packs

The design case assumes 3 kg of goods, 0.5 kg of packaging, eight-minute staffed swaps, 42 °C, 7 m/s wind, 85% pack capacity and a 20% landing reserve. The lowest modelled arrival charge was 31.12%. Raising packaging to 1.5 kg brings total payload to 4.5 kg and lowers that figure to 26.47%. Speed-dependent power beyond the calibration point is extrapolated.

The base case needed eight total packs for one aircraft and ten for two, including installed packs. With two aircraft the stationary inventory was two at the hub, three at relay one, two at relay two and one at destination. This assumes a charged starting inventory and one continuously powered charger per site. Actual swap and recharge measurements can change these counts.

## Reproduce

[Review the simulation scripts in pull request #1](https://github.com/NorVirae/Flight-Sim-Platform/pull/1). To run the proposed version before merge, check out the `codex/kano-medical-pilot` branch of the fork and install dependencies with `python -m pip install -r requirements.txt`.

From the Flight-Sim-Platform directory run `python scenarios/quiver_nigeria_network.py`. Pilot inputs are at the top of that file. The shared-route scheduler is in `scenarios/quiver_shared_medical_corridor.py`. Inspect `outputs_shared_corridor/mixed_dispatch.csv` for per-call results and `mixed_stations.csv` in the same directory for station sizing. Select season `design`, swap `staffed_assumption` and packaging `0.5` to reproduce the table.

This independent planning model has no measured Kano corridor, urgent-arrival distribution or end-to-end flight validation. The extracted 2025 ERA5 series is separate from these fixed-weather runs.
