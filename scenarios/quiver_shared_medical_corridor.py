"""Illustrative shared-site pilot. Times in minutes from the start of operations."""
import csv
from collections import defaultdict
from pathlib import Path

from quiver_nigeria_network import (
    AGED_WH, BUDGET, DAY_MIN, SEASONS, SWAP_MIN, corridor_leg, size_stations,
    GOODS_KG, BOX_OPTIONS_KG, PILOT_CAP_KG, MTOW_KG, EMPTY_KG, FLEET_SIZES,
    HUB, R1, R2, BOX, CALLS, HANDOVER_MIN,
)

OUT = Path(__file__).resolve().parents[1] / "outputs_shared_corridor"
STATIONS = {HUB: "hub", R1: "relay1", R2: "relay2", BOX: "destination"}


def itinerary(dest, carried, season, swap):
    if carried > PILOT_CAP_KG or EMPTY_KG + carried > MTOW_KG:
        raise ValueError("Payload exceeds the pilot mass limit")
    stops = [HUB] + [r for r in (R1,R2) if r < dest] + [dest]
    path = stops + stops[-2::-1]
    elapsed = used = 0.
    visits = []
    for start, end in zip(path, path[1:]):
        flight, energy = corridor_leg(start, end, carried if end > start else 0, season)
        elapsed += flight
        used += energy
        arrival = elapsed
        elapsed += (HANDOVER_MIN if end == dest else 0) + (swap if end in STATIONS else 0)
        visits.append((end, arrival, elapsed, used))
        if end in STATIONS:
            used = 0.
    return visits


def simulate_day(season, box_kg, method, fleet):
    arrivals = defaultdict(list)
    ready = [0.] * fleet
    bookings = defaultdict(list)
    rows = []
    for call, dest, cargo in CALLS:
        visits = itinerary(dest, GOODS_KG+box_kg, season, SWAP_MIN[method])
        peak = max(v[3] for v in visits)
        aircraft = min(range(fleet), key=ready.__getitem__)
        launch = max(call, ready[aircraft])
        row = dict(season=season, packaging_kg=box_kg, swap=method, fleet=fleet,
                   request_min=call, destination_km=dest, cargo=cargo,
                   minimum_landing_pct=round(100*(1-peak/AGED_WH),2), passes_reserve=peak <= BUDGET)
        if peak > BUDGET:
            rows.append(dict(row, launch_min=None, call_to_delivery_min=None, ready_min=None, completed=False))
            continue
        # A station serves one aircraft at a time. Delay launch at the hub until
        # all arrival slots are clear; this assumes a deterministic schedule.
        while True:
            delays = [previous_end-a for site,a,b,_ in visits for old,previous_end in bookings[site]
                      if launch+a < previous_end-1e-8 and launch+b > old+1e-8]
            if not delays:
                break
            launch = max(delays)
        for site,a,b,wh in visits:
            if site in STATIONS:
                arrivals[STATIONS[site]].append((launch+a, wh))
            bookings[site].append((launch+a, launch+b))
        ready[aircraft] = launch + visits[-1][2]
        handover = next(a+HANDOVER_MIN for site,a,_,_ in visits if site == dest)
        rows.append(dict(row, launch_min=round(launch,2), call_to_delivery_min=round(launch+handover-call,2),
                         ready_min=round(ready[aircraft],2), completed=ready[aircraft]<=DAY_MIN))
    return rows, size_stations(arrivals, season)


def run(season, box_kg, method, fleet):
    return simulate_day(season, box_kg, method, fleet)[0]


def export_shared():
    OUT.mkdir(exist_ok=True)
    dispatch, inventory = [], []
    for season in SEASONS:
        for box in BOX_OPTIONS_KG:
            for method in SWAP_MIN:
                for fleet in FLEET_SIZES:
                    jobs, stations = simulate_day(season, box, method, fleet)
                    dispatch.extend(jobs)
                    for station in stations:
                        inventory.append(dict(season=season, packaging_kg=box, swap=method,
                                              fleet=fleet, **station))
    for filename, rows in [("mixed_dispatch.csv", dispatch), ("mixed_stations.csv", inventory)]:
        with (OUT/filename).open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    print(f"Shared corridor: {len(dispatch)} dispatch rows in {OUT}")


if __name__ == "__main__":
    export_shared()
