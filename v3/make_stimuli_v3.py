"""Finale Stimuli: Erdbeben-Tiefe und Trinkgeld, jeweils echt vs. rekonstruiert (Methode Elhamdadi & Wilmer)."""
import json, numpy as np, pandas as pd
src = open("make_stimuli_echt.py", encoding="utf-8").read().split("THEMEN = {")[0]
exec(src)  # zeichne(), rekonstruktion()
from scipy.stats import truncnorm
from scipy.optimize import fsolve
FAKTOR = 336.040 / 130.7  # US-Verbraucherpreisindex (CPI-U): Nov. 2026 / Jahresdurchschnitt 1990
def rek_abgeschnitten(y, lo=0.0):
    """Normalverteilung, unten bei lo abgeschnitten; Mittelwert und SD exakt wie die echten Daten."""
    n, m, sd = len(y), y.mean(), y.std(ddof=1)
    def f(v):
        d = truncnorm((lo - v[0]) / v[1], np.inf, loc=v[0], scale=v[1]); return [d.mean() - m, d.std() - sd]
    mu, s = fsolve(f, [m, sd])
    x = truncnorm.ppf((np.arange(1, n + 1) - 0.5) / n, (lo - mu) / s, np.inf, loc=mu, scale=s)
    return np.clip(auf_kennwerte(x, m, sd), lo, None), 0.0
rng = np.random.default_rng(7)
q = pd.read_csv("quakes.csv")
t = pd.read_csv("tips.csv")
THEMEN = {
    "A_erdbeben": dict(titel="Tiefe von Erdbeben vor den Fidschi-Inseln nach Stärke", ylabel="Tiefe in km",
        gruppen=["schwächer (4,0–4,4)", "stärker (ab 4,5)"], ylim=(0, 750), grenzen=(0, np.inf),
        farben=["#3B6FB6", "#D1495B"], fuss="Jeder Punkt = ein Erdbeben · Linie = Gruppendurchschnitt",
        daten=[rng.choice(q[q.mag < 4.5].depth.to_numpy(float), 100, replace=False),
               rng.choice(q[q.mag >= 4.5].depth.to_numpy(float), 100, replace=False)]),
    "B_trinkgeld": dict(titel="Trinkgeld in einem US-Restaurant nach Wochentag", ylabel="Trinkgeld in Dollar (Kaufkraft 2026)",
        gruppen=["Samstag", "Sonntag"], ylim=(0, 28), grenzen=(0, np.inf), methode="abgeschnitten",
        farben=["#E08E2B", "#2A9D8F"], fuss="Jeder Punkt = ein Tisch · Linie = Tagesdurchschnitt",
        daten=[np.round(t[t.day == d].tip.to_numpy(float) * FAKTOR, 2) for d in ("Sat", "Sun")]),
}
info = {}
for thema, cfg in THEMEN.items():
    rek = []
    for g, y in zip(cfg["gruppen"], cfg["daten"]):
        x, a = (rek_abgeschnitten(y, cfg["grenzen"][0]) if cfg.get("methode") == "abgeschnitten" else rekonstruktion(y, *cfg["grenzen"])); rek.append(x)
        info[f"{thema}/{g}"] = dict(n=len(y), M=round(float(y.mean()),2), SD=round(float(y.std(ddof=1)),2),
            M_rek=round(float(x.mean()),2), SD_rek=round(float(x.std(ddof=1)),2), schiefe=float(a))
    zeichne(thema, cfg, "e", cfg["daten"], f"../stimuli_v3/{thema}_echt.png")
    zeichne(thema, cfg, "r", rek, f"../stimuli_v3/{thema}_rekonstruiert.png")
json.dump(info, open("../stimuli_v3/kennwerte.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in info.items(): print(k, v)
