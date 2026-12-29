# Folgestudie Sina-Plots

Grafiken (Stimuli) für die Folgestudie zu Elhamdadi & Wilmer (2026), HM, Modul Wissenschaftliche Arbeiten lesen und kritisieren.

Die Daten in den Grafiken sind erzeugt, nicht echt.

## Version 2: echte Daten vs. Rekonstruktion (Ordner `echt/`)

- `*_echt.png`: Sina-Plots aus echten, offenen Rohdaten.
- `*_rekonstruiert.png`: dieselben Gruppen, nachgebaut wie bei Elhamdadi & Wilmer (2026) aus Anzahl, Mittelwert und Standardabweichung (gleichmäßige Quantile einer Normalverteilung, Schiefe bzw. Begrenzung auf den Skalenbereich).

Datenquellen:
- Trinkgeld: `tips` (Bryant & Smith, 1995), über seaborn-data bzw. reshape2.
- Ruhepuls: `survey` aus dem R-Paket MASS (Venables & Ripley, 2002), Befragung von Studierenden der University of Adelaide.

Erzeugt mit `echt/make_stimuli_echt.py`.

## Version 3 (final): Erdbeben und Trinkgeld (Ordner `v3/`)

- Erdbeben: `quakes` (R-Paket datasets), Erdbeben vor Fidschi seit 1964; feste Zufallsauswahl von je 100 Beben pro Stärkeklasse.
- Trinkgeld: `tips` (Bryant & Smith, 1995), Samstag und Sonntag.
- Rekonstruktion wie bei Elhamdadi & Wilmer (2026): gleichmäßige Quantile einer Normalverteilung mit Mittelwert und SD der echten Daten; wo nötig Schiefe, damit keine Werte unter 0 entstehen.

Erzeugt mit `v3/make_stimuli_v3.py`.
- Trinkgeld-Update: Beträge mit dem US-Verbraucherpreisindex (CPI-U, Jahresdurchschnitt 1990 = 130,7 → Nov. 2026 = 336,040; Faktor ≈ 2,57) auf Kaufkraft 2026 umgerechnet. Rekonstruktion hier als bei 0 $ abgeschnittene Normalverteilung (statt schiefer Verteilung), Mittelwert und SD exakt gleich.
