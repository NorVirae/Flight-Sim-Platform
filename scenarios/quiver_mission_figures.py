"""Generate the four figures for the Diboruwa mission report with the scenario harness."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

from quiver_longshot_delivery import (
    EMPTY_KG, ETA, FLIGHTS, MEASURED_SPEED, NEW_WH, RANCH_RHO, RESERVE, terminal, watts,
)
from quiver_nigeria_network import BUDGET, SEASONS, corridor_leg
from quiver_shared_medical_corridor import run

FIG = Path(__file__).resolve().parents[1] / "reports/kano-medical-simulation/figures"
COLORS = ["#177e89", "#2454a6", "#dc653d", "#282936"]
LAYOUTS = ["Direct return", "Destination swap", "1 relay + destination", "2 relays + destination"]


def urban_radius(payload, speed, wind, swap=False):
    mass = EMPTY_KG + payload
    outbound = watts(mass, speed, RANCH_RHO) * 1.25 / (3.6 * (speed - wind))
    if swap:
        overhead = terminal(mass, RANCH_RHO, 60, 50)[1]
        per_km = outbound
    else:
        overhead = (watts(mass, 0, RANCH_RHO) * 114 + mass * 9.81 * 60 / ETA
                    + watts(EMPTY_KG, 0, RANCH_RHO) * 60) / 3600
        per_km = outbound + watts(EMPTY_KG, speed, RANCH_RHO) * 1.25 / (3.6 * (speed + wind))
    return (NEW_WH * (1 - RESERVE) - overhead) / per_km


def layout_radius(payload, season, segments):
    def energy(distance):
        if segments == 0:
            return sum([corridor_leg(0, distance, payload, season)[1],
                        corridor_leg(distance, 0, 0, season)[1]])
        stops = np.linspace(0, distance, segments + 1)
        return max(max(corridor_leg(a, b, payload, season)[1], corridor_leg(b, a, 0, season)[1])
                   for a, b in zip(stops, stops[1:]))
    return brentq(lambda distance: energy(distance) - BUDGET, .001, 100)


def save(fig, name):
    fig.savefig(FIG / name, dpi=165, bbox_inches="tight")
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": .17, "font.size": 10})
    fig, (power, radius) = plt.subplots(1, 2, figsize=(10, 3.5), layout="constrained")
    speeds = np.linspace(0, 18, 90)
    for payload, color in zip([0, 2, 4.5], COLORS):
        power.plot(speeds, [watts(EMPTY_KG + payload, v, RANCH_RHO)/1000 for v in speeds],
                   color=color, label=f"{payload:g} kg payload")
    power.scatter([MEASURED_SPEED]*len(FLIGHTS), [w/1000 for _, _, w in FLIGHTS],
                  s=17, color="black", label="Ranch anchors", zorder=4)
    power.set(xlabel="Airspeed (m/s)", ylabel="Pack power (kW)", title="Five ranch flights at one cruise speed")
    power.legend(fontsize=8)
    loads = np.linspace(0, 4.5, 10)
    for swap, color, label in [(False, COLORS[0], "One pack"), (True, COLORS[1], "Destination swap")]:
        for wind, style in [(0, "-"), (5, "--")]:
            radius.plot(loads, [urban_radius(p, 12, wind, swap) for p in loads], style,
                        color=color, label=f"{label}, {wind} m/s wind")
    radius.set(xlabel="Payload (kg)", ylabel="Straight-line radius (km)", title="Urban radius at 12 m/s")
    radius.legend(fontsize=8)
    save(fig, "urban-range.png")

    fig, ax = plt.subplots(figsize=(9, 3), layout="constrained")
    for distance, hops, color in [(30, 3, COLORS[0]), (50, 4, COLORS[1]), (80, 6, COLORS[2])]:
        mass = EMPTY_KG + 4.5
        overhead_min, overhead_wh = terminal(mass, RANCH_RHO, 60, 50)
        cruise_min = 1.25 * distance/hops * 1000/12/60
        duration = overhead_min + cruise_min
        remaining = 100*(1-(overhead_wh + watts(mass,12,RANCH_RHO)*cruise_min/60)/NEW_WH)
        t, soc = [0], [100]
        for hop in range(hops):
            t.append(t[-1]+duration)
            soc.append(remaining)
            if hop+1 < hops:
                t.extend([t[-1]+3]*2)
                soc.extend([remaining,100])
        ax.plot(t,soc,color=color,label=f"{distance} km / {hops} hops / {t[-1]:.0f} min")
        print(f"Chain {distance} km: {t[-1]:.2f} min; staffed {t[-1]+5*(hops-1):.2f}; landing {remaining:.2f}%")
    ax.axhline(20,color="black",ls="--",lw=1)
    ax.set(title="One-way urban hop chains with 3-minute swaps",xlabel="Elapsed minutes",ylabel="Pack energy left (%)")
    ax.legend(fontsize=9)
    save(fig, "swap-chains.png")

    fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
    for layout,label in enumerate(LAYOUTS):
        values = [layout_radius(5, season, layout) for season in SEASONS]
        print(label, [round(v,2) for v in values])
        ax.bar(np.arange(4)+(layout-1.5)*.19,values,.18,label=label,color=COLORS[layout])
    ax.axhline(20,ls="--",color="black",lw=1)
    ax.set(xticks=range(4),xticklabels=["Harmattan","Hot dry","Rainy","Design"],ylabel="Service radius (km)",
           title="5 kg feasibility study at fixed 16 m/s | 25.48 kg takeoff mass exceeds limit")
    ax.legend(fontsize=8,ncol=2)
    save(fig,"kano-layouts.png")

    fig,(route,dispatch)=plt.subplots(2,1,figsize=(9,4.8),height_ratios=[1,2],layout="constrained")
    route.plot([0,20],[0,0],color="#a5acb1")
    for km,name,above in [(0,"Hospital hub",1),(20/3,"Relay 1",1),(10,"Clinic",0),(40/3,"Relay 2",1),
                          (15,"Clinic",0),(20,"NGO + box",1)]:
        route.scatter(km,0,marker="s" if above else "o",color=COLORS[1 if above else 2],zorder=3)
        route.annotate(f"{name}\n{km:g} km",(km,0),xytext=(0,6 if above else -9),
                       textcoords="offset points",ha="center",va="bottom" if above else "top",fontsize=8)
    route.set(xlim=(-1.8,21.8),ylim=(-1,1),title="One illustrative corridor shared by three receivers")
    route.axis("off")
    for fleet,color in [(1,COLORS[0]),(2,COLORS[1])]:
        rows=run("design",.5,"staffed_assumption",fleet)
        bars=dispatch.barh(np.arange(4)+(fleet-1.5)*.34,[r["call_to_delivery_min"] for r in rows],
                           .32,color=color,label=f"{fleet} aircraft")
        dispatch.bar_label(bars,fmt="%.0f",padding=3,fontsize=8)
    dispatch.set(yticks=range(4),yticklabels=["NGO 20 km","Urgent blood 10 km","Clinic 15 km","NGO 20 km"],
                 xlabel="Minutes from request to handover",xlim=(0,180))
    dispatch.invert_yaxis()
    dispatch.legend(loc="lower right")
    save(fig,"pilot-network.png")


if __name__ == "__main__":
    main()
