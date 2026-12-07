"""Run with python scenarios/quiver_nigeria_network.py from any working directory."""
import math
from collections import defaultdict

from quiver_longshot_delivery import EMPTY_KG, MTOW_KG, NEW_WH, RESERVE, baseline, terminal, watts, write_csv

# Screening assumptions. Distances are alternative locations on ONE corridor.
DISTANCES_KM = [10, 15, 20]
GOODS_KG = 3
BOX_OPTIONS_KG = [0.5, 1.5]  # Removable box, liner and coolant; assumed, not weighed.
PILOT_CAP_KG = 4.5
FLEET_SIZES = (1, 2)
HUB, R1, R2, BOX = 0, 20/3, 40/3, 20
CALLS = [(0, 20, "NGO supplies"), (15, 10, "urgent blood"),
         (180, 15, "clinic supplies"), (360, 20, "NGO supplies")]
HANDOVER_MIN = 1
URBAN_KM = 8
URBAN_FACTOR, RURAL_FACTOR = 1.30, 1.10
URBAN_HEIGHT, RURAL_HEIGHT = 60, 80
HOLD_SECONDS = 50
SOLAR_MARGIN = 1.3
SPEED = 16
AGED_WH = NEW_WH * 0.85
BUDGET = AGED_WH * (1 - RESERVE)
# rho, headwind m/s, gust energy uplift, daily PV yield kWh/kWp, cool-down min
SEASONS = {"harmattan": (1.111, 5, .04, 4.4, 0), "hot_dry": (1.065, 4, .04, 5.2, 30),
           "rainy": (1.100, 6, .10, 4.6, 0), "design": (1.058, 7, .10, 4., 30)}
SWAP_MIN = {"automated_assumption": 3, "staffed_assumption": 8}
SITES = ["hub", "relay1", "relay2", "clinic"]
# One urgent blood request 15 minutes into a routine mission. Other times in minutes after opening.
REQUESTS = [(0, "routine"), (15, "urgent"), (180, "routine"), (360, "routine")]
DAY_MIN = 660
CHARGER_KW = 2  # assumed wall input per site, pending manufacturer confirmation
EFF = .85


def leg(start, end, distance, carried, season, retained_kg=0, wind_override=None):
    minutes, wh = corridor_leg(start * distance / 3, end * distance / 3,
                               carried if end > start else retained_kg, season, wind_override)
    return dict(start=SITES[start], end=SITES[end], flight_min=minutes,
                energy_Wh=wh, landing_pct=100*(1-wh/AGED_WH), margin_Wh=BUDGET-wh)


def corridor_leg(start_km, end_km, load_kg, season, wind_override=None):
    outbound = end_km > start_km
    rho, wind, gust, _, _ = SEASONS[season]
    if wind_override is not None:
        wind = wind_override
    a, b = sorted([start_km, end_km])
    urban = max(0, min(URBAN_KM, b) - min(URBAN_KM, a))
    track_km = urban*URBAN_FACTOR + (b-a-urban)*RURAL_FACTOR
    groundspeed = SPEED-wind if outbound else math.sqrt(SPEED**2-wind**2)
    cruise_min = track_km*1000 / groundspeed / 60
    mass = EMPTY_KG + load_kg
    ground_min, overhead = terminal(mass, rho, RURAL_HEIGHT if b > URBAN_KM else URBAN_HEIGHT, HOLD_SECONDS)
    wh = overhead + watts(mass, SPEED, rho)*cruise_min/60*(1+gust)
    return ground_min+cruise_min, wh


def mission(distance, carried, season):
    if carried > PILOT_CAP_KG or EMPTY_KG + carried > MTOW_KG:
        raise ValueError("Payload exceeds the pilot mass limit")
    # Stop at each real relay on both directions; no imaginary midpoint swap.
    route = [0, 1, 2, 3, 2, 1, 0]
    return [leg(a,b,distance,carried,season) for a,b in zip(route,route[1:])]


def schedule(legs, season, swap, fleet):
    ready = [0.] * fleet
    arrivals = defaultdict(list)
    jobs = []
    for request, priority in REQUESTS:
        aircraft = min(range(fleet), key=ready.__getitem__)
        depart = max(request, ready[aircraft])
        t = depart
        for item in legs:
            t += item["flight_min"]
            site = item["end"]
            arrivals[site].append((t, item["energy_Wh"]))
            if site == "clinic":
                t += 1  # Ground handover; assumed separate from swap.
                delivered = t
            t += swap
        ready[aircraft] = t
        jobs.append(dict(request_min=request, priority=priority, aircraft_id=aircraft+1,
                         dispatch_min=depart, delivered_min=delivered, ready_min=t))
    return jobs, size_stations(arrivals, season)


def size_stations(arrivals, season):
    stations = []
    for site, events in arrivals.items():
        finished = []
        charger_free = 0.
        inventory = 0
        for t, wh in sorted(events):
            # A full pack is drawn on arrival and the returned pack enters the charge queue.
            finished = [end for end in finished if end > t]
            inventory = max(inventory, len(finished)+1)
            charger_free = max(t+SEASONS[season][4], charger_free) + wh/(1000*CHARGER_KW*EFF)*60
            finished.append(charger_free)
        total = sum(wh for _, wh in events)/1000
        pv = total/EFF/SEASONS[season][3]*SOLAR_MARGIN
        stations.append(dict(site=site, swaps=len(events), stationary_packs=inventory,
                             chargers=1, wall_kWh_day=total/EFF, pv_kWp_with_margin=pv,
                             last_charge_done_min=charger_free, max_charge_min=max(
                                 wh/(1000*CHARGER_KW*EFF)*60 for _,wh in events)))
    return stations


def main():
    baseline()
    summaries, detailed, site_rows, job_rows = [], [], [], []
    for season in SEASONS:
        for km in DISTANCES_KM:
            for box in BOX_OPTIONS_KG:
                carried = GOODS_KG+box
                legs = mission(km,carried,season)
                case = dict(season=season, km=km, goods_kg=GOODS_KG, box_kg=box)
                detailed.extend([{**case, **item} for item in legs])
                limiting = min(legs,key=lambda x:x["margin_Wh"])
                for method,swap in SWAP_MIN.items():
                    for fleet in FLEET_SIZES:
                        key = dict(**case, swap=method, aircraft=fleet)
                        row = dict(**key, passes_reserve=limiting["margin_Wh"]>=0,
                                   limiting_leg=limiting["start"]+"-"+limiting["end"],
                                   min_landing_pct=limiting["landing_pct"],
                                   cycle_kWh=sum(x["energy_Wh"] for x in legs)/1000)
                        values = dict(delivery_min=None, ready_min=None, urgent_wait_min=None,
                                      urgent_delivery_from_call_min=None, day_completed=None,
                                      fleet_only_ceiling_per_day=None, total_packs=None, chargers=None)
                        if row["passes_reserve"]:
                            jobs, stations = schedule(legs,season,swap,fleet)
                            urgent = next(j for j in jobs if j["priority"]=="urgent")
                            values.update(delivery_min=jobs[0]["delivered_min"], ready_min=jobs[0]["ready_min"],
                                urgent_wait_min=urgent["dispatch_min"]-urgent["request_min"],
                                urgent_delivery_from_call_min=urgent["delivered_min"]-urgent["request_min"],
                                day_completed=sum(j["ready_min"]<=DAY_MIN for j in jobs),
                                fleet_only_ceiling_per_day=fleet*math.floor(DAY_MIN/jobs[0]["ready_min"]),
                                total_packs=fleet+sum(s["stationary_packs"] for s in stations), chargers=len(stations))
                            site_rows.extend([{**key, **s} for s in stations])
                            job_rows.extend([{**key, **j} for j in jobs])
                        summaries.append({**row,**values})
    for name, rows in [("pilot.csv",summaries), ("legs.csv",detailed), ("stations.csv",site_rows),
                       ("dispatch.csv",job_rows)]:
        write_csv(name,rows)
    # Illustrative package options: all hardware counts at departure and fixed gear returns.
    options = []
    for gear, hover_s in [(0,0), (.5,60), (1,120)]:
        route = [0,1,2,3,2,1,0]
        mass = GOODS_KG + .5 + gear
        legs = [leg(a,b,20,mass,"design",gear) for a,b in zip(route,route[1:])]
        hover_wh = watts(EMPTY_KG+mass,0,SEASONS["design"][0])*hover_s/3600
        legs[2]["energy_Wh"] += hover_wh
        options.append(dict(retained_hardware_kg=gear, added_hover_s=hover_s, carried_kg=mass,
            takeoff_kg=EMPTY_KG+mass, added_hover_Wh=hover_wh, cycle_kWh=sum(l["energy_Wh"] for l in legs)/1000,
            lowest_landing_pct=100*(1-max(l["energy_Wh"] for l in legs)/AGED_WH)))
    write_csv("handover_sensitivity.csv",options)
    stress = []
    for headwind in (7, 8, 9):
        for box in BOX_OPTIONS_KG:
            limiting = max((leg(a, a+1, 20, GOODS_KG+box, "design", wind_override=headwind)
                            for a in range(3)), key=lambda item: item["energy_Wh"])
            stress.append(dict(headwind_mps=headwind, goods_kg=GOODS_KG, box_kg=box,
                               limiting_outbound_leg=limiting["start"]+"-"+limiting["end"],
                               energy_Wh=limiting["energy_Wh"], landing_pct=limiting["landing_pct"],
                               passes_reserve=limiting["margin_Wh"]>=0))
    write_csv("wind_sensitivity.csv",stress)
    print(f"{len(detailed)//6} flight profiles, {len(summaries)} operating cases; "
          f"{sum(r['passes_reserve'] for r in stress)} of {len(stress)} wind stress cases pass reserve.")


if __name__ == "__main__":
    main()
    from quiver_shared_medical_corridor import export_shared
    export_shared()
