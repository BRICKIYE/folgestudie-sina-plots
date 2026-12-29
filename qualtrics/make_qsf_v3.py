"""Baut die Qualtrics-Importdatei (.qsf) fuer die Folgestudie."""
import base64, io, json
from PIL import Image

SID = "SV_9sINM2HAAs4RwcS"
RS = "RS_6LionOkhmyWAW6q"
OWNER = "UR_1DwF6oBYguNLYiw"


BASE = "https://raw.githubusercontent.com/BRICKIYE/folgestudie-sina-plots/3164ee201023136875c7062fdde0b3c2104c86bc/v3/"
IMG = {"A_rek": BASE + "A_erdbeben_rekonstruiert.png", "A_echt": BASE + "A_erdbeben_echt.png",
       "B_rek": BASE + "B_trinkgeld_rekonstruiert.png", "B_echt": BASE + "B_trinkgeld_echt.png"}

INTRO = {
    "A": "Vor den Fidschi-Inseln im Pazifik werden seit 1964 Erdbeben gemessen. Die Grafik zeigt, wie tief unter der Erde "
         "200 dieser Erdbeben entstanden sind, getrennt nach schwächeren und stärkeren Beben. Jeder Punkt steht für ein Erdbeben, "
         "die schwarze Linie für den Durchschnitt der Gruppe.",
    "B": "In einem Restaurant in den USA hat eine Bedienung Anfang 1990 das Trinkgeld an jedem ihrer Tische notiert. Die Beträge "
         "sind auf heutige Kaufkraft umgerechnet. Die Grafik zeigt das Trinkgeld pro Tisch, getrennt nach Samstag und Sonntag. "
         "Jeder Punkt steht für einen Tisch, die schwarze Linie für den Tagesdurchschnitt.",
}
LESE = {
    "A": ("Welche Erdbeben sind im Durchschnitt tiefer unter der Erde entstanden?", ["die schwächeren (Stärke 4,0–4,4)", "die stärkeren (Stärke ab 4,5)"]),
    "B": ("An welchem Tag war das Trinkgeld im Durchschnitt höher?", ["Samstag", "Sonntag"]),
}

questions = []
qn = [0]


def qid():
    qn[0] += 1
    return f"QID{qn[0]}"


def force(on=True):
    return {"Settings": {"ForceResponse": "ON", "ForceResponseType": "ON", "Type": "None"}} if on \
        else {"Settings": {"ForceResponse": "OFF", "Type": "None"}}


def strip(html):
    import re
    return re.sub("<[^>]+>", " ", html)[:90].strip()


def db(tag, html):
    q = qid()
    questions.append({"QuestionText": html, "DataExportTag": tag, "QuestionType": "DB", "Selector": "TB",
                      "Configuration": {"QuestionDescriptionOption": "UseText"}, "QuestionDescription": strip(html),
                      "ChoiceOrder": [], "Validation": {"Settings": {"Type": "None"}}, "Language": [], "QuestionID": q})
    return q


def mc(tag, html, opts, req=True):
    q = qid()
    questions.append({"QuestionText": html, "DataExportTag": tag, "QuestionType": "MC", "Selector": "SAVR",
                      "SubSelector": "TX", "Configuration": {"QuestionDescriptionOption": "UseText"},
                      "QuestionDescription": strip(html),
                      "Choices": {str(i + 1): {"Display": o} for i, o in enumerate(opts)},
                      "ChoiceOrder": [str(i + 1) for i in range(len(opts))], "Validation": force(req),
                      "Language": [], "NextChoiceId": len(opts) + 1, "NextAnswerId": 1, "QuestionID": q})
    return q


def te(tag, html, ml=False):
    q = qid()
    questions.append({"QuestionText": html, "DataExportTag": tag, "QuestionType": "TE",
                      "Selector": "ML" if ml else "SL",
                      "Configuration": {"QuestionDescriptionOption": "UseText"}, "QuestionDescription": strip(html),
                      "Validation": force(False), "Language": [], "DefaultChoices": False,
                      "SearchSource": {"AllowFreeResponse": "false"}, "QuestionID": q})
    return q


def slider(tag, html):
    q = qid()
    questions.append({"QuestionText": html, "DataExportTag": tag, "QuestionType": "Slider", "Selector": "HSLIDER",
                      "Configuration": {"QuestionDescriptionOption": "UseText", "CSSliderMin": 0, "CSSliderMax": 100,
                                        "GridLines": 10, "SnapToGrid": False, "NumDecimals": "0", "ShowValue": True,
                                        "CustomStart": False, "NotApplicable": False, "MobileFirst": True},
                      "QuestionDescription": strip(html),
                      "Choices": {"1": {"Display": "<strong>vertrauenswürdig</strong><br><small>Ich würde den Ergebnissen glauben.</small>"},
                                  "2": {"Display": "<strong>echt</strong><br><small>Die Punkte sehen aus wie wirklich gemessene Daten.</small>"},
                                  "3": {"Display": "<strong>genau</strong><br><small>Die Daten wirken sorgfältig und präzise erhoben.</small>"}},
                      "ChoiceOrder": [1, 2, 3],
                      "Labels": {"1": {"Display": "überhaupt nicht"}, "2": {"Display": "teilweise"},
                                 "3": {"Display": "sehr"}},
                      "Validation": force(True), "Language": [], "NextChoiceId": 4, "NextAnswerId": 1,
                      "QuestionID": q})
    return q


def bild(key):
    return f'<p><img src="{IMG[key]}" width="700" alt="Grafik"></p>'


PB = {"Type": "Page Break"}


def bl(name):
    return "BL_" + (name + "0" * 15)[:15]

blocks = {}

# Begruessung
q_intro = db("begruessung",
             "<p>Hallo und danke, dass du mitmachst!</p><p>In dieser kurzen Umfrage siehst du zwei Grafiken mit "
             "Daten und beantwortest jeweils ein paar Fragen dazu. Das dauert etwa 5 Minuten. "
             "Die Teilnahme ist freiwillig und anonym, und du kannst jederzeit abbrechen. Die Umfrage ist Teil einer "
             "Studienarbeit an der Hochschule München.</p>")
q_cons = mc("einwilligung", "Bist du mindestens 18 Jahre alt und möchtest an der Umfrage teilnehmen?",
            ["Ja, ich möchte teilnehmen", "Nein"])
blocks[bl("begruessung")] = ("Begrüßung", [q_intro, q_cons])

for key in ["A_rek", "A_echt", "B_rek", "B_echt"]:
    t = key[0]
    frage, opts = LESE[t]
    q1 = mc(f"{key}_lesen", f"<p>{INTRO[t]}</p>{bild(key)}<p><strong>{frage}</strong></p>", opts)
    q2 = slider(key, f"{bild(key)}<p><strong>Ich halte diese Grafik für …</strong></p>")
    q3 = te(f"{key}_warum", "Erkläre in ein bis zwei Sätzen, warum du die Grafik so bewertet hast. (freiwillig)", ml=True)
    blocks[bl(key.replace('_', '') + 'grafik')] = (key, [q1, PB, q2, q3])

qa = te("alter", "Wie alt bist du?")
qg = mc("geschlecht", "Welchem Geschlecht ordnest du dich zu?", ["weiblich", "männlich", "divers", "möchte ich nicht angeben"], req=False)
qac = mc("aufmerksamkeit", "Wie oft schaust du dir Grafiken in den Nachrichten genauer an? Wenn du diese Frage aufmerksam liest, "
          "wähle bitte <strong>keine</strong> der Antworten aus und klicke einfach weiter.",
          ["fast nie", "manchmal", "oft", "sehr oft"], req=False)
qs = mc("statistik", "Wie viel Erfahrung hast du mit Statistik?",
        ["kaum oder keine", "etwas, aber weniger als ein ganzer Kurs", "ungefähr ein Kurs", "zwei oder mehr Kurse"], req=False)
qz = te("ziel", "Was glaubst du, worum es in dieser Umfrage ging? (freiwillig)")
blocks[bl("angaben")] = ("Angaben zur Person", [qa, qg, qac, qs, qz])

qe = db("aufloesung",
        "<p><strong>Vielen Dank für deine Teilnahme!</strong></p><p>Zur Auflösung: Du hast eine Grafik mit echten, gemessenen "
        "Daten gesehen und eine Grafik, deren Punkte wir nur aus Anzahl, Mittelwert und Streuung der echten Daten berechnet haben. "
        "So wird es oft gemacht, wenn die Rohdaten einer Studie nicht veröffentlicht sind. Wir untersuchen, ob echte Daten "
        "vertrauenswürdiger wirken als solche Rekonstruktionen.</p><p>Quellen: Erdbeben vor Fidschi (Datensatz quakes, R) und "
        "Trinkgeld-Daten von Bryant &amp; Smith (1995), mit dem US-Verbraucherpreisindex auf 2026 umgerechnet.</p>"
        "<p>Bitte erzähl anderen möglichen Teilnehmenden noch nichts davon. Klicke auf Weiter, um deine Antworten abzuschicken.</p>")
blocks[bl("abschluss")] = ("Abschluss", [qe])

bid = {desc: b for b, (desc, _) in blocks.items()}

bl_payload = {}
for i, (b, (desc, items)) in enumerate(blocks.items()):
    bl_payload[str(i)] = {"Type": "Default" if i == 0 else "Standard", "Description": desc, "ID": b,
                          "BlockElements": [e if isinstance(e, dict) else {"Type": "Question", "QuestionID": e} for e in items],
                          "Options": {"BlockLocking": "false", "RandomizeQuestions": "false", "BlockVisibility": "Expanded"}}
bl_payload[str(len(blocks))] = {"Type": "Trash", "Description": "Trash / Unused Questions", "ID": bl("trash"),
                                "BlockElements": []}

fl = [0]


def f():
    fl[0] += 1
    return f"FL_{fl[0] + 1}"


def blk(desc):
    return {"Type": "Standard" if desc != "Begrüßung" else "Block", "ID": bid[desc], "FlowID": f(), "Autofill": []}


BED = {1: ("A_rek", "B_echt"), 2: ("B_echt", "A_rek"), 3: ("A_echt", "B_rek"), 4: ("B_rek", "A_echt")}
groups = []
for k, (x, y) in BED.items():
    groups.append({"Type": "Group", "FlowID": f(), "Description": f"Bedingung {k}", "Flow": [
        {"Type": "EmbeddedData", "FlowID": f(), "EmbeddedData": [
            {"Description": "Bedingung", "Type": "Custom", "Field": "Bedingung", "VariableType": "String",
             "DataVisibility": [], "AnalyzeText": False, "Value": str(k)}]},
        blk(x), blk(y)]})

flow = [
    blk("Begrüßung"),
    {"Type": "Branch", "FlowID": f(), "Description": "Neue Verzweigung", "BranchLogic": {"0": {"0": {
        "LogicType": "Question", "QuestionID": q_cons, "QuestionIsInLoop": "no",
        "ChoiceLocator": f"q://{q_cons}/SelectableChoice/2", "Operator": "Selected",
        "QuestionIDFromLocator": q_cons, "LeftOperand": f"q://{q_cons}/SelectableChoice/2", "Type": "Expression",
        "Description": "Einwilligung: Nein ist ausgewählt"}, "Type": "If"}, "Type": "BooleanExpression"},
     "Flow": [{"Type": "EndSurvey", "FlowID": f()}]},
    {"Type": "BlockRandomizer", "FlowID": f(), "SubSet": 1, "EvenPresentation": True, "Flow": groups},
    blk("Angaben zur Person"),
    blk("Abschluss"),
]

so = {"BackButton": "false", "SaveAndContinue": "true", "SurveyProtection": "PublicSurvey",
      "BallotBoxStuffingPrevention": "true", "NoIndex": "Yes", "SecureResponseFiles": "true",
      "SurveyExpiration": "None", "SurveyTermination": "DefaultMessage", "Header": "", "Footer": "",
      "ProgressBarDisplay": "Text", "PartialData": "+1 week", "ValidationMessage": "", "PreviousButton": "",
      "NextButton": "", "SurveyTitle": "Umfrage zu Grafiken", "SkinLibrary": "qualtricsxm7fxdhqvwk",
      "SkinType": "component", "Skin": {"brandingId": None, "templateId": "*simple", "overrides": None},
      "NewScoring": 1, "SurveyLanguage": "DE", "ActiveResponseSet": RS}

elements = [
    {"SurveyID": SID, "Element": "BL", "PrimaryAttribute": "Survey Blocks", "SecondaryAttribute": None,
     "TertiaryAttribute": None, "Payload": bl_payload},
    {"SurveyID": SID, "Element": "FL", "PrimaryAttribute": "Survey Flow", "SecondaryAttribute": None,
     "TertiaryAttribute": None, "Payload": {"Type": "Root", "FlowID": "FL_1", "Flow": flow,
                                            "Properties": {"Count": fl[0] + 1}}},
    {"SurveyID": SID, "Element": "SO", "PrimaryAttribute": "Survey Options", "SecondaryAttribute": None,
     "TertiaryAttribute": None, "Payload": so},
    {"SurveyID": SID, "Element": "RS", "PrimaryAttribute": RS, "SecondaryAttribute": "Default Response Set",
     "TertiaryAttribute": None, "Payload": None},
    {"SurveyID": SID, "Element": "QC", "PrimaryAttribute": "Survey Question Count",
     "SecondaryAttribute": str(len(questions)), "TertiaryAttribute": None, "Payload": None},
]
for q in questions:
    elements.append({"SurveyID": SID, "Element": "SQ", "PrimaryAttribute": q["QuestionID"],
                     "SecondaryAttribute": q["QuestionDescription"], "TertiaryAttribute": None, "Payload": q})

qsf = {"SurveyEntry": {"SurveyID": SID, "SurveyName": "Folgestudie Erdbeben und Trinkgeld", "SurveyDescription": None,
                       "SurveyOwnerID": OWNER, "SurveyBrandID": "qualtricsxm7fxdhqvwk", "DivisionID": None,
                       "SurveyLanguage": "DE", "SurveyActiveResponseSet": RS, "SurveyStatus": "Inactive",
                       "SurveyStartDate": "0000-00-00 00:00:00", "SurveyExpirationDate": "0000-00-00 00:00:00",
                       "SurveyCreationDate": "2026-12-26 13:04:21", "CreatorID": OWNER,
                       "LastModified": "2026-12-26 13:10:00", "LastAccessed": "0000-00-00 00:00:00",
                       "LastActivated": "0000-00-00 00:00:00", "Deleted": None},
       "SurveyElements": elements}

s = json.dumps(qsf, ensure_ascii=False)
open("Folgestudie_v3.qsf", "w", encoding="utf-8").write(s)
print(len(questions), "Fragen,", len(s.encode()), "Bytes, Bloecke:", list(blocks))
