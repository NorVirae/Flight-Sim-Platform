"""Independent mission-energy reconstruction from Vector's 3 December 2026 report."""
import csv
import math
from pathlib import Path

from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs_quiver_pilot"
EMPTY_KG = 20.48
MTOW_KG = 25
# Arrow's 7 December charger cross-check recommends ESC / 0.92 for Longshot.
# Log 115 ended at the land stage with 1,881 Wh on the ESC counter.
ESC_FRACTION = 0.92
NEW_WH = 1881 / ESC_FRACTION
RESERVE = 0.20
RANCH_RHO = 1.18
MEASURED_SPEED = 9.46
# Log number, fitted mass and pack-side W from report section 1.
FLIGHTS = [(103, 20.94, 2884), (105, 24.96, 3907), (107, 17.21, 2166),
           (111, 20.48, 2557 / ESC_FRACTION), (115, 24.98, 3533 / ESC_FRACTION)]


def shaft(mass, speed, rho, inflow):
    weight = mass * 9.81
    drag = weight * (0.0092 * speed + 0.00006 * speed**2) * rho / RANCH_RHO
    thrust = math.hypot(weight, drag)
    hover_vi_sq = thrust / (2 * rho * 1.17)
    half_speed_sq = (inflow * speed)**2 / 2
    vi = hover_vi_sq / math.sqrt(math.hypot(half_speed_sq, hover_vi_sq) + half_speed_sq)
    return 1.15 * thrust * vi + drag * speed


def efficiency(inflow):
    samples = [(shaft(m, MEASURED_SPEED, RANCH_RHO, inflow), w - 60) for _, m, w in FLIGHTS]
    return sum(x*x for x, y in samples) / sum(x*y for x, y in samples)


def hover_constraint(inflow):
    eta = efficiency(inflow)
    return (shaft(20.94, 0, RANCH_RHO, inflow) + 60*eta
            - 1.10 * (shaft(20.94, MEASURED_SPEED, RANCH_RHO, inflow) + 60*eta))


INFLOW = brentq(hover_constraint, 0, 3)
ETA = efficiency(INFLOW)


def watts(mass, speed, rho):
    return shaft(mass, speed, rho, INFLOW) / ETA + 60


def terminal(mass, rho, height, hold_s):
    # Descent is costed at hover. Vertical climb adds potential energy.
    seconds = hold_s + height / 2.5 + height / 1.5
    energy = (watts(mass, 0, rho)*seconds + mass*9.81*height/ETA) / 3600
    return seconds / 60, energy


def write_csv(name, rows):
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def baseline():
    records = []
    for mode, wind, published in [('round trip', 0, 7.40), ('round trip', 5, 5.74),
                                  ('one way', 0, 13.89), ('one way', 5, 8.10)]:
        mass = EMPTY_KG + 4.5
        # Single takeoff/landing for the round trip; delivery hover while loaded.
        # The one-way hop only includes departure and arrival holds.
        if mode == 'one way':
            overhead = terminal(mass, RANCH_RHO, 60, 50)[1]
        else:
            overhead = ((watts(mass, 0, RANCH_RHO)*(30+24+60)
                         + mass*9.81*60/ETA + watts(EMPTY_KG, 0, RANCH_RHO)*(20+40))/3600)
        wh_per_km = watts(mass, 12, RANCH_RHO)*1.25/(3.6*(12-wind))
        if mode == 'round trip':
            wh_per_km += watts(EMPTY_KG, 12, RANCH_RHO)*1.25/(3.6*(12+wind))
        radius = (NEW_WH*(1-RESERVE)-overhead)/wh_per_km
        records.append(dict(mode=mode, wind_mps=wind, published_km=published,
                            reconstructed_km=round(radius, 3), difference_pct=round(100*(radius/published-1), 2)))
    write_csv("baseline.csv", records)
    write_csv("calibration.csv", [dict(log=n, mass_kg=m, measured_W=w,
              fitted_W=round(watts(m, MEASURED_SPEED, RANCH_RHO),1)) for n,m,w in FLIGHTS])
    return records


if __name__ == "__main__":
    for row in baseline():
        print(row)
