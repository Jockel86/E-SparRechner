import datetime
import html
import re
from html.parser import HTMLParser
import requests
import streamlit as st

try:
  from fpdf import FPDF  # Paket: fpdf2
except ImportError:
  FPDF = None

st.set_page_config(
    page_title="E-Auto Ersparnisrechner", page_icon="⚡", layout="centered"
)

# Aussehen: fürs Handy gebaut, auf dem PC mittig als schmale Spalte
st.markdown(
    """
<style>
:root {--tinte: #10231f; --leise: #5b6b66; --grund: #eef2f0; --feld: #f3f6f5;
       --petrol: #0b3b36; --limette: #c9f558; --koralle: #ffb38a;}
html {color-scheme: light;}
/* Grundfläche: immer hell, auch wenn das Handy im Dunkelmodus ist */
.stApp, [data-testid="stMain"] {background: var(--grund) !important;}
.stApp, .stApp p, .stApp label, .stApp input, .stApp h2, .kopf, .held,
.posten {
  color: var(--tinte); font-family: -apple-system, "SF Pro Display",
  "Segoe UI", Roboto, sans-serif !important;}
header[data-testid="stHeader"] {display: none;}
.block-container {max-width: 30rem; padding: 1.1rem 1rem 6rem;}
[data-testid="stCaptionContainer"] p {color: var(--leise) !important;}
.kopf {display: flex; justify-content: space-between; align-items: baseline;
       font-weight: 700; font-size: clamp(.9rem, 4.2vw, 1.05rem);
       white-space: nowrap; gap: .5rem;}
.kopf small {font-weight: 400; color: var(--leise); font-size: .75rem;}

/* Ergebnis: bleibt beim Scrollen oben stehen */
.st-key-ergebnis, div:has(> .st-key-ergebnis) {
  position: sticky; top: 1rem; z-index: 50;}
/* Verdeckt, was beim Scrollen oberhalb der grünen Karte durchscheint */
.st-key-ergebnis::before {content: ""; position: absolute; z-index: -1;
  top: -5rem; bottom: 50%; left: -1rem; right: -1rem;
  background: var(--grund);}
[data-testid="stElementContainer"]:has(.kopf) {position: relative; z-index: 60;}
[data-testid="stMarkdownContainer"]:has(> .kopf, > .held, > .posten) {
  margin-bottom: 0 !important;}
.held {background: var(--petrol) !important; color: #fff; border-radius: 24px;
       padding: .8rem 1.35rem .9rem;
       box-shadow: 0 10px 28px rgba(11,59,54,.28);}
.held .klein {font-size: .9rem; color: #c4d6d1;}
.held .gross {font-size: 2.6rem; font-weight: 700; line-height: 1.15;
              letter-spacing: -.035em; color: var(--limette);
              font-variant-numeric: tabular-nums;}
.held.teurer .gross {color: var(--koralle);}

/* Karten */
[class*="st-key-karte"] {background: #fff; border-radius: 24px;
                         padding: 1.15rem 1.15rem 1.25rem;}
.stApp h2 {font-size: 1.1rem !important; font-weight: 700; padding: 0 0 .35rem !important;
           letter-spacing: -.01em;}
[data-testid="stHeaderActionElements"] {display: none;}
[data-testid="stWidgetLabel"] p {font-size: .85rem; color: var(--leise);}

/* Felder nebeneinander, auch auf schmalen Handys */
[data-testid="stHorizontalBlock"] {flex-wrap: nowrap !important; gap: .7rem;}
[data-testid="stColumn"] {min-width: 0 !important;}

/* Eingabefelder. Schrift ab 16px, sonst zoomt das iPhone beim Tippen */
[data-testid="stNumberInputContainer"], [data-baseweb="input"],
[data-baseweb="base-input"], [data-testid="stTextInputRootElement"] {
  background: var(--feld) !important; border-radius: 14px !important;
  border-color: transparent !important; height: auto !important;}
[data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within {
  box-shadow: 0 0 0 2px var(--petrol) !important;}
.stApp input:not([type="radio"]):not([type="checkbox"]) {
  font-size: 1.12rem !important; font-weight: 600; min-height: 3rem;
  background: transparent !important; color: var(--tinte) !important;
  -webkit-text-fill-color: var(--tinte); caret-color: var(--petrol);}
[data-testid="stNumberInput"] button,
[data-testid="InputInstructions"] {display: none !important;}

/* Auswahl als Umschalter */
[data-testid="stElementContainer"]:has([data-testid="stRadio"]),
[data-testid="stRadio"] {width: 100% !important;}
[role="radiogroup"] {display: grid !important; grid-auto-flow: column;
  grid-auto-columns: 1fr; gap: 0 !important; background: var(--feld);
  border-radius: 14px; padding: 4px; width: 100%;}
[role="radiogroup"] label {display: flex !important; width: 100%;
  justify-content: center; margin: 0 !important;
  padding: 0 !important; min-height: 2.75rem; border-radius: 11px;
  align-items: center; cursor: pointer;}
[role="radiogroup"] label > div:first-child,
[role="radiogroup"] label div:has(+ [data-testid="stMarkdownContainer"]) {
  display: none !important;}
[role="radiogroup"] label p {font-size: .95rem; font-weight: 600;
  color: var(--leise); white-space: nowrap;}
[role="radiogroup"] label:has(input:checked) {background: var(--petrol);}
[role="radiogroup"] label:has(input:checked) p {color: #fff;}
[role="radiogroup"] label:has(input:focus-visible) {
  outline: 2px solid var(--petrol); outline-offset: 2px;}

/* Schalter */
.st-key-karte_extras {gap: .4rem !important;}
[data-testid="stCheckbox"] label {min-height: 2.5rem; align-items: center;}
[data-testid="stCheckbox"] label p {font-size: 1rem; color: var(--tinte);}
[data-testid="stCheckbox"] label > div:first-of-type {background: #c3cecb;}
[data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type {
  background: var(--petrol) !important;}

/* PDF-Knopf */
[data-testid="stDownloadButton"] button {width: 100%; min-height: 3.3rem;
  border-radius: 18px; border: none !important;
  background: var(--petrol) !important;}
[data-testid="stDownloadButton"] button p {color: #fff; font-weight: 600;
  font-size: 1.05rem;}
[data-testid="stElementContainer"]:has([data-testid="stDownloadButton"]),
[data-testid="stDownloadButton"] {width: 100% !important;}

/* Kostenvergleich */
.posten {margin-top: .35rem;} .posten + .posten {margin-top: 1.2rem;}
.zeile {display: flex; justify-content: space-between; gap: 1rem;
        font-variant-numeric: tabular-nums;}
.zeile span:last-child {white-space: nowrap;}
.zeile.haupt {font-weight: 700; font-size: 1.05rem;}
.zeile.neben {font-size: .88rem; color: var(--leise); padding-top: .2rem;}
.balken {height: 12px; border-radius: 6px; background: var(--feld);
         margin: .4rem 0 .3rem;}
.balken div {height: 100%; border-radius: 6px; min-width: 6px;}
</style>
""",
    unsafe_allow_html=True,
)

# ADAC-Monatsmittel in €/Liter: (Super E10, Diesel)
# Reserve, falls die ADAC-Seite nicht erreichbar ist. Neue Monate holt sich
# die App selbst, siehe adac_monatspreise().
MONATSPREISE = {
    "2025-12": (1.653, 1.598),
    "2026-01": (1.739, 1.692),
    "2026-02": (1.760, 1.722),
    "2026-03": (2.022, 2.164),
    "2026-04": (2.109, 2.263),
    "2026-05": (1.983, 1.991),
    "2026-06": (1.870, 1.818),
    "2026-07": (2.099, 2.097),
    "2026-08": (2.145, 2.223),
    "2026-09": (2.266, 2.386),
    "2026-10": (2.114, 2.261),
    "2026-11": (1.939, 2.170),
}
MONATE = [
    "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
    "August", "September", "Oktober", "November", "Dezember",
]
STANDARD_VERBRAUCH = {"Benzin": 7.5, "Diesel": 6.0}
HEUTE = "Heute"
PREISQUELLEN = {HEUTE: 0, "3 Mon.": 3, "6 Mon.": 6, "12 Mon.": 12}


def zahl(wert, stellen=2):
  """Deutsches Zahlenformat: 1234.5 -> 1.234,50"""
  text = f"{wert:,.{stellen}f}"
  return text.replace(",", "X").replace(".", ",").replace("X", ".")


class TabellenLeser(HTMLParser):
  """Sammelt alle Tabellenzeilen einer Seite als Listen von Zelltexten."""

  def __init__(self):
    super().__init__()
    self.zeilen = []
    self.in_zelle = False

  def handle_starttag(self, tag, attrs):
    if tag == "tr":
      self.zeilen.append([])
    elif tag in ("td", "th") and self.zeilen:
      self.zeilen[-1].append("")
      self.in_zelle = True

  def handle_endtag(self, tag):
    if tag in ("td", "th"):
      self.in_zelle = False

  def handle_data(self, data):
    if self.in_zelle:
      self.zeilen[-1][-1] += data


def adac_tabelle_lesen(seite):
  """Liest {"2026-01": (E10, Diesel), ...} aus der ADAC-Tabelle."""
  leser = TabellenLeser()
  leser.feed(seite)
  gefunden = {"Super E10": {}, "Diesel": {}}
  jahr = None
  for zellen in leser.zeilen:
    zellen = [" ".join(z.split()) for z in zellen]
    kopf = zellen[0] if zellen else ""
    treffer = re.fullmatch(r"Kraftstoffpreisentwicklung (\d{4})", kopf)
    if treffer:
      jahr = treffer.group(1)
    elif jahr and kopf in gefunden and len(zellen) >= 13:
      for monat, zelle in enumerate(zellen[1:13], start=1):
        if not re.fullmatch(r"\d+[.,]\d+", zelle):
          continue  # Monat noch leer
        preis = float(zelle.replace(",", "."))
        if preis > 10:  # ältere Jahre stehen in Cent
          preis /= 100
        if 0.8 < preis < 4:
          gefunden[kopf][f"{jahr}-{monat:02d}"] = round(preis, 3)
  e10, diesel = gefunden["Super E10"], gefunden["Diesel"]
  return {m: (e10[m], diesel[m]) for m in e10 if m in diesel}


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def adac_monatspreise():
  """Alle 6 Stunden frisch vom ADAC, leer wenn nicht erreichbar."""
  try:
    response = requests.get(
        "https://www.adac.de/verkehr/tanken-kraftstoff-antrieb/deutschland/"
        "kraftstoffpreisentwicklung/",
        headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "de"},
        timeout=6,
    )
    response.raise_for_status()
    return adac_tabelle_lesen(response.text)
  except (requests.RequestException, ValueError, TypeError):
    return {}


def monatspreise():
  """Feste Werte, ergänzt und überschrieben durch die vom ADAC."""
  return {**MONATSPREISE, **adac_monatspreise()}


def historischer_schnitt(sorte, anzahl_monate):
  """Durchschnitt der letzten Monate und die tatsächlich genutzte Anzahl."""
  spalte = 1 if sorte == "Diesel" else 0
  alle = monatspreise()
  preise = [alle[m][spalte] for m in sorted(alle)[-anzahl_monate:]]
  return round(sum(preise) / len(preise), 2), len(preise)


def pdf_erstellen(titel, ergebnis_text, betrag, unterzeile, seiten, eingaben):
  """Eine A4-Seite zum Ausdrucken, viel Weiß und wenig Druckerfarbe."""
  pdf = FPDF(format="A4")
  pdf.core_fonts_encoding = "windows-1252"  # für das €-Zeichen
  pdf.set_margins(22, 20, 22)
  pdf.set_auto_page_break(False)
  pdf.add_page()
  breite = pdf.epw

  def text(inhalt, groesse, fett=False, farbe=(16, 35, 31), hoehe=7,
           rechts=None):
    pdf.set_text_color(*farbe)
    pdf.set_font("Helvetica", "B" if fett else "", groesse)
    # Zeichen, die die PDF-Schrift nicht kennt (z.B. Emojis), weglassen
    sauber = inhalt.encode("cp1252", "ignore").decode("cp1252")
    sauber = " ".join(sauber.split())
    if rechts is None:
      pdf.multi_cell(breite, hoehe, sauber, align="L",
                     new_x="LMARGIN", new_y="NEXT")
    else:
      pdf.cell(breite * .65, hoehe, sauber)
      pdf.cell(breite * .35, hoehe, rechts, align="R",
               new_x="LMARGIN", new_y="NEXT")

  leise = (91, 107, 102)
  text("E-Auto vs. Verbrenner", 20, True, hoehe=10)
  text(f"Auswertung: {titel[:80]}", 12, farbe=leise)
  pdf.ln(9)
  text(ergebnis_text, 12, farbe=leise)
  text(betrag, 36, True, (11, 59, 54), hoehe=16)
  text(unterzeile, 12, farbe=leise)
  pdf.ln(10)

  text("Kostenvergleich", 14, True, hoehe=9)
  groesster = max([summe for _, summe, _, _ in seiten] + [0.01])
  for name, summe, farbe, teile in seiten:
    pdf.ln(2)
    text(name, 12, True, rechts=f"{zahl(summe)} €")
    pdf.set_fill_color(*farbe)
    pdf.rect(pdf.l_margin, pdf.y + 1,
             max(1.0, max(0.0, summe) / groesster * breite), 3.5, "F")
    pdf.ln(6)
    for teil, wert in teile:
      text(teil, 11, farbe=leise, rechts=f"{zahl(wert)} €")
  pdf.ln(9)

  text("Damit wurde gerechnet", 14, True, hoehe=9)
  pdf.set_draw_color(215, 222, 219)
  for name, wert in eingaben:
    text(name, 11, hoehe=8, rechts=wert)
    pdf.line(pdf.l_margin, pdf.y, pdf.l_margin + breite, pdf.y)

  pdf.set_y(-22)
  text(
      f"Erstellt am {datetime.date.today():%d.%m.%Y}."
      " Entwickelt von Jochen Vortkamp.",
      9, farbe=leise,
  )
  return bytes(pdf.output())


@st.cache_data(ttl=600, show_spinner=False)
def live_preise():
  """Bundesweite Durchschnittspreise, höchstens alle 10 Minuten neu."""
  response = requests.get(
      "https://benzinpreis-aktuell.de/api.v2.php?data=nationwide",
      headers={"User-Agent": "Mozilla/5.0"},
      timeout=5,
  )
  response.raise_for_status()
  daten = response.json()
  preise = {"Benzin": float(daten["e10"]), "Diesel": float(daten["diesel"])}
  if min(preise.values()) <= 0:
    raise ValueError("Unplausibler Preis")
  return preise


def preis_holen():
  """Preis passend zur gewählten Quelle und Sorte ins Preisfeld schreiben."""
  quelle = st.session_state["preisquelle"]
  sorte = st.session_state["sorte"]
  st.session_state["preis_warnung"] = None
  if quelle == HEUTE:
    try:
      preis = round(live_preise()[sorte], 2)
    except (requests.RequestException, KeyError, TypeError, ValueError):
      preis = historischer_schnitt(sorte, 1)[0]
      st.session_state["preisquelle"] = None
      st.session_state["preis_warnung"] = (
          "Tagespreis gerade nicht abrufbar. Eingetragen ist der letzte"
          " Monatsschnitt."
      )
  else:
    preis, anzahl = historischer_schnitt(sorte, PREISQUELLEN[quelle])
    if anzahl < PREISQUELLEN[quelle]:
      st.session_state["preis_warnung"] = (
          f"Es sind erst {anzahl} Monate hinterlegt."
      )
  st.session_state["kraftstoffpreis"] = preis


def sorte_gewechselt():
  neu = st.session_state["sorte"]
  alt = "Benzin" if neu == "Diesel" else "Diesel"
  # Selbst eingetragenen Verbrauch nicht überschreiben
  if st.session_state["verbrauch_verbrenner"] == STANDARD_VERBRAUCH[alt]:
    st.session_state["verbrauch_verbrenner"] = STANDARD_VERBRAUCH[neu]
  if st.session_state["preisquelle"] is None:
    st.session_state["preisquelle"] = HEUTE
  preis_holen()


def preis_von_hand():
  st.session_state["preisquelle"] = None
  st.session_state["preis_warnung"] = None


# Was in der Internetadresse der App gespeichert wird. So kann jeder die Seite
# mit seinen eigenen Werten auf den Home-Bildschirm legen.
URL_ZAHLEN = {  # Kürzel: (Feld, kleinster, größter erlaubter Wert)
    "strom": ("strompreis", 0.0, 5.0),
    "ev": ("verbrauch_ev", 0.1, 200.0),
    "vb": ("verbrauch_verbrenner", 0.0, 100.0),
    "thg_euro": ("thg_wert", 0.0, 10000.0),
    "steuer_euro": ("steuer_wert", 0.0, 10000.0),
}
URL_AUSWAHL = {  # Kürzel: (Feld, {Text in der Adresse: Wert in der App})
    "zeitraum": (
        "zeitraum_modus",
        {"monat": "Monat", "jahr": "Jahr", "gesamt": "Gesamt"},
    ),
    "eingabe": ("eingabe_art", {"kwh": "kWh geladen", "km": "km gefahren"}),
    "sorte": ("sorte", {"benzin": "Benzin", "diesel": "Diesel"}),
    "preis": (
        "preisquelle",
        {"heute": HEUTE, "3": "3 Mon.", "6": "6 Mon.", "12": "12 Mon."},
    ),
    "thg": ("thg_aktiv", {"ja": True, "nein": False}),
    "steuer": ("steuer_aktiv", {"ja": True, "nein": False}),
}


def werte_aus_adresse():
  """Gültige Werte aus der Adresse, alles andere wird ignoriert."""
  werte = {}
  for kuerzel, (feld, auswahl) in URL_AUSWAHL.items():
    text = st.query_params.get(kuerzel)
    if text in auswahl:
      werte[feld] = auswahl[text]
  for kuerzel, (feld, minimum, maximum) in URL_ZAHLEN.items():
    try:
      wert = float(st.query_params.get(kuerzel, ""))
    except ValueError:
      continue
    if minimum <= wert <= maximum:
      werte[feld] = wert
  return werte


def werte_in_adresse():
  """Schreibt alles in die Adresse, was vom Startwert abweicht."""
  standard = {
      **STANDARDWERTE,
      "verbrauch_verbrenner": STANDARD_VERBRAUCH[st.session_state["sorte"]],
  }
  neu = {}
  for kuerzel, (feld, auswahl) in URL_AUSWAHL.items():
    for text, wert in auswahl.items():
      if st.session_state[feld] == wert != standard[feld]:
        neu[kuerzel] = text
  for kuerzel, (feld, _, _) in URL_ZAHLEN.items():
    if st.session_state[feld] != standard[feld]:
      neu[kuerzel] = f"{st.session_state[feld]:g}"
  for kuerzel in [*URL_AUSWAHL, *URL_ZAHLEN]:
    if kuerzel in st.query_params and kuerzel not in neu:
      del st.query_params[kuerzel]
  geaendert = {k: v for k, v in neu.items() if st.query_params.get(k) != v}
  if geaendert:
    st.query_params.update(geaendert)
  return bool(neu)


# Startwerte
heute = datetime.date.today()
erster_start = "kraftstoffpreis" not in st.session_state
STANDARDWERTE = {
    "label_monat": f"{MONATE[heute.month - 1]} {heute.year}",
    "label_jahr": str(heute.year),
    "label_gesamt": "Gesamt",
    "kwh_monat": 250.0,
    "kwh_jahr": 3000.0,
    "kwh_gesamt": 10000.0,
    "zeitraum_modus": "Monat",
    "eingabe_art": "kWh geladen",
    "km_monat": 1250.0,
    "km_jahr": 15000.0,
    "km_gesamt": 50000.0,
    "anzahl_jahre": 2.0,
    "sorte": "Benzin",
    "preisquelle": HEUTE,
    "preis_warnung": None,
    "kraftstoffpreis": 0.0,
    "strompreis": 0.30,
    "verbrauch_ev": 18.0,
    "verbrauch_verbrenner": STANDARD_VERBRAUCH["Benzin"],
    "thg_aktiv": False,
    "thg_wert": 150.0,
    "steuer_aktiv": False,
    "steuer_wert": 120.0,
}
# Das Zurückschreiben sorgt dafür, dass Eingaben erhalten bleiben, auch wenn
# ein Feld zwischendurch ausgeblendet ist.
startwerte = dict(STANDARDWERTE)
if erster_start:
  gespeichert = werte_aus_adresse()
  if gespeichert.get("sorte") == "Diesel":
    startwerte["verbrauch_verbrenner"] = STANDARD_VERBRAUCH["Diesel"]
  startwerte.update(gespeichert)
for name, standard in startwerte.items():
  st.session_state[name] = st.session_state.get(name, standard)
if erster_start:
  preis_holen()
s = st.session_state


st.markdown(
    '<div class="kopf"><span>⚡ E-Auto vs. Verbrenner</span>'
    "<small>von Jochen Vortkamp</small></div>",
    unsafe_allow_html=True,
)
ergebnis = st.container(key="ergebnis")  # wird ganz unten gefüllt

# Zeitraum
with st.container(key="karte_zeitraum"):
  st.header("Zeitraum")
  modus = st.radio(
      "Zeitraum",
      ["Monat", "Jahr", "Gesamt"],
      horizontal=True,
      label_visibility="collapsed",
      key="zeitraum_modus",
  )
  eingabe_art = st.radio(
      "Was kennst du?",
      ["kWh geladen", "km gefahren"],
      horizontal=True,
      key="eingabe_art",
  )
  nach_km = eingabe_art == "km gefahren"
  links, rechts = st.columns([1.35, 1])
  feld = {"Monat": "monat", "Jahr": "jahr", "Gesamt": "gesamt"}[modus]
  # Bei "Gesamt" sind Jahre nur für THG-Quote und Kfz-Steuer nötig
  jahre = {"Monat": 1 / 12, "Jahr": 1.0, "Gesamt": None}[modus]
  zeit_label = links.text_input(
      "Bezeichnung" if modus == "Gesamt" else modus, key=f"label_{feld}"
  )
  if nach_km:
    km = rechts.number_input(
        "Gefahrene km", min_value=0.0, step=1.0, format="%.0f",
        key=f"km_{feld}",
    )
  else:
    kwh = rechts.number_input(
        "Geladene kWh", min_value=0.0, format="%.1f", key=f"kwh_{feld}"
    )

# Strompreis und Verbrauch
with st.container(key="karte_verbrauch"):
  st.header("Strom & Verbrauch")
  strom = st.number_input(
      "Netz-Strompreis in €/kWh",
      min_value=0.0, step=0.01, format="%.3f", key="strompreis",
  )
  links, rechts = st.columns(2)
  v_ev = links.number_input(
      "E-Auto, kWh/100 km",
      min_value=0.1, step=0.5, format="%.1f", key="verbrauch_ev",
  )
  v_verb = rechts.number_input(
      "Verbrenner, l/100 km",
      min_value=0.0, step=0.5, format="%.1f", key="verbrauch_verbrenner",
  )
  if nach_km:
    st.caption(
        "Beim Laden geht etwas Strom verloren. Nimmst du den Verbrauch aus"
        " dem Bordcomputer, schlag rund 10 % drauf."
    )

# Verbrenner und Kraftstoffpreis
with st.container(key="karte_kraftstoff"):
  st.header("Kraftstoff")
  sorte = st.radio(
      "Kraftstoff",
      ["Benzin", "Diesel"],
      horizontal=True,
      label_visibility="collapsed",
      key="sorte",
      on_change=sorte_gewechselt,
  )
  st.radio(
      "Tagespreis oder Durchschnitt",
      list(PREISQUELLEN),
      horizontal=True,
      key="preisquelle",
      on_change=preis_holen,
  )
  spritpreis = st.number_input(
      f"{'Diesel' if sorte == 'Diesel' else 'Super E10'} in €/Liter"
      " (anpassbar)",
      min_value=0.0, step=0.01, format="%.2f",
      key="kraftstoffpreis",
      on_change=preis_von_hand,
  )
  if s["preis_warnung"]:
    st.caption(s["preis_warnung"])

# THG-Quote und Kfz-Steuer
with st.container(key="karte_extras"):
  st.header("THG-Quote & Kfz-Steuer")
  thg_aktiv = st.toggle("THG-Quote einrechnen", key="thg_aktiv")
  if thg_aktiv:
    st.number_input(
        "THG-Prämie pro Jahr in €",
        min_value=0.0, step=10.0, format="%.2f", key="thg_wert",
    )
  steuer_aktiv = st.toggle(
      "Kfz-Steuerbefreiung einrechnen", key="steuer_aktiv"
  )
  if steuer_aktiv:
    st.number_input(
        "Kfz-Steuer des Verbrenners pro Jahr in €",
        min_value=0.0, step=10.0, format="%.2f", key="steuer_wert",
    )
  if jahre is None and (thg_aktiv or steuer_aktiv):
    jahre = st.number_input(
        "Für wie viele Jahre?",
        min_value=0.25, step=0.25, format="%.2f", key="anzahl_jahre",
    )

# Berechnung (läuft bei jeder Änderung automatisch)
if nach_km:
  kwh = km * v_ev / 100
else:
  km = kwh / v_ev * 100
laden = kwh * strom
tanken = km / 100 * v_verb * spritpreis
thg = s["thg_wert"] * jahre if thg_aktiv else 0.0
steuer = s["steuer_wert"] * jahre if steuer_aktiv else 0.0
summe_ev = laden - thg
summe_verb = tanken + steuer
ersparnis = summe_verb - summe_ev


def posten(name, summe, farbe, teile):
  """Eine Seite des Vergleichs: Summe, Balken und Einzelbeträge."""
  groesster = max(summe_ev, summe_verb, 0.01)
  breite = max(0.0, summe) / groesster * 100
  text = (
      f'<div class="posten"><div class="zeile haupt"><span>{name}</span>'
      f"<span>{zahl(summe)} €</span></div>"
      f'<div class="balken"><div style="width:{breite:.1f}%;'
      f'background:{farbe}"></div></div>'
  )
  for teil, betrag in teile:
    text += (
        f'<div class="zeile neben"><span>{teil}</span>'
        f"<span>{zahl(betrag)} €</span></div>"
    )
  return text + "</div>"


if kwh <= 0:
  ergebnis.markdown(
      '<div class="held"><div class="gross">0,00 €</div>'
      f'<div class="klein">Trag deine {"gefahrenen km" if nach_km else "geladenen kWh"}'
      " ein.</div></div>",
      unsafe_allow_html=True,
  )
else:
  teurer = ersparnis < 0
  ergebnis.markdown(
      f'<div class="held {"teurer" if teurer else ""}">'
      f'<div class="klein">{html.escape(zeit_label)}</div>'
      f'<div class="gross">{zahl(abs(ersparnis))} €</div>'
      f'<div class="klein">{"teurer" if teurer else "gespart"} auf'
      f" {zahl(km, 0)} km</div></div>",
      unsafe_allow_html=True,
  )
  teile_ev = [(f"Laden ({zahl(kwh, 0)} kWh)", laden)]
  if thg_aktiv:
    teile_ev.append(("THG-Quote", -thg))
  teile_verb = [("Tanken", tanken)]
  if steuer_aktiv:
    teile_verb.append(("Kfz-Steuer", steuer))
  with st.container(key="karte_vergleich"):
    st.header("Kostenvergleich")
    st.markdown(
        posten("E-Auto", summe_ev, "#8fc31f", teile_ev)
        + posten(sorte, summe_verb, "#0b3b36", teile_verb),
        unsafe_allow_html=True,
    )

  # PDF zum Speichern und Ausdrucken
  if FPDF is None:
    st.caption("PDF-Knopf fehlt: fpdf2 in die requirements.txt eintragen.")
  else:
    quelle = s["preisquelle"]
    if quelle == HEUTE:
      herkunft = "Tagespreis"
    elif quelle:
      herkunft = f"Schnitt {PREISQUELLEN[quelle]} Monate"
    else:
      herkunft = "eigener Wert"
    kraftstoff = "Diesel" if sorte == "Diesel" else "Super E10"
    eingaben = [
        ("Gefahrene Strecke" + ("" if nach_km else " (berechnet)"),
         f"{zahl(km, 0)} km"),
        ("Geladener Strom" + (" (berechnet)" if nach_km else ""),
         f"{zahl(kwh, 1)} kWh"),
        ("Netz-Strompreis", f"{zahl(strom, 3)} €/kWh"),
        ("Verbrauch E-Auto", f"{zahl(v_ev, 1)} kWh/100 km"),
        ("Verbrauch Verbrenner", f"{zahl(v_verb, 1)} l/100 km"),
        (f"{kraftstoff} ({herkunft})", f"{zahl(spritpreis)} €/l"),
    ]
    if thg_aktiv:
      eingaben.append(("THG-Prämie pro Jahr", f"{zahl(s['thg_wert'])} €"))
    if steuer_aktiv:
      eingaben.append(
          ("Kfz-Steuer Verbrenner pro Jahr", f"{zahl(s['steuer_wert'])} €")
      )
    if modus == "Gesamt" and (thg_aktiv or steuer_aktiv):
      eingaben.append(("Zeitraum", f"{zahl(jahre)} Jahre"))
    dateiname = re.sub(r"[^\w-]+", "-", zeit_label).strip("-") or "Auswertung"
    st.download_button(
        "Als PDF speichern",
        data=pdf_erstellen(
            zeit_label,
            "Mehrkosten mit dem E-Auto" if teurer else "Gespart mit dem E-Auto",
            f"{zahl(abs(ersparnis))} €",
            f"auf {zahl(km, 0)} gefahrenen Kilometern",
            [
                ("E-Auto", summe_ev, (143, 195, 31), teile_ev),
                (sorte, summe_verb, (11, 59, 54), teile_verb),
            ],
            eingaben,
        ),
        file_name=f"E-Auto-Ersparnis-{dateiname}.pdf",
        mime="application/pdf",
    )

if werte_in_adresse():
  st.caption(
      "Tipp: Leg die Seite jetzt auf den Home-Bildschirm, dann sind deine"
      " Einstellungen beim nächsten Öffnen schon drin."
  )
letzter = max(monatspreise())
st.caption(
    "Tagespreis: benzinpreis-aktuell.de. Durchschnitte: ADAC-Monatsmittel,"
    f" Stand {letzter[5:]}/{letzter[:4]}"
    f" ({'automatisch geholt' if adac_monatspreise() else 'fest hinterlegt'})."
)
