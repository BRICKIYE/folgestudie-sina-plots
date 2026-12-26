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
