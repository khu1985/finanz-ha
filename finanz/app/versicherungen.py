"""Versicherungen: Verträge hochladen, Text auslesen, Eckdaten erkennen und den Haushalt analysieren.

Die Erkennung arbeitet lokal mit Mustern (Versicherer, Sparte, Prämie, Daten, Fristen). Gescannte PDFs
ohne Textebene werden gespeichert, die Eckdaten dann von Hand ergänzt. Optional kann eine KI-Aufgabe
(ai_task) von Home Assistant die Eckdaten auslesen.
"""
from __future__ import annotations

from tausender import TS  # noqa: E402

import io
import json
import logging
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

LOG = logging.getLogger("finanz")

SPARTEN = {
    "kvg": "Krankenkasse Grundversicherung",
    "vvg": "Krankenkasse Zusatzversicherung",
    "haftpflicht": "Privathaftpflicht",
    "hausrat": "Hausrat",
    "hausrat_haftpflicht": "Hausrat + Privathaftpflicht",
    "gebaeude": "Gebäude",
    "motorfahrzeug": "Motorfahrzeug",
    "rechtsschutz": "Rechtsschutz",
    "risiko_leben": "Todesfallrisiko",
    "leben_3b": "Lebensversicherung (Sparen, 3a/3b)",
    "erwerbsunfaehigkeit": "Erwerbsunfähigkeit",
    "unfall": "Unfall",
    "reise": "Reise",
    "tier": "Tier",
    "sonstiges": "Sonstiges",
}

# Stichwörter je Sparte mit Gewicht; die Sparte mit der höchsten Summe gewinnt.
STICHWORTE = {
    "kvg": [("grundversicherung", 5), ("obligatorische krankenpflege", 6), ("kvg", 4), ("franchise", 2),
            ("hausarztmodell", 3), ("telmed", 3), ("hmo", 2), ("prämienverbilligung", 2)],
    "vvg": [("zusatzversicherung", 5), ("spitalversicherung", 4), ("halbprivat", 4), ("ambulant", 2),
            ("vvg", 2), ("alternativmedizin", 3), ("zahnversicherung", 3)],
    "haftpflicht": [("privathaftpflicht", 6), ("haftpflicht", 3), ("personen- und sachschäden", 2)],
    "hausrat": [("hausrat", 6), ("einfacher diebstahl", 3), ("feuer", 1), ("wasser", 1), ("glasbruch", 1)],
    "gebaeude": [("gebäudeversicherung", 6), ("gebäudewasser", 4), ("versicherungswert gebäude", 4),
                 ("elementarschäden", 1), ("neuwert", 1)],
    "motorfahrzeug": [("motorfahrzeug", 6), ("kontrollschild", 5), ("teilkasko", 4), ("vollkasko", 4),
                      ("fahrzeug", 2), ("bonus", 1), ("lenker", 2)],
    "rechtsschutz": [("rechtsschutz", 7)],
    "risiko_leben": [("todesfallkapital", 5), ("risikoversicherung", 5), ("todesfallrisiko", 6),
                     ("hypothekarschutz", 4), ("ablebensversicherung", 4)],
    "leben_3b": [("gemischte lebensversicherung", 7), ("erlebensfallkapital", 5), ("rückkaufswert", 5),
                 ("säule 3b", 5), ("säule 3a", 3), ("überschussbeteiligung", 3), ("garantiertes kapital", 3)],
    "erwerbsunfaehigkeit": [("erwerbsunfähigkeit", 6), ("erwerbsausfall", 5), ("invaliditätsrente", 3),
                            ("wartefrist", 2)],
    "unfall": [("unfallversicherung", 5), ("taggeld", 1), ("invaliditätskapital", 2)],
    "reise": [("reiseversicherung", 6), ("annullierung", 4), ("assistance", 3), ("reiseschutz", 5)],
    "tier": [("tierversicherung", 6), ("hund", 2), ("katze", 2)],
}

# Kantonale Gebäudeversicherungen (öffentlich-rechtlich, in 19 Kantonen obligatorisch): Muster → Name
KANTONALE_GEBAEUDEVERSICHERUNGEN = [
    (r"basellandschaftliche\s+geb[äa]udeversicherung|\bBGV\b", "Basellandschaftliche Gebäudeversicherung"),
    (r"geb[äa]udeversicherung\s+(?:des\s+)?kantons?\s+z[üu]rich|\bGVZ\b", "Gebäudeversicherung Kanton Zürich"),
    (r"geb[äa]udeversicherung\s+bern|\bGVB\b", "Gebäudeversicherung Bern"),
    (r"aargauische\s+geb[äa]udeversicherung|\bAGV\b", "Aargauische Gebäudeversicherung"),
    (r"geb[äa]udeversicherung\s+(?:des\s+)?kantons?\s+basel-stadt|\bGVBS\b", "Gebäudeversicherung Basel-Stadt"),
    (r"solothurnische\s+geb[äa]udeversicherung|\bSGV\b", "Solothurnische Gebäudeversicherung"),
    (r"geb[äa]udeversicherung\s+luzern|\bGVL\b", "Gebäudeversicherung Luzern"),
    (r"geb[äa]udeversicherung\s+st\.?\s*gallen|\bGVA\s+SG\b", "Gebäudeversicherung St. Gallen"),
    (r"geb[äa]udeversicherung\s+thurgau|\bGVTG\b", "Gebäudeversicherung Thurgau"),
    (r"geb[äa]udeversicherung\s+graub[üu]nden|\bGVG\b", "Gebäudeversicherung Graubünden"),
    (r"geb[äa]udeversicherung\s+(?:des\s+)?kantons?\s+zug|\bGVZG\b", "Gebäudeversicherung Zug"),
    (r"schaffhauser\s+geb[äa]udeversicherung", "Schaffhauser Gebäudeversicherung"),
    (r"glarner(?:ische)?\s+sachversicherung", "Glarner Sachversicherung"),
    (r"nidwaldner\s+sachversicherung", "Nidwaldner Sachversicherung"),
    (r"geb[äa]udeversicherung\s+(?:des\s+)?kantons?\s+(?:freiburg|fribourg)|\bKGV\b|\bECAB\b",
     "Kantonale Gebäudeversicherung Freiburg"),
    (r"\bECA\s+Vaud\b|établissement\s+cantonal\s+d.assurance", "ECA Vaud"),
    (r"assekuranz\s+appenzell|geb[äa]udeversicherung\s+appenzell", "Assekuranz Appenzell Ausserrhoden"),
    (r"^\s*kantonale\s+geb[äa]udeversicherung", "Kantonale Gebäudeversicherung"),
]


def kantonale_gebaeudeversicherung(text: str) -> str:
    """Name der kantonalen Gebäudeversicherung, wenn das Dokument (bzw. der Versicherername) von ihr stammt.

    Nur der Briefkopf zählt: private Gebäudepolicen erwähnen die kantonale Versicherung oft im Text."""
    kopf = "\n".join((text or "").strip().splitlines()[:12])[:800]
    for muster, name in _KANTONAL_RE:
        if muster.search(kopf):
            return name
    return ""


_KANTONAL_RE = [(re.compile(m, re.I | re.M), n) for m, n in KANTONALE_GEBAEUDEVERSICHERUNGEN]


VERSICHERER = [
    "Smile", "Helvetia Baloise", "Helvetia", "Baloise", "Basler", "AXA", "Allianz", "Mobiliar", "Zurich", "Generali",
    "Vaudoise", "TCS", "Swiss Life", "Pax", "Elvia", "Protekta", "Coop Rechtsschutz", "Dextra",
    "Simpego", "Wefox", "Emmental Versicherung", "GVB", "Gebäudeversicherung", "CSS", "Helsana", "Swica",
    "Sanitas", "Concordia", "Visana", "KPT", "Groupe Mutuel", "Assura", "Atupri", "Sympany", "ÖKK", "EGK",
    "Aquilana", "Sumiswalder", "Agrisano", "Galenos", "Vivao", "Luzerner Hinterland", "Rhenusana",
    "Lalux", "Youplus", "Liechtenstein Life", "Fisch Asset", "Europäische Reiseversicherung", "Epona",
]

ZAHLWORTE = {"einem": 1, "einen": 1, "ein": 1, "eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "zwölf": 12}

MONATE = {"januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4, "mai": 5, "juni": 6, "juli": 7,
          "august": 8, "september": 9, "oktober": 10, "november": 11, "dezember": 12}

BETRAG = r"(?:CHF|Fr\.|SFr\.?)?\s*([0-9]{1,3}(?:['’ ]?[0-9]{3})*(?:[.,][0-9]{2})?|[0-9]+(?:[.,][0-9]{2})?)\s*(?:CHF|Fr\.)?"
DATUM = r"(\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4}|\d{1,2}\.\s?(?:" + "|".join(MONATE) + r")\s+\d{4})"


# ---------------------------------------------------------------- Speicher

def tabellen(db) -> None:
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS vertraege (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dateiname TEXT NOT NULL,
            datei TEXT NOT NULL DEFAULT '',
            hochgeladen TEXT NOT NULL,
            sparte TEXT NOT NULL DEFAULT 'sonstiges',
            versicherer TEXT NOT NULL DEFAULT '',
            police TEXT NOT NULL DEFAULT '',
            person TEXT NOT NULL DEFAULT '',
            praemie_jahr REAL NOT NULL DEFAULT 0,
            beginn TEXT NOT NULL DEFAULT '',
            ablauf TEXT NOT NULL DEFAULT '',
            kuendigungsfrist_monate INTEGER NOT NULL DEFAULT 3,
            franchise REAL NOT NULL DEFAULT 0,
            selbstbehalt REAL NOT NULL DEFAULT 0,
            summe REAL NOT NULL DEFAULT 0,
            unfall_eingeschlossen INTEGER NOT NULL DEFAULT 0,
            notiz TEXT NOT NULL DEFAULT '',
            quelle TEXT NOT NULL DEFAULT 'muster',
            text TEXT NOT NULL DEFAULT ''
        );
        """
    )
    spalten = {r[1] for r in db.execute("PRAGMA table_info(vertraege)")}
    for name, typ in (("modell", "TEXT NOT NULL DEFAULT ''"), ("geburtsdatum", "TEXT NOT NULL DEFAULT ''"),
                      ("unfall_praemie", "REAL NOT NULL DEFAULT 0"), ("produkte", "TEXT NOT NULL DEFAULT ''"),
                      ("iv_rente_jahr", "REAL NOT NULL DEFAULT 0"), ("iv_kapital", "REAL NOT NULL DEFAULT 0"),
                      ("iv_wartefrist_monate", "INTEGER NOT NULL DEFAULT 0"), ("iv_bis_alter", "INTEGER NOT NULL DEFAULT 0"),
                      ("iv_ursache", "TEXT NOT NULL DEFAULT ''"), ("iv_grad_min", "INTEGER NOT NULL DEFAULT 0"),
                      ("iv_beitragsbefreiung", "INTEGER NOT NULL DEFAULT 0")):
        if name not in spalten:
            db.execute(f"ALTER TABLE vertraege ADD COLUMN {name} {typ}")


FELDER = ["sparte", "versicherer", "police", "person", "praemie_jahr", "beginn", "ablauf",
          "kuendigungsfrist_monate", "franchise", "selbstbehalt", "summe", "unfall_eingeschlossen", "notiz",
          "modell", "geburtsdatum", "unfall_praemie", "produkte",
          "iv_rente_jahr", "iv_kapital", "iv_wartefrist_monate", "iv_bis_alter", "iv_ursache", "iv_grad_min",
          "iv_beitragsbefreiung"]
# Leistungen bei Invalidität bzw. Erwerbsunfähigkeit (Erwerbsunfähigkeits-, Unfall-, Lebens- und Risikopolicen)
IV_FELDER = {
    "iv_rente_jahr": "Rente bei Invalidität pro Jahr", "iv_kapital": "Invaliditätskapital",
    "iv_wartefrist_monate": "Wartefrist (Monate)", "iv_bis_alter": "Rente bis Alter",
    "iv_ursache": "Ursache", "iv_grad_min": "ab Invaliditätsgrad %", "iv_beitragsbefreiung": "Prämienbefreiung",
}
IV_URSACHEN = ["", "Krankheit und Unfall", "nur Krankheit", "nur Unfall"]
IV_SPARTEN = {"erwerbsunfaehigkeit", "unfall", "leben", "risiko_leben"}


def ordner(daten: Path) -> Path:
    o = daten / "versicherungen"
    o.mkdir(parents=True, exist_ok=True)
    return o


def _sicherer_name(name: str) -> str:
    name = os.path.basename(name or "vertrag.pdf")
    return re.sub(r"[^A-Za-z0-9._ -]", "_", name)[:120] or "vertrag.pdf"


def hochladen(db, daten: Path, dateiname: str, inhalt: bytes) -> int:
    tabellen(db)
    text = text_auslesen(dateiname, inhalt)
    erkannt = erkennen(text)
    zusatz = erkannt.pop("_zusatz", None)
    cur = db.execute(
        "INSERT INTO vertraege (dateiname, hochgeladen, text) VALUES (?, ?, ?)",
        (_sicherer_name(dateiname), datetime.now().isoformat(timespec="seconds"), text))
    vid = cur.lastrowid
    endung = Path(_sicherer_name(dateiname)).suffix.lower() or ".pdf"
    pfad = ordner(daten) / f"{vid}{endung}"
    pfad.write_bytes(inhalt)
    db.execute("UPDATE vertraege SET datei = ? WHERE id = ?", (pfad.name, vid))
    aktualisieren(db, vid, erkannt, quelle="muster" if text.strip() else "ohne Text")
    if zusatz:
        # Krankenkassen-Police mit Zusatzversicherung im gleichen PDF: eigener Vertrag (eigene Prämie, eigene Fristen)
        cur = db.execute("INSERT INTO vertraege (dateiname, hochgeladen, text, datei) VALUES (?, ?, ?, ?)",
                         (_sicherer_name(dateiname), datetime.now().isoformat(timespec="seconds"), text, pfad.name))
        aktualisieren(db, cur.lastrowid, zusatz, quelle="muster")
    # Familienpolice: Grund- und Zusatzversicherung der weiteren Personen als eigene Verträge
    for weitere in kk_policen(text)[1:]:
        z_ = weitere.pop("_zusatz", None)
        for werte in (weitere, z_):
            if werte:
                cur = db.execute("INSERT INTO vertraege (dateiname, hochgeladen, text, datei) VALUES (?, ?, ?, ?)",
                                 (_sicherer_name(dateiname), datetime.now().isoformat(timespec="seconds"), text, pfad.name))
                aktualisieren(db, cur.lastrowid, werte, quelle="muster")
    return vid


def aktualisieren(db, vid: int, werte: dict, quelle: str | None = None) -> None:
    teile, args = [], []
    for f in FELDER:
        if f in werte and werte[f] is not None:
            teile.append(f"{f} = ?")
            args.append(werte[f])
    if quelle:
        teile.append("quelle = ?")
        args.append(quelle)
    if teile:
        db.execute(f"UPDATE vertraege SET {', '.join(teile)} WHERE id = ?", (*args, vid))
        db.commit()


def alle(db) -> list[dict]:
    tabellen(db)
    return [dict(r) for r in db.execute("SELECT * FROM vertraege ORDER BY sparte, versicherer")]


def einer(db, vid: int) -> dict | None:
    tabellen(db)
    r = db.execute("SELECT * FROM vertraege WHERE id = ?", (vid,)).fetchone()
    return dict(r) if r else None


def loeschen(db, daten: Path, vid: int) -> None:
    v = einer(db, vid)
    if v and v["datei"] and not db.execute("SELECT 1 FROM vertraege WHERE datei = ? AND id <> ?", (v["datei"], vid)).fetchone():
        (ordner(daten) / v["datei"]).unlink(missing_ok=True)
    db.execute("DELETE FROM vertraege WHERE id = ?", (vid,))
    db.commit()


# ---------------------------------------------------------------- Text und Erkennung

def text_auslesen(dateiname: str, inhalt: bytes, vorher: str = "") -> str:
    """Text eines PDFs; gescannte PDFs per OCR – ausser es gibt schon erkannten Text von früher (`vorher`)."""
    if dateiname.lower().endswith(".pdf") or inhalt[:5] == b"%PDF-":
        try:
            from pypdf import PdfReader
            leser = PdfReader(io.BytesIO(inhalt))
            text = "\n\f\n".join((s.extract_text() or "") for s in leser.pages[:40])
        except Exception as e:  # noqa: BLE001
            LOG.warning("PDF %s nicht lesbar: %s", dateiname, e)
            text = ""
        import ocr
        if ocr.braucht_ocr(text):
            if vorher and not ocr.braucht_ocr(vorher):
                return vorher                      # früher schon per OCR erkannt – nicht nochmals rechnen
            if ocr.verfuegbar():
                text = ocr.pdf_text(inhalt, dateiname) or text
        return text
    return inhalt.decode("utf-8", errors="replace")


def zahl(t: str) -> float:
    t = t.replace("'", "").replace("’", "").replace(" ", "")
    if "," in t and "." not in t:
        t = t.replace(",", ".")
    return float(t.replace(",", ""))


def datum_iso(t: str) -> str:
    t = t.strip().lower().replace(" ", "")
    for name, nr in MONATE.items():
        if name in t:
            tag, jahr = re.match(r"(\d{1,2})\.(?:\D+)(\d{4})", t).groups()
            return date(int(jahr), nr, int(tag)).isoformat()
    teile = t.split(".")
    jahr = int(teile[2]) + (2000 if len(teile[2]) == 2 else 0)
    return date(jahr, int(teile[1]), int(teile[0])).isoformat()


def sparte_erkennen(text: str) -> str:
    t = text.lower()
    punkte = {s: sum(g * t.count(w) for w, g in liste) for s, liste in STICHWORTE.items()}
    if punkte["hausrat"] >= 6 and punkte["haftpflicht"] >= 6:
        return "hausrat_haftpflicht"
    beste = max(punkte, key=punkte.get)
    return beste if punkte[beste] >= 3 else "sonstiges"


def _erstes_datum(text: str, stichworte: str) -> str:
    m = re.search(rf"(?:{stichworte})[^\n\d]{{0,40}}{DATUM}", text, re.I)
    if m:
        try:
            return datum_iso(m.group(1))
        except (ValueError, AttributeError, IndexError):
            pass
    return ""


_ALLEIN = r"(?m)^\s*(?:CHF\s*)?(\d{1,3}(?:[ '’]\d{3})*[.,]\d{2})\s*$"


def _mobiliar_monatspraemie(text: str) -> float:
    """Monatsprämie einer Mobiliar-Sparversicherung. Bevorzugt die Prämienübersicht am Schluss (Sparversicherung,
    Prämienbefreiung, Vertragskosten und ggf. Total); sonst die Beträge der Spalte «Monatliche Prämie». Die Prämie ist
    nie kleiner als der Sparanteil «Anlage mit Garantie … (CHF x)»."""
    m = re.search(r"Anlage mit Garantie[^\n(]*\((?:CHF|Fr\.)?\s*(\d{1,3}(?:[ '’]\d{3})*[.,]\d{2})\)", text)
    spar = zahl(m.group(1)) if m else 0.0
    kandidaten = []
    for m in re.finditer(r"Prämienübersicht\s*\n\s*Wandelbare Sparversicherung[^\n]*\n(?:[^\n]*\n){0,3}?"
                         r"[^\n]*Vertragskosten[^\n]*\n((?:[^\n]*\n?){0,8})", text, re.I):
        werte = [zahl(x) for x in re.findall(_ALLEIN, m.group(1))]
        werte = [w for w in werte if 0 < w < 5000]
        if len(werte) >= 4 and abs(sum(werte[:3]) - werte[3]) < 0.06:
            kandidaten.append(werte[3])
        elif len(werte) >= 3:
            kandidaten.append(sum(werte[:3]))
    m = re.search(r"Monatliche\s*\n\s*Prämie\s*\n(.*?)(?:Geschuldete Beträge|Prämienübersicht\s*\n\s*Wandelbare)", text, re.S)
    if m:
        werte = [w for w in (zahl(x) for x in re.findall(_ALLEIN, m.group(1))) if 1 <= w < 5000]
        if 2 <= len(werte) <= 5:
            kandidaten.append(sum(werte))
    for w in kandidaten:
        if w >= spar:
            return w
    return -1.0 if kandidaten or spar else 0.0      # Beträge passen nicht zusammen → lieber nicht erkannt


def praemie_erkennen(text: str) -> float:
    kandidaten = []
    for zeile in text.splitlines():
        z = zeile.lower()
        if not re.search(r"prämie|praemie|total|zu bezahlen|rechnungsbetrag|betrag", z):
            continue
        if re.search(r"summe|franchise|selbstbehalt|versicherungswert|kapital|leistung|zwischentotal|subtotal|"
                     r"überschuss|abgaben?\b|stempel|minimalbetrag|garantie|rückkauf|sparbetrag|sparprämie|guthaben", z):
            continue
        for m in re.finditer(BETRAG, zeile):
            try:
                wert = zahl(m.group(1))
            except ValueError:
                continue
            if wert < 10 or (1900 <= wert <= 2100 and "." not in m.group(1)):
                continue  # Jahreszahlen und Kleinstbeträge
            faktor = 12 if re.search(r"monat|mtl", z) else 4 if "quartal" in z else 2 if "halbj" in z else 1
            gewicht = (4 if re.search(r"zu bezahlen|rechnungsbetrag|total\s+jahresprämie|jahresprämie\s+total", z)
                       else 3 if re.search(r"jahresprämie|total|gesamtprämie", z) else 1)
            kandidaten.append((gewicht, wert * faktor))
    # Mobiliar-Police: Spalte «Monatliche Prämie» – Sparversicherung, Prämienbefreiung, Vertragskosten → Summe × 12
    if re.search(r"wandelbare sparversicherung", text, re.I):
        mob = _mobiliar_monatspraemie(text)
        if mob > 0:
            return round(mob * 12, 2)
        if mob < 0:
            return 0.0
    # Prämienrechnung mit Tabelle «Periode Betrag»: «01.08.2026 31.07.2027 1'234.50»
    m = re.search(r"Periode\s+Betrag[\s\S]{0,120}?" + DATUM + r"\s*(?:-|–|bis)?\s*" + DATUM + r"\s+(?:CHF\s*)?"
                  r"(\d{1,3}(?:['’ ]?\d{3})*[.,]\d{2})", text, re.I)
    if m:
        try:
            von, bis = date.fromisoformat(datum_iso(m.group(1))), date.fromisoformat(datum_iso(m.group(2)))
            monate = max(1, round(((bis - von).days + 1) / 30.44))
            betrag = zahl(m.group(3))
            if betrag >= 10:
                kandidaten.append((5, round(betrag * 12 / monate, 2) if monate < 12 else betrag))
        except (ValueError, AttributeError):
            pass
    # Prämie vor Abgaben, danach «Jahresprämie» allein mit dem Total inkl. Stempelabgabe (z. B. smile)
    if re.search(r"gesetzliche abgaben|stempelabgabe", text, re.I):
        m = list(re.finditer(r"(?mi)^\s*(?:deine |ihre )?jahresprämie\s*$\n\s*(?:CHF|Fr\.)?\s*" + r"([0-9'’ ]+[.,][0-9]{2})", text))
        if m:
            return round(zahl(m[-1].group(1)), 2)
    if not kandidaten:
        return 0.0
    gewicht = max(g for g, _ in kandidaten)
    return round(max(w for g, w in kandidaten if g == gewicht), 2)


# ---------------------------------------------------------------- Krankenkassen-Policen (KVG mit VVG)

KK_MODELLE = [  # Stichwort in der Produktbezeichnung → Modell
    (r"\bhmo\b|gesundheitszentrum|praxis-?modell|\bpraxis\b", "hmo"),
    (r"telmed|callmed|medcall|telemed|smartmed|medgate|telefon", "telmed"),
    (r"hausarzt|caremed|casamed|familiendoktor|gp-|primeo|my ?doc|benefit plus hausarzt|carenet", "hausarzt"),
    (r"standard|freie arztwahl|basis", "standard"),
]
_BETRAG_KK = r"(-?[0-9]{1,3}(?:[,'’][0-9]{3})*[.,][0-9]{2})"


def _kk_zahl(t: str) -> float:
    t = t.replace("’", "").replace("'", "")
    return float(t.replace(",", "")) if "." in t else float(t.replace(",", "."))


def _kk_seite(seite: str) -> dict:
    """Eine Seite einer Krankenkassen-Police (KVG oder VVG) auslesen."""
    e: dict = {}
    t = seite
    m = re.search(_BETRAG_KK + r"\s*\n\s*" + _BETRAG_KK + r"\s*\n\s*Total pro Fakturaperiode(?:\s*\((\w+)\))?", t)
    if m:
        jahr_, monat_ = _kk_zahl(m.group(1)), _kk_zahl(m.group(2))
        if (m.group(3) or "").lower().startswith("jähr") and 11 * monat_ <= jahr_ <= 13 * monat_:
            e["praemie_jahr"] = round(jahr_, 2)                         # Total pro Fakturaperiode (jährlich)
        else:
            e["praemie_jahr"] = round(monat_ * 12, 2)                   # Total Monatsprämie × 12
    else:
        m = re.search(r"(?:(?:total\s+)?monatsprämie|prämie pro monat|monatliche prämie)\D{0,15}" + _BETRAG_KK, t, re.I)
        if m:
            e["praemie_jahr"] = round(_kk_zahl(m.group(1)) * 12, 2)
    m = re.search(r"Versicherte Person:?\s*\n?\s*([^\n]+)", t) or re.search(r"Sie sind versichert für:?\s*\n\s*([^\n]+)", t)
    if m and not re.search(r"geburt|familien", m.group(1), re.I):
        e["person"] = re.sub(r",?\s*\d{1,2}\.\d{1,2}\.\d{4}.*$", "", m.group(1)).strip(" ,")
    m = re.search(r"Geburtsdatum[^:\n]*:?\s*\n?\s*(\d{1,2}\.\d{1,2}\.\d{4})", t)
    if m:
        e["geburtsdatum"] = datum_iso(m.group(1))
    m = re.search(r"Versicherten-?Nr\.?:?\s*\n?\s*([0-9][0-9’'.\s]{3,20}[0-9])", t)
    if m:
        e["police"] = re.sub(r"[’'\s]", "", m.group(1))
    # «Gültig ab:» steht teils vor «Ausstellungsgrund:» – das Datum folgt dann erst nach dessen Wert
    m = re.search(r"Gültig ab:?\s*\n?(?:\s*[^\n\d]*\n){0,2}\s*(\d{1,2}\.\d{1,2}\.\d{4})", t)
    if m:
        e["gueltig_ab"] = datum_iso(m.group(1))
    return e


def _kk_eine(text: str, k: str, vvg: list[str]) -> dict:
    """Krankenkassen-Police mit Grund- und Zusatzversicherung (z. B. Atupri, CSS, Helsana …) erkennen.

    Gibt die Werte der Grundversicherung zurück; die Zusatzversicherungen stehen unter `_zusatz` (eigener Vertrag)."""
    versicherer = next((n for n in VERSICHERER if re.search(rf"\b{re.escape(n)}\b", text, re.I)), "")
    erg = {"sparte": "kvg", "versicherer": versicherer, **_kk_seite(k)}
    erg["beginn"] = erg.pop("gueltig_ab", "")
    if erg["beginn"]:
        erg["ablauf"] = f"{erg['beginn'][:4]}-12-31"          # Grundversicherung gilt je Kalenderjahr
    # Grundversicherung (KVG Art. 7): nach der Prämienmitteilung 1 Monat auf Ende Jahr (Eingang bis 30.11.)
    erg["kuendigungsfrist_monate"] = 1
    m = re.search(r"Obligatorische Krankenpflege,?\s*([^\n]+)", k, re.I)
    produkt = m.group(1).strip() if m else ""
    m = re.search(r"Rabatt für das Modell\s+([^\n]+?)\s+ist", k, re.I)
    rabatt_modell = m.group(1).strip() if m else ""
    for quelle in (rabatt_modell, produkt, k):
        treffer = next((modell for muster, modell in KK_MODELLE if quelle and re.search(muster, quelle, re.I)), None)
        if treffer:
            erg["modell"] = treffer
            break
    # Betrag mit Komma als Tausendertrennung (Atupri: «CHF 2,500.00») bzw. Apostroph
    m = re.search(r"Jahresfranchise\D{0,10}" + _BETRAG_KK, k, re.I) or \
        re.search(r"Jahresfranchise\D{0,10}" + BETRAG, k, re.I) or re.search(r"franchise\D{0,20}" + BETRAG, k, re.I)
    if m:
        erg["franchise"] = _kk_zahl(m.group(1)) if re.fullmatch(_BETRAG_KK, m.group(1)) else zahl(m.group(1))
    tk = k.lower()
    if re.search(r"ohne unfall", tk):
        erg["unfall_eingeschlossen"] = 0
    elif re.search(r"mit unfall", tk):
        erg["unfall_eingeschlossen"] = 1
    m = re.search(r"(?:unfallausschluss|prämienanteil für unfall|unfallanteil|unfalldeckung)\D{0,30}" + _BETRAG_KK, k, re.I)
    if m:
        erg["unfall_praemie"] = round(_kk_zahl(m.group(1)) * 12, 2)
    teile = []
    m = re.search(r"(?:Ihr/?e?\s+)?[\w-]+-(?:Arzt/Ärztin|Arzt|Ärztin|Praxis)\s+([^\n]+)", k)
    if m:
        teile.append(f"Erste Anlaufstelle: {m.group(1).strip()}")
    m = re.search(r"Prämie:\s*Kanton ([^\n,]+),\s*(Region \d)", k)
    if m:
        teile.append(f"Prämienregion {m.group(1).strip()} {m.group(2)}")
    if produkt:
        teile.append(f"Produkt: {produkt}")
    teile.append("Kündigung: nach der Prämienmitteilung bis 30.11. auf Ende Jahr (sonst 3 Monate auf Ende Semester)")
    erg["notiz"] = "; ".join(teile)
    if vvg:
        v = vvg[0]
        z = {"sparte": "vvg", "versicherer": versicherer, **_kk_seite(v)}
        gueltig = z.pop("gueltig_ab", "")
        produkte = []
        zeilen = [x.strip() for x in v.splitlines()]
        for i in range(1, len(zeilen)):
            name, davor = zeilen[i], zeilen[i - 1]
            if (re.fullmatch(_BETRAG_KK, davor) and not davor.startswith("-") and re.search(r"[A-Za-zÄÖÜäöü]{3}", name)
                    and not re.match(r"-|total|monatsprämie|sie sind|gemäss", name, re.I)):
                produkte.append(f"{name} ({davor}/Monat)")
        rabatte = [x.strip("- ") for x in zeilen if re.search(r"rabatt", x, re.I)]
        z["produkte"] = "; ".join(produkte)
        z["notiz"] = "; ".join(produkte + rabatte)
        if gueltig:
            z["ablauf"] = f"{gueltig[:4]}-12-31"         # Zusatzversicherung: meist jährlich auf Ende Kalenderjahr
        z["kuendigungsfrist_monate"] = 3
        if re.search(r"zahnbehandlung|denta|zahn", v, re.I):
            z["notiz"] += "; inkl. Zahnbehandlungen"
        m = re.search(r"Versicherungssumme bei Invalidität\D{0,10}" + BETRAG, v, re.I)
        if m:
            z["summe"] = zahl(m.group(1))
        erg["_zusatz"] = z
    return erg


def _seiten_kk(text: str) -> tuple[list[str], list[str]]:
    seiten = [s for s in text.split("\f") if s.strip()]
    if len(seiten) == 1:          # ohne Seitenumbrüche: an «Versicherungspolice KVG/VVG» trennen
        teile = re.split(r"(?=Versicherungspolice (?:KVG|VVG))", text)
        seiten = [t for t in teile if t.strip()]
    kvg = [s for s in seiten if re.search(r"Versicherungspolice KVG|Obligatorische Krankenpflege", s, re.I)]
    vvg = [s for s in seiten if re.search(r"Versicherungspolice VVG", s, re.I) and s not in kvg]
    return kvg, vvg


def _neueste_seiten(seiten: list[str]) -> list[str]:
    """Enthält ein PDF alte und neue Police derselben Person (z. B. 2026 und 2027), nur die mit dem jüngsten
    «Gültig ab» behalten – Reihenfolge der Personen bleibt."""
    beste: dict[str, tuple[str, int]] = {}
    for i, s_ in enumerate(seiten):
        e = _kk_seite(s_)
        schl = (e.get("person") or f"#{i}").lower()
        if schl not in beste or e.get("gueltig_ab", "") > _kk_seite(seiten[beste[schl][1]]).get("gueltig_ab", ""):
            beste[schl] = (e.get("gueltig_ab", ""), i)
    behalten = sorted(i for _, i in beste.values())
    return [seiten[i] for i in behalten]


def kk_policen(text: str) -> list[dict]:
    """Krankenkassen-Police mit Grund- und Zusatzversicherung (z. B. Atupri, CSS, Helsana …) – pro versicherte
    Person (Familienpolice: eine KVG-Seite je Person). Zusatzversicherungen stehen unter `_zusatz`."""
    kvg, vvg = _seiten_kk(text)
    if not kvg:
        return []
    kvg, vvg = _neueste_seiten(kvg), _neueste_seiten(vvg)
    erg = []
    for i, k in enumerate(kvg):
        person = _kk_seite(k).get("person", "")
        passend = [v for v in vvg if person and _kk_seite(v).get("person", "") == person] or \
            ([vvg[i]] if i < len(vvg) and len(vvg) == len(kvg) else vvg[:1] if len(kvg) == 1 else [])
        erg.append(_kk_eine(text, k, passend))
    return erg


def kk_police(text: str, person: str | None = None) -> dict | None:
    """Police der Person (bzw. die erste)."""
    alle_ = kk_policen(text)
    if not alle_:
        return None
    if person:
        for p in alle_:
            if p.get("person") and gleiche_person(p["person"], person):
                return p
    return alle_[0]


def erkennen(text: str, person: str | None = None) -> dict:
    """Werte eines Vertrags; `person`: bei Familienpolicen der Krankenkasse die Seite dieser Person."""
    erg: dict = {}
    if not text.strip():
        return erg
    kk = kk_police(text, person)
    if kk:
        # Lücken mit der allgemeinen Erkennung auf der Seite der Grundversicherung füllen
        kvg, _ = _seiten_kk(text)
        seite = next((x for x in kvg if not kk.get("person") or kk["person"] in x), kvg[0] if kvg else text)
        allgemein = _allgemein(seite)
        for schluessel, wert in allgemein.items():
            if schluessel != "sparte" and kk.get(schluessel) in (None, "", 0) and wert not in (None, ""):
                if schluessel == "praemie_jahr" and not wert:
                    continue
                kk[schluessel] = wert
        return kk
    erg = _erwerbsunfaehigkeit(_allgemein(text) | iv_erkennen(text))
    if "kuendigungsfrist_monate" not in erg and erg.get("sparte") not in ("kvg", "sonstiges"):
        erg["kuendigungsfrist_monate"] = 3          # üblich nach VVG bzw. AVB, wenn die Police nichts sagt
    return erg


_IV_WORT = r"(?:erwerbsunf\w*|invalid\w*|\bEU[- ]rente|\bIV[- ]rente|arbeitsunf\w*|erwerbsausfall\w*)"
_MONATLICH = r"(?:pro\s+monat|monatlich|mtl\.?|/\s*monat|je\s+monat)"
_JAEHRLICH = r"(?:pro\s+jahr|jährlich|p\.\s?a\.|/\s*jahr|je\s+jahr|jahresrente)"


def _zeilen_mit(text: str, *muster: str) -> list[str]:
    """Zeilen (inkl. der folgenden), in denen alle Muster vorkommen – Policen setzen Betrag und Text oft untereinander."""
    zeilen = [z.strip() for z in text.splitlines()]
    erg = []
    for i, z in enumerate(zeilen):
        block = " ".join(zeilen[i:i + 2])
        if all(re.search(m, z if j == 0 else block, re.I) for j, m in enumerate(muster)):
            erg.append(block)
    return erg


def iv_erkennen(text: str) -> dict:
    """Leistungen bei Invalidität bzw. Erwerbsunfähigkeit aus dem Vertragstext."""
    erg: dict = {}
    if not re.search(_IV_WORT, text, re.I):
        return erg
    # Rente: Zeile mit IV-Wort und «Rente», Betrag in derselben oder der nächsten Zeile
    ohne_datum = re.sub(r"\b\d{1,2}\.\s?\d{1,2}\.\s?\d{4}\b", " ", text)       # «vor dem 01.08.2055» stört
    for block in _zeilen_mit(ohne_datum, _IV_WORT + r"|jahresrente|rentenleistung", r"rente"):
        if re.search(r"kapital|prämie|beitrag", block.split("rente")[0], re.I) and not re.search(_IV_WORT, block, re.I):
            continue
        m = re.search(r"rente\w*[^0-9]{0,60}?" + BETRAG, block, re.I)
        if not m or not re.search(r"\d{3}", m.group(1)):
            continue
        wert = zahl(m.group(1))
        if wert < 100:
            continue
        rest = block[m.start():m.end() + 40]
        erg["iv_rente_jahr"] = round(wert * 12, 2) if re.search(_MONATLICH, rest, re.I) and not re.search(_JAEHRLICH, rest, re.I) \
            else wert
        break
    for block in _zeilen_mit(text, r"(?:invaliditäts|erwerbsunfähigkeits)kapital|kapital\s+bei\s+(?:invalidität|erwerbsunf)"):
        m = re.search(r"kapital\w*[^0-9]{0,60}?" + BETRAG, block, re.I)
        if m and re.search(r"\d{3}", m.group(1)) and zahl(m.group(1)) >= 1000:
            erg["iv_kapital"] = zahl(m.group(1))
            break
    m = re.search(r"wartefrist\D{0,40}?(\d{1,4})\s*(monat|tag|woche)", text, re.I) or \
        re.search(r"beginn der leistungspflicht\D{0,20}?(\d{1,3})\s*(monat|tag|woche)\w*\s+nach", text, re.I)
    if m:
        n = int(m.group(1))
        einheit = m.group(2).lower()
        erg["iv_wartefrist_monate"] = round(n / 30) if einheit.startswith("tag") else round(n / 4.33) if einheit.startswith("woche") else n
    m = re.search(r"(?:endalter|schlussalter|bis\s+(?:zum\s+)?(?:vollendeten\s+)?alter|leistungs(?:dauer|ende)\D{0,25}?alter)"
                  r"\s*(\d{2})\b(?!\s*%)", text, re.I)
    if m and 50 <= int(m.group(1)) <= 70:
        erg["iv_bis_alter"] = int(m.group(1))
    t = text.lower()
    if re.search(r"krankheit\s+(?:und|&|\+|/)\s*unfall|unfall\s+(?:und|&|\+|/)\s*krankheit", t):
        erg["iv_ursache"] = "Krankheit und Unfall"
    elif re.search(r"nur\s+(?:bei\s+)?krankheit|ausschliesslich\s+krankheit|infolge\s+krankheit", t):
        erg["iv_ursache"] = "nur Krankheit"
    elif re.search(r"nur\s+(?:bei\s+)?unfall|ausschliesslich\s+unfall|infolge\s+unfall", t):
        erg["iv_ursache"] = "nur Unfall"
    m = re.search(r"(?:erwerbsunfähigkeits|invaliditäts|iv-)grad\w*\D{0,40}?(\d{2})\s*%", text, re.I) or \
        re.search(r"(?:ab|mindestens|von\s+mindestens)\s*(\d{2})\s*%\s*(?:erwerbsunf|invalid)", text, re.I)
    if m and 10 <= int(m.group(1)) <= 70:
        erg["iv_grad_min"] = int(m.group(1))
    if re.search(r"(?:prämien|beitrags)befreiung|befreiung\s+von\s+der\s+(?:prämien|beitrags)zahlung", t):
        erg["iv_beitragsbefreiung"] = 1
    return erg


def _erwerbsunfaehigkeit(erg: dict) -> dict:
    """Erwerbsunfähigkeitsrente: versichert ist die Rente – als Versicherungssumme dieselbe Jahresrente."""
    if erg.get("sparte") == "erwerbsunfaehigkeit" and erg.get("iv_rente_jahr") and not erg.get("summe"):
        erg["summe"] = erg["iv_rente_jahr"]
    return erg


def _allgemein(text: str) -> dict:
    erg: dict = {}
    if not text.strip():
        return erg
    erg["sparte"] = sparte_erkennen(text)
    kanton = kantonale_gebaeudeversicherung(text)
    if kanton:
        # Kantonale Gebäudeversicherung: obligatorisch, Prämie per Verfügung, nicht kündbar
        erg.update(versicherer=kanton, sparte="gebaeude", kuendigungsfrist_monate=0,
                   notiz="Obligatorische kantonale Gebäudeversicherung – nicht kündbar.")
    for name in ([] if kanton else VERSICHERER):
        if re.search(rf"\b{re.escape(name)}\b", text, re.I):
            erg["versicherer"] = name
            break
    if erg.get("versicherer") == "Helvetia" and re.search(r"\bdeine?\s+(?:jahresprämie|prämie|police|versicherung)", text,
                                                          re.I):
        erg["versicherer"] = "Smile"       # smile.direct gehört zur Helvetia und duzt
    m = re.search(r"(?:Police|Policen|Vertrags|Versicherten)[- ]?(?:Nr\.?|nummer)\s*:?\s*([A-Z0-9][A-Z0-9./\-]{3,30})",
                  text, re.I)
    if m:
        erg["police"] = m.group(1).strip(".")
    m = re.search(r"(?i:versicherte person|versicherter|versicherungsnehmer(?:in)?)\s*:?[ \t]*"
                  r"((?:Herr|Frau)\s+)?([A-ZÄÖÜ][\w-]+(?:[ \t][A-ZÄÖÜ0-9][\w-]*)?)", text)
    if m:
        erg["person"] = m.group(2).strip()
    erg["praemie_jahr"] = praemie_erkennen(text)
    erg["beginn"] = _erstes_datum(text, r"vertragsbeginn|versicherungsbeginn|beginn|gültig ab|ab dem|erstmals fällig am")
    erg["ablauf"] = _erstes_datum(text, r"vertragsablauf|ablauf|vertragsende|gültig bis|läuft bis|endet am")
    m = re.search(r"(?:versicherungs|vertrags)?(?:laufzeit|dauer)\D{0,30}" + DATUM + r"\s*(?:-|–|bis)\s*" + DATUM, text, re.I)
    if m:
        try:
            erg["beginn"] = erg["beginn"] or datum_iso(m.group(1))
            erg["ablauf"] = erg["ablauf"] or datum_iso(m.group(2))
        except (ValueError, AttributeError, IndexError):
            pass
    if not erg["ablauf"]:
        # Vertrag endet mit der Prämienzahlung bzw. -befreiung; die Leistungspflicht kann länger laufen → frühestes Datum
        enden = []
        for m in re.finditer(r"ende der (?:leistungspflicht|prämienzahlung|prämienbefreiung|versicherung)\w*"
                             r"(?:\s+spätestens)?(?:\s+am)?\s*" + DATUM, text, re.I):
            try:
                enden.append(datum_iso(m.group(1)))
            except (ValueError, AttributeError):
                pass
        erg["ablauf"] = min(enden) if enden else ""
    zahl_ = r"(\d{1,2}|" + "|".join(ZAHLWORTE) + r")"
    monat_ = r"\s*(?:monat|mt\b|mte\b|mon\.)"
    m = re.search(r"kündigungsfrist\D{0,20}" + zahl_ + monat_, text, re.I) or \
        re.search(r"kündig\w*[^.]{0,80}?frist\s+von\s+" + zahl_ + monat_, text, re.I) or \
        re.search(r"frist\s+von\s+" + zahl_ + monat_ + r"[^.]{0,60}kündig", text, re.I) or \
        re.search(zahl_ + r"\s*monate?n?\D{0,40}(?:vor|kündig)", text, re.I)
    if m:
        w = m.group(1).lower()
        erg["kuendigungsfrist_monate"] = int(w) if w.isdigit() else ZAHLWORTE[w]
    elif re.search(r"jährliche[sn]?\s+kündigungsrecht", text, re.I):
        erg["kuendigungsfrist_monate"] = 3
    m = re.search(r"franchise\D{0,20}" + BETRAG, text, re.I)
    if m:
        erg["franchise"] = zahl(m.group(1))
    m = re.search(r"selbstbehalt\D{0,20}" + BETRAG, text, re.I)
    if m:
        erg["selbstbehalt"] = zahl(m.group(1))
    m = re.search(r"(?:versicherungssumme|garantiesumme|todesfallkapital|versicherungswert)\D{0,30}" + BETRAG,
                  text, re.I)
    if m:
        erg["summe"] = zahl(m.group(1))
    t = text.lower()
    if re.search(r"ohne unfall|unfall\w*\s*(?:ist\s*)?(?:sistiert|ausgeschlossen)", t):
        erg["unfall_eingeschlossen"] = 0
    elif re.search(r"(?:mit|inkl\.?|inklusive)\s*unfall|unfall\w*\s*(?:ist\s*)?eingeschlossen", t):
        erg["unfall_eingeschlossen"] = 1
    return erg


# ---------------------------------------------------------------- KI (optional, über Home Assistant)

KI_ANWEISUNG = """Lies diesen Schweizer Versicherungsvertrag und antworte NUR mit einem JSON-Objekt mit den Schlüsseln:
sparte (eine von: {sparten}), versicherer, police, person, praemie_jahr (Zahl, CHF pro Jahr inkl. Abgaben),
beginn (JJJJ-MM-TT), ablauf (JJJJ-MM-TT), kuendigungsfrist_monate (Zahl), franchise (Zahl), selbstbehalt (Zahl),
summe (Zahl, Versicherungssumme), unfall_eingeschlossen (0 oder 1), iv_rente_jahr (Zahl, Rente bei Invalidität bzw.
Erwerbsunfähigkeit in CHF pro Jahr), iv_kapital (Zahl, Invaliditätskapital), iv_wartefrist_monate (Zahl),
iv_bis_alter (Zahl, Endalter der Rente), iv_ursache ("Krankheit und Unfall", "nur Krankheit" oder "nur Unfall"),
iv_grad_min (Zahl, Mindest-Invaliditätsgrad in %), iv_beitragsbefreiung (0 oder 1), notiz (höchstens drei kurze Sätze zu
Besonderheiten, Ausschlüssen und Auffälligkeiten). Unbekannte Werte weglassen.

Vertrag:
{text}"""


def ki_aufgabe(anweisung: str, entity_id: str = "", name: str = "Finanzplanung", json_antwort: bool = True):
    """Ruft ai_task.generate_data in Home Assistant auf (braucht SUPERVISOR_TOKEN und homeassistant_api)."""
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        raise RuntimeError("Kein Zugriff auf Home Assistant (SUPERVISOR_TOKEN fehlt).")
    nutzlast = {"task_name": name, "instructions": anweisung}
    if entity_id:
        nutzlast["entity_id"] = entity_id
    req = urllib.request.Request(
        "http://supervisor/core/api/services/ai_task/generate_data?return_response",
        data=json.dumps(nutzlast).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as antwort:
            roh = json.loads(antwort.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"KI-Aufgabe fehlgeschlagen ({e.code}): {e.read().decode()[:300]}") from e
    daten = _finde_daten(roh)
    if not json_antwort:
        return daten if isinstance(daten, str) else json.dumps(daten, ensure_ascii=False, indent=2)
    if isinstance(daten, str):
        m = re.search(r"\{.*\}", daten, re.S)
        daten = json.loads(m.group(0)) if m else {}
    if not isinstance(daten, dict):
        raise RuntimeError("Die KI-Antwort enthielt kein JSON.")
    return daten


def ki_auslesen(text: str, entity_id: str) -> dict:
    if not text.strip():
        raise RuntimeError("Der Vertrag enthält keinen lesbaren Text (gescannt?).")
    anweisung = KI_ANWEISUNG.format(sparten=", ".join(SPARTEN), text=text[:30000])
    return bereinigen(ki_aufgabe(anweisung, entity_id, "Versicherungsvertrag auslesen"))


def _finde_daten(obj):
    if isinstance(obj, dict):
        if "data" in obj:
            return obj["data"]
        for v in obj.values():
            gefunden = _finde_daten(v)
            if gefunden is not None:
                return gefunden
    return None


def bereinigen(werte: dict) -> dict:
    """Werte aus Formular oder KI in die richtigen Typen bringen."""
    erg = {}
    for f in FELDER:
        if f not in werte or werte[f] in (None, ""):
            continue
        v = werte[f]
        if f in ("praemie_jahr", "franchise", "selbstbehalt", "summe", "iv_rente_jahr", "iv_kapital"):
            erg[f] = zahl(str(v))
        elif f in ("kuendigungsfrist_monate", "unfall_eingeschlossen", "iv_wartefrist_monate", "iv_bis_alter",
                   "iv_grad_min", "iv_beitragsbefreiung"):
            erg[f] = int(float(str(v).replace("ja", "1").replace("nein", "0")))
        elif f in ("beginn", "ablauf"):
            s = str(v).strip()
            erg[f] = s if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) else datum_iso(s)
        elif f == "sparte":
            erg[f] = v if v in SPARTEN else "sonstiges"
        else:
            erg[f] = str(v).strip()
    return erg


# ---------------------------------------------------------------- Analyse

def plus_monate(d: date, monate: int) -> date:
    m = d.month - 1 + monate
    j, m = d.year + m // 12, m % 12 + 1
    tage = [31, 29 if j % 4 == 0 and (j % 100 or j % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return date(j, m, min(d.day, tage[m - 1]))


@dataclass
class Termin:
    vertrag: dict
    kuendigen_bis: date
    wirksam_auf: date
    grund: str


def naechster_termin(v: dict, heute: date) -> Termin | None:
    if kantonale_gebaeudeversicherung(v.get("versicherer") or ""):
        return None            # obligatorisch, nicht kündbar
    if v["sparte"] == "kvg":
        frist = date(heute.year, 11, 30)
        if heute > frist:
            frist = date(heute.year + 1, 11, 30)
        return Termin(v, frist, date(frist.year + 1, 1, 1),
                      "Grundversicherung: Wechsel auf 1. Januar, Kündigung bis 30. November (eingeschrieben).")
    frist_m = int(v.get("kuendigungsfrist_monate") or 3)
    kandidaten = []
    if v.get("ablauf"):
        t = date.fromisoformat(v["ablauf"])
        while plus_monate(t, -frist_m) < heute:
            t = plus_monate(t, 12)  # stillschweigende Verlängerung um ein Jahr
        kandidaten.append((t, frist_m, "auf Vertragsablauf"))
    if v.get("beginn"):
        b = date.fromisoformat(v["beginn"])
        # Art. 35a VVG: auf Ende des 3. Jahres und danach jährlich, Frist 3 Monate
        t = plus_monate(b, 36)
        while plus_monate(t, -3) < heute:
            t = plus_monate(t, 12)
        kandidaten.append((t, 3, "ordentliche Kündigung nach 3 Jahren (Art. 35a VVG)"))
    if not kandidaten:
        return None
    t, f, grund = min(kandidaten)
    return Termin(v, plus_monate(t, -f), t, grund)


def kuendigungstermine(vertraege: list[dict], heute: date) -> list[Termin]:
    termine = [t for v in vertraege if (t := naechster_termin(v, heute))]
    return sorted(termine, key=lambda t: t.kuendigen_bis)


def _personen_namen(k: dict) -> list[str]:
    return [p["name"] for p in k["personen"]] + [c.get("name", "Kind") for c in k["haushalt"].get("kinder") or []]


def gleiche_person(a: str, b: str) -> bool:
    a, b = a.strip().lower(), b.strip().lower()
    return bool(a and b) and (a == b or a in b.split() or b in a.split() or a.startswith(b + " ") or b.startswith(a + " "))


def deckungscheck(k: dict, vertraege: list[dict]) -> list[tuple[str, str, str]]:
    """Liste von (Status, Thema, Text); Status: ok | fehlt | pruefen | info."""
    nach: dict[str, list] = {}
    for v in vertraege:
        nach.setdefault(v["sparte"], []).append(v)
        if v["sparte"] == "hausrat_haftpflicht":
            nach.setdefault("hausrat", []).append(v)
            nach.setdefault("haftpflicht", []).append(v)
    erg = []

    # Grundversicherung pro Person
    kvg_personen = [v["person"] for v in nach.get("kvg", []) if v["person"].strip()]
    for name in _personen_namen(k):
        if any(gleiche_person(name, x) for x in kvg_personen):
            erg.append(("ok", "Grundversicherung", f"{name}: vorhanden."))
        elif nach.get("kvg") and not kvg_personen:
            erg.append(("pruefen", "Grundversicherung", f"{name}: Police vorhanden, aber keine Person zugeordnet."))
        else:
            erg.append(("fehlt", "Grundversicherung", f"{name}: keine Police erfasst – obligatorisch."))

    def einfach(sparte, thema, pflicht_text, wichtig=True):
        anzahl = len(nach.get(sparte, []))
        if anzahl == 1:
            erg.append(("ok", thema, "vorhanden."))
        elif anzahl > 1:
            erg.append(("pruefen", thema, f"{anzahl} Policen – mögliche Doppelversicherung, Deckungen vergleichen."))
        else:
            erg.append(("fehlt" if wichtig else "info", thema, pflicht_text))

    einfach("haftpflicht", "Privathaftpflicht", "keine Police erfasst – dringend empfohlen (ein Vertrag für den ganzen Haushalt).")
    einfach("hausrat", "Hausrat", "keine Police erfasst – empfohlen; Summe auf den Neuwert des Hausrats setzen.")
    if k["wohnen"].get("aktiv") or nach.get("gebaeude"):
        if len(nach.get("gebaeude", [])) == 2:
            erg.append(("ok", "Gebäude", "2 Policen – üblich: kantonale Gebäudeversicherung (Feuer, Elementar) "
                        "plus private Gebäudeversicherung (Wasser, Glas, Haftpflicht). Deckungen auf Überschneidungen prüfen."))
        else:
            einfach("gebaeude", "Gebäude", "keine Police erfasst – in den meisten Kantonen obligatorisch (kantonale Gebäudeversicherung).")
    if nach.get("rechtsschutz"):
        einfach("rechtsschutz", "Rechtsschutz", "", wichtig=False)
    if nach.get("reise"):
        einfach("reise", "Reise", "", wichtig=False)
        erg.append(("info", "Reise", "Viele Kreditkarten und Zusatzversicherungen decken Reise und Annullierung bereits."))

    # Todesfall: Hypothek oder Kinder
    hypothek = max(0.0, float(k["wohnen"].get("kaufpreis", 0)) - float(k["wohnen"].get("eigenmittel", 0))) \
        if k["wohnen"].get("aktiv") else 0.0
    import kinder as ki
    kinder = ki.anzahl(k)                     # unterhaltsberechtigte Kinder
    risiko = sum(float(v["summe"] or 0) for v in nach.get("risiko_leben", []) + nach.get("leben_3b", []))
    if hypothek or kinder:
        bedarf = hypothek * 0.5 + kinder * 100_000
        if risiko >= bedarf * 0.8:
            erg.append(("ok", "Todesfall", f"Todesfallsumme CHF {risiko:,.0f} – Richtwert CHF {bedarf:,.0f}." >> TS))
        else:
            erg.append(("pruefen", "Todesfall",
                        f"Erfasste Todesfallsumme CHF {risiko:,.0f}, Richtwert CHF {bedarf:,.0f} "
                        "(halbe Hypothek + 100'000 pro Kind). Witwen-/Waisenrenten von AHV und PK berücksichtigen; "
                        "eine reine Risikoversicherung ist meist günstig." >> TS))

    # Unfall doppelt: Grundversicherung mit Unfall bei Angestellten (UVG ab 8 Std./Woche)
    for v in nach.get("kvg", []):
        if v["unfall_eingeschlossen"]:
            person = next((p for p in k["personen"] if gleiche_person(p["name"], v["person"])), None)
            if person and float(person.get("lohn_brutto", 0)) > 0:
                erg.append(("pruefen", "Unfalldeckung",
                            f"{person['name']}: Unfall in der Grundversicherung eingeschlossen. Angestellte ab 8 Std./Woche "
                            "sind über den Arbeitgeber (UVG) versichert – Unfall sistieren spart rund 7–10 % Prämie."))
    # Franchise
    for v in nach.get("kvg", []):
        f = float(v["franchise"] or 0)
        if f and any(gleiche_person(p["name"], v["person"]) for p in k["personen"]):
            if f < 2500:
                erg.append(("info", "Franchise",
                            f"{v['person']}: Franchise CHF {f:,.0f}. Bei tiefen Gesundheitskosten (unter rund CHF 2'000 "
                            "pro Jahr) ist die Franchise 2'500 meist günstiger." >> TS))
    # Sparversicherungen
    for v in nach.get("leben_3b", []):
        erg.append(("info", "Lebensversicherung",
                    f"{v['versicherer'] or 'Police'} {v['police']}: Sparversicherung mit Kosten und langer Bindung. "
                    "Rückkaufswert und Kosten mit «Risikoversicherung + 3a-Wertschriften» vergleichen; "
                    "nicht vorschnell auflösen (Verlust bei frühem Rückkauf)."))
    # Erwerbsunfähigkeit
    if not nach.get("erwerbsunfaehigkeit"):
        erg.append(("info", "Erwerbsunfähigkeit",
                    "Keine private Police erfasst. IV und Pensionskasse decken einen Teil – Leistungen im Vorsorgeausweis prüfen."))
    return erg


def praemien(vertraege: list[dict]) -> dict:
    nach: dict[str, float] = {}
    for v in vertraege:
        nach[v["sparte"]] = nach.get(v["sparte"], 0) + float(v["praemie_jahr"] or 0)
    total = sum(nach.values())
    return {"total": round(total), "monat": round(total / 12), "nach_sparte": dict(sorted(nach.items(), key=lambda x: -x[1]))}


# ---------------------------------------------------------------- Liste importieren (ohne PDF)

ALIAS = [
    (r"grundvers|kvg|krankenkasse", "kvg"), (r"zusatz|vvg|spital", "vvg"),
    (r"hausrat.*haftpflicht|haftpflicht.*hausrat", "hausrat_haftpflicht"),
    (r"haftpflicht", "haftpflicht"), (r"hausrat", "hausrat"), (r"geb[äa]ude", "gebaeude"),
    (r"motorfahrzeug|auto|fahrzeug|moto", "motorfahrzeug"), (r"rechtsschutz", "rechtsschutz"),
    (r"invalid|erwerbsunf|erwerbsausfall", "erwerbsunfaehigkeit"), (r"\btod|todesfall|risiko", "risiko_leben"),
    (r"3b|3a|lebensvers", "leben_3b"), (r"uvg|unfall", "unfall"), (r"reise|annull", "reise"), (r"tier", "tier"),
]


def sparte_aus_text(text: str) -> str:
    t = (text or "").strip().lower()
    if t in SPARTEN:
        return t
    for muster, sparte in ALIAS:
        if re.search(muster, t):
            return sparte
    return "sonstiges"


def csv_import(db, inhalt: bytes) -> tuple[int, list[str]]:
    """Spalten (Kopfzeile, Reihenfolge egal): Versicherung/Sparte; Anbieter/Versicherer; Betrag/Prämie;
    optional Person; Police; Beginn; Ablauf; Kündigungsfrist; Franchise; Summe; Notiz."""
    import csv

    tabellen(db)
    text = inhalt.decode("utf-8-sig", errors="replace")
    try:
        dialekt = csv.Sniffer().sniff(text[:2048], delimiters=";,\t")
    except csv.Error:
        class dialekt(csv.excel):  # noqa: N801
            delimiter = ";"
    leser = csv.DictReader(io.StringIO(text), dialect=dialekt)
    spalten = {(s or "").strip().lower(): s for s in leser.fieldnames or []}

    def spalte(*namen):
        return next((spalten[n] for n in namen if n in spalten), None)

    s_sparte = spalte("versicherung", "sparte", "art")
    s_vers = spalte("anbieter", "versicherer", "gesellschaft")
    s_betrag = spalte("betrag", "prämie", "praemie", "prämie/jahr", "jahresprämie")
    if not s_sparte or not s_betrag:
        raise ValueError("Spalten «Versicherung» und «Betrag» (bzw. «Sparte» und «Prämie») fehlen.")
    weitere = {"person": spalte("person"), "police": spalte("police", "police-nr", "policennummer"),
               "beginn": spalte("beginn"), "ablauf": spalte("ablauf"),
               "kuendigungsfrist_monate": spalte("kündigungsfrist", "kuendigungsfrist"),
               "franchise": spalte("franchise"), "summe": spalte("summe", "versicherungssumme", "leistung"),
               "notiz": spalte("notiz", "kommentar")}
    n, fehler = 0, []
    for i, zeile in enumerate(leser, start=2):
        name = (zeile.get(s_sparte) or "").strip()
        if not name:
            continue
        try:
            werte = {"sparte": sparte_aus_text(name), "versicherer": (zeile.get(s_vers) or "").strip() if s_vers else "",
                     "praemie_jahr": zeile.get(s_betrag) or "0"}
            for feld, sp in weitere.items():
                if sp and (zeile.get(sp) or "").strip():
                    werte[feld] = zeile[sp].strip()
            werte = bereinigen(werte)
            if werte.get("sparte") == "sonstiges" or name.lower() not in SPARTEN:
                werte["notiz"] = (name + (" – " + werte["notiz"] if werte.get("notiz") else "")).strip()
            cur = db.execute("INSERT INTO vertraege (dateiname, hochgeladen, quelle) VALUES (?, ?, 'liste')",
                             (name, datetime.now().isoformat(timespec="seconds")))
            aktualisieren(db, cur.lastrowid, werte)
            n += 1
        except (ValueError, TypeError, AttributeError) as e:
            fehler.append(f"Zeile {i}: {e}")
    db.commit()
    return n, fehler


# ---------------------------------------------------------------- Risiko Invalidität und Tod

@dataclass
class Risiko:
    name: str
    lohn: float
    iv_ahv: float
    iv_kinder_ahv: float
    iv_pk: float
    iv_kinder_pk: float
    iv_extern: float
    iv_total: float
    iv_quote: float
    tod_renten: float
    tod_kapital: float
    tod_bedarf_kapital: float
    hinweise: list


def iv_aus_policen(vertraege: list[dict] | None, person: str, heute: date | None = None) -> tuple[float, float, list[str]]:
    """(Rente pro Jahr, Kapital, Hinweise) aus laufenden Policen einer Person."""
    heute = heute or date.today()
    rente = kapital = 0.0
    hinweise: list[str] = []
    for v in vertraege or []:
        if not v.get("person") or not gleiche_person(v["person"], person):
            continue
        if v.get("ablauf") and str(v["ablauf"]) < heute.isoformat():
            continue
        r_, c_ = float(v.get("iv_rente_jahr") or 0), float(v.get("iv_kapital") or 0)
        if not (r_ or c_):
            continue
        rente += r_
        kapital += c_
        name = f"{v.get('versicherer') or v.get('dateiname')} ({SPARTEN.get(v.get('sparte'), v.get('sparte'))})"
        if r_ and int(v.get("iv_wartefrist_monate") or 0) > 24:
            hinweise.append(f"Invalidität {person}: Rente aus {name} erst nach {v['iv_wartefrist_monate']} Monaten Wartefrist – "
                            "Lohnfortzahlung bzw. Krankentaggeld decken meist nur 24 Monate.")
        if r_ and v.get("iv_ursache") == "nur Unfall":
            hinweise.append(f"Invalidität {person}: {name} zahlt nur bei Unfall – die meisten Invaliditätsfälle sind "
                            "krankheitsbedingt.")
    return rente, kapital, hinweise


def risiko(k: dict, ahv_ergebnisse, vertraege: list[dict] | None = None) -> list[Risiko]:
    import kinder as ki
    verheiratet = k["haushalt"].get("zivilstand", "verheiratet") == "verheiratet"
    w = k["wohnen"]
    hypothek = max(0.0, float(w.get("kaufpreis", 0)) - float(w.get("eigenmittel", 0))) if w.get("aktiv") else 0.0
    anteil_hyp = hypothek / max(1, len(k["personen"]))
    erg = []
    for p, a in zip(k["personen"], ahv_ergebnisse):
        r = p.get("risiko", {})
        lohn = float(p.get("lohn_brutto", 0))
        kinder = ki.anzahl(k, person=p["name"])    # eigene und gemeinsame Kinder bis 18 bzw. in Ausbildung
        # IV-Rente ≈ Altersrente ohne Vorbezug/Plafond, ohne 13. Rente (12 Monate); Kinderrente 40 %
        iv = a.vollrente * a.beitragsjahre / k["kennzahlen"]["ahv_vollbeitragsjahre"] * 12
        iv_ausweis = float((p.get("ahv") or {}).get("iv_rente_monat") or 0)
        if iv_ausweis:                               # Invalidenrente laut Vorausberechnung der Ausgleichskasse
            iv = iv_ausweis * 12
        iv_kind = iv * 0.4 * kinder
        iv_pk = float(r.get("iv_rente_pk", 0))
        iv_kind_pk = float(r.get("iv_kinderrente_pk", 0)) * kinder
        iv_ext = float(r.get("iv_rente_extern", 0))
        pol_rente, pol_kapital, pol_hinw = iv_aus_policen(vertraege, p["name"])
        h = list(pol_hinw)
        if not iv_ext and pol_rente:
            iv_ext = pol_rente                       # Renten aus den hochgeladenen Policen
        elif iv_ext and pol_rente and abs(iv_ext - pol_rente) > 100:
            h.append(f"Invalidität {p['name']}: Einstellungen {iv_ext:,.0f}/Jahr extern, Policen {pol_rente:,.0f}/Jahr – "
                     "Wert in den Einstellungen prüfen (0 = aus den Policen)." >> TS)
        if pol_kapital:
            h.append(f"Invalidität {p['name']}: zusätzlich Invaliditätskapital von CHF {pol_kapital:,.0f} aus Policen "
                     "(einmalig)." >> TS)
        total = iv + iv_kind + iv_pk + iv_kind_pk + iv_ext
        quote = total / lohn * 100 if lohn else 0
        if iv_pk and lohn > 1.5 * float(k["kennzahlen"].get("bvg_max_lohn") or 90720) and iv_pk < 0.2 * lohn:
            h.append(f"Invalidität {p['name']}: IV-Rente PK von CHF {iv_pk:,.0f} ist nur {iv_pk / lohn * 100:.0f} % des "
                     "Lohns – das sieht nach dem BVG-Minimum aus. Auf dem Vorsorgeausweis die reglementarische Leistung "
                     "(total) suchen und unter Einstellungen eintragen." >> TS)
        if lohn and quote < 70:
            h.append(f"Invalidität: {quote:.0f} % des Lohns gedeckt – Richtwert 70–80 %.")
        if iv_ext and iv_pk and quote > 100:
            h.append("Invalidität: Leistungen über dem Lohn – Überentschädigung wird meist gekürzt, externe Police prüfen.")
        # Tod: Renten für Hinterbliebene
        waisen = (iv * 0.4 + float(r.get("waisenrente_pk", 0))) * kinder
        partner_pk = float(r.get("partnerrente_pk", 0))
        partner_ahv = iv * 0.8 if verheiratet else 0.0
        if not verheiratet:
            if partner_pk and not r.get("partner_bei_pk_gemeldet"):
                h.append("Tod: Lebenspartnerrente der PK gibt es nur, wenn die Partnerschaft der Kasse gemeldet ist "
                         "(meist schriftlich zu Lebzeiten) – Meldung prüfen.")
                partner_pk = 0.0
            h.append("Tod: Ohne Heirat keine AHV-Witwen-/Witwerrente für den Partner – nur Waisenrenten.")
        renten = partner_ahv + partner_pk + waisen
        kapital = float(r.get("todesfallkapital_pk", 0)) + float(r.get("todesfallkapital_extern", 0))
        if not verheiratet and kapital:
            h.append("Tod: Begünstigung des Partners für PK-Todesfallkapital und Risikopolicen schriftlich festlegen; "
                     "Erbschaftssteuer für Konkubinatspartner im Wohnkanton prüfen.")
        if anteil_hyp and kapital < anteil_hyp * 0.5:
            h.append(f"Tod: Todesfallkapital CHF {kapital:,.0f} deckt weniger als die Hälfte des Hypothekenanteils "
                     f"(CHF {anteil_hyp:,.0f})." >> TS)
        erg.append(Risiko(p["name"], lohn, round(iv), round(iv_kind), round(iv_pk), round(iv_kind_pk), round(iv_ext),
                          round(total), round(quote, 1), round(renten), round(kapital), round(anteil_hyp * 0.5), h))
    return erg
