"""Finale Stimuli: Erdbeben-Tiefe und Trinkgeld, jeweils echt vs. rekonstruiert (Methode Elhamdadi & Wilmer)."""
import json, numpy as np, pandas as pd
src = open("make_stimuli_echt.py", encoding="utf-8").read().split("THEMEN = {")[0]
exec(src)  # zeichne(), rekonstruktion()
rng = np.random.default_rng(7)
q = pd.read_csv("quakes.csv")
t = pd.read_csv("tips.csv")
THEMEN = {
    "A_erdbeben": dict(titel="Tiefe von Erdbeben vor den Fidschi-Inseln nach Stärke", ylabel="Tiefe in km",
        gruppen=["schwächer (4,0–4,4)", "stärker (ab 4,5)"], ylim=(0, 750), grenzen=(0, np.inf),
        farben=["#3B6FB6", "#D1495B"], fuss="Jeder Punkt = ein Erdbeben · Linie = Gruppendurchschnitt",
        daten=[rng.choice(q[q.mag < 4.5].depth.to_numpy(float), 100, replace=False),
               rng.choice(q[q.mag >= 4.5].depth.to_numpy(float), 100, replace=False)]),
    "B_trinkgeld": dict(titel="Trinkgeld in einem US-Restaurant nach Wochentag", ylabel="Trinkgeld in Dollar",
        gruppen=["Samstag", "Sonntag"], ylim=(0, 11), grenzen=(0, np.inf),
        farben=["#E08E2B", "#2A9D8F"], fuss="Jeder Punkt = ein Tisch · Linie = Tagesdurchschnitt",
        daten=[t[t.day == d].tip.to_numpy(float) for d in ("Sat", "Sun")]),
}
info = {}
for thema, cfg in THEMEN.items():
    rek = []
    for g, y in zip(cfg["gruppen"], cfg["daten"]):
        x, a = rekonstruktion(y, *cfg["grenzen"]); rek.append(x)
        info[f"{thema}/{g}"] = dict(n=len(y), M=round(float(y.mean()),2), SD=round(float(y.std(ddof=1)),2),
            M_rek=round(float(x.mean()),2), SD_rek=round(float(x.std(ddof=1)),2), schiefe=float(a))
    zeichne(thema, cfg, "e", cfg["daten"], f"../stimuli_v3/{thema}_echt.png")
    zeichne(thema, cfg, "r", rek, f"../stimuli_v3/{thema}_rekonstruiert.png")
json.dump(info, open("../stimuli_v3/kennwerte.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in info.items(): print(k, v)
