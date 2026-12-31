import datetime
import html
import requests
import streamlit as st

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
.block-container {max-width: 30rem; padding: 1.1rem 1rem 3rem;}
[data-testid="stCaptionContainer"] p {color: var(--leise) !important;}
.kopf {display: flex; justify-content: space-between; align-items: baseline;
       font-weight: 700; font-size: 1.05rem;}
.kopf small {font-weight: 400; color: var(--leise); font-size: .8rem;}

/* Ergebnis: bleibt beim Scrollen oben stehen */
.st-key-ergebnis, div:has(> .st-key-ergebnis) {
  position: sticky; top: .5rem; z-index: 50;}
[data-testid="stMarkdownContainer"]:has(> .kopf, > .held, > .posten) {
  margin-bottom: 0 !important;}
.held {background: var(--petrol) !important; color: #fff; border-radius: 24px;
       padding: 1.1rem 1.35rem 1.2rem;
       box-shadow: 0 10px 28px rgba(11,59,54,.28);}
.held .klein {font-size: .9rem; color: #c4d6d1;}
.held .gross {font-size: 2.9rem; font-weight: 700; line-height: 1.15;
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
[data-testid="stCheckbox"] label {min-height: 2.5rem; align-items: center;}
[data-testid="stCheckbox"] label p {font-size: 1rem; color: var(--tinte);}
[data-testid="stCheckbox"] label > div:first-of-type {background: #c3cecb;}
[data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type {
  background: var(--petrol) !important;}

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
# Neuen Monat einfach unten anhängen, die Durchschnitte rechnen sich selbst.
MONATSPREISE = {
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


def historischer_schnitt(sorte, anzahl_monate):
  """Durchschnitt der letzten Monate und die tatsächlich genutzte Anzahl."""
  spalte = 1 if sorte == "Diesel" else 0
  monate = sorted(MONATSPREISE)[-anzahl_monate:]
  preise = [MONATSPREISE[m][spalte] for m in monate]
  return round(sum(preise) / len(preise), 2), len(preise)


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


# Startwerte
heute = datetime.date.today()
erster_start = "kraftstoffpreis" not in st.session_state
STANDARDWERTE = {
    "label_monat": f"{MONATE[heute.month - 1]} {heute.year}",
    "label_jahr": str(heute.year),
    "label_gesamt": "Gesamter Zeitraum",
    "kwh_monat": 250.0,
    "kwh_jahr": 3000.0,
    "kwh_gesamt": 10000.0,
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
for name, standard in STANDARDWERTE.items():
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
  links, rechts = st.columns([1.35, 1])
  if modus == "Monat":
    zeit_label = links.text_input("Monat", key="label_monat")
    kwh = rechts.number_input(
        "Geladene kWh", min_value=0.0, format="%.1f", key="kwh_monat"
    )
    jahre = 1 / 12
  elif modus == "Jahr":
    zeit_label = links.text_input("Jahr", key="label_jahr")
    kwh = rechts.number_input(
        "Geladene kWh", min_value=0.0, format="%.1f", key="kwh_jahr"
    )
    jahre = 1.0
  else:
    jahre = links.number_input(
        "Anzahl Jahre", min_value=0.25, step=0.25, key="anzahl_jahre"
    )
    kwh = rechts.number_input(
        "Geladene kWh", min_value=0.0, format="%.1f", key="kwh_gesamt"
    )
    zeit_label = st.text_input("Bezeichnung", key="label_gesamt")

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

# Berechnung (läuft bei jeder Änderung automatisch)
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
      '<div class="klein">Trag deine geladenen kWh ein.</div></div>',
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
  teile_ev = [("Laden", laden)]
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

letzter = max(MONATSPREISE)
st.caption(
    "Tagespreis: benzinpreis-aktuell.de. Durchschnitte: ADAC-Monatsmittel,"
    f" Stand {letzter[5:]}/{letzter[:4]}."
)
