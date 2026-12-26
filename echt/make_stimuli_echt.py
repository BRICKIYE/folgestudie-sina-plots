"""Stimuli fuer die Folgestudie: echte offene Daten vs. Rekonstruktion nach Elhamdadi & Wilmer (2026).

Rekonstruktion = gleichmaessig verteilte Quantile einer Normalverteilung mit Mittelwert und SD
der echten Daten; wo die Werte die Skalengrenzen verletzen, wird wie im Original Schiefe
eingefuehrt (Skew-Normal mit der kleinsten Schiefe, bei der alle Werte in den Grenzen liegen).
Anzahl, Mittelwert und SD sind in beiden Versionen pro Gruppe identisch.
"""
import json
import numpy as np
import pandas as pd
from scipy.stats import skewnorm

src = open("../make_stimuli.py", encoding="utf-8").read().split("kennwerte = {}")[0]
exec(src)  # liefert zeichne(), auf_kennwerte()


def rekonstruktion(y, lo, hi):
    n, m, sd = len(y), y.mean(), y.std(ddof=1)
    p = (np.arange(1, n + 1) - 0.5) / n
    best = None
    for a in [0] + [s * k for k in np.arange(0.25, 20.01, 0.25) for s in (1, -1)]:
        x = auf_kennwerte(skewnorm.ppf(p, a), m, sd)
        if x.min() >= lo - 1e-9 and x.max() <= hi + 1e-9:
            return x, a
        viol = max(lo - x.min(), 0) + max(x.max() - hi, 0)
        if best is None or viol < best[0]:
            best = (viol, x, a)
    # Grenzen nicht mit Schiefe allein einhaltbar: abschneiden und neu skalieren, bis stabil
    x, a = best[1], best[2]
    for _ in range(200):
        x = auf_kennwerte(np.clip(x, lo, hi), m, sd)
    return np.clip(x, lo, hi), a


THEMEN = {
    "A_trinkgeld": dict(
        titel="Trinkgeld im Restaurant nach Wochentag", ylabel="Trinkgeld in Dollar",
        gruppen=["Donnerstag", "Samstag", "Sonntag"], ylim=(0, 11), grenzen=(0, np.inf),
        farben=["#D1495B", "#E08E2B", "#4F8A3C"]),
    "B_puls": dict(
        titel="Ruhepuls von Studierenden nach Sporthäufigkeit", ylabel="Puls (Schläge pro Minute)",
        gruppen=["selten", "manchmal", "oft"], ylim=(30, 110), grenzen=(0, np.inf),
        farben=["#3B6FB6", "#2A9D8F", "#7B4FA0"]),
}

tips = pd.read_csv("tips.csv")
daten = {"A_trinkgeld": [tips[tips.day == d].tip.to_numpy(float) for d in ("Thur", "Sat", "Sun")]}
srv = pd.read_csv("MASS_survey.csv", keep_default_na=False, na_values=["NA", ""]).dropna(subset=["Pulse", "Exer"])
daten["B_puls"] = [srv[srv.Exer == e].Pulse.to_numpy(float) for e in ("None", "Some", "Freq")]

info = {}
for thema, cfg in THEMEN.items():
    lo, hi = cfg["grenzen"]
    echt = daten[thema]
    rek = []
    for g, y in zip(cfg["gruppen"], echt):
        x, a = rekonstruktion(y, lo, hi)
        rek.append(x)
        info[f"{thema}/{g}"] = dict(n=len(y), M=round(y.mean(), 3), SD=round(y.std(ddof=1), 3),
                                    M_rek=round(x.mean(), 3), SD_rek=round(x.std(ddof=1), 3),
                                    schiefe=float(a), min_rek=round(x.min(), 2), max_rek=round(x.max(), 2))
    zeichne(thema, cfg, "echt", echt, f"../stimuli_echt/{thema}_echt.png")
    zeichne(thema, cfg, "rek", rek, f"../stimuli_echt/{thema}_rekonstruiert.png")

json.dump(info, open("../stimuli_echt/kennwerte.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in info.items():
    print(k, v)
