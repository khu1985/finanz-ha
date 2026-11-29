"""Vorsorgedokumente: Vorsorgeausweis der Pensionskasse, 3a-Auszug, IK-Auszug der AHV.

Hochladen, Text auslesen, Werte erkennen und auf Wunsch in die Einstellungen einer Person übernehmen.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

import versicherungen as vi

TYPEN = {
    "pk_ausweis": "Vorsorgeausweis Pensionskasse",
    "saeule3a": "Säule-3a-Auszug",
    "saeule3b": "Säule 3b (freie Vorsorge: Police oder Konto)",
    "ik_auszug": "IK-Auszug / Rentenvorausberechnung AHV",
    "sonstiges": "Sonstiges",
}

# Erkannte Werte: Schlüssel → (Beschriftung, Zielpfad unter personen.<i>., Muster)
WERTE_PK = {
    "altersguthaben": ("Altersguthaben heute", "pk.altersguthaben",
                       r"(?:vorhandenes |aktuelles )?altersguthaben(?! im alter| mit| bei)(?!.*\b6[0-9]\b)"),
    "einkauf_potenzial": ("Maximaler Einkauf", "pk.einkauf_potenzial",
                          r"(?:maximal(?:e[rn]?)? (?:möglich(?:e[rn]?)? )?einkauf|einkaufspotenzial|einkaufsmöglichkeit|möglicher einkauf|einkaufssumme)"),
    "ausweis_alterskapital": ("Alterskapital mit 65 (Prognose)", "pk.ausweis_alterskapital",
                              r"(?:alterskapital|voraussichtliches altersguthaben|altersguthaben (?:im alter|mit|bei) 6[0-9]|projiziertes altersguthaben)"),
    "ausweis_altersrente": ("Altersrente pro Jahr (Prognose)", "pk.ausweis_altersrente",
                            r"(?:jährliche |voraussichtliche )?altersrente(?!.*kinderrente)"),
    "sparbeitrag_jahr": ("Sparbeitrag pro Jahr (AN + AG)", "pk.sparbeitrag_jahr",
                         r"(?:sparbeitrag|altersgutschrift)(?:e)?(?: total| arbeitnehmer und arbeitgeber)?"),
    "umwandlungssatz": ("Umwandlungssatz %", "pk.umwandlungssatz", r"umwandlungssatz"),
    "zins": ("Zins %", "pk.zins", r"(?:projektionszins|verzinsung|zinssatz)"),
    "kinderrente_alter": ("Pensionierten-Kinderrente pro Jahr", "pk.kinderrente_ausweis",
                          r"(?:pensionierten|alters|altersrentner)-?\s?kinderrente|kinderrente (?:zur|bei|der) (?:alters|pension)"),
    "iv_rente_pk": ("Invalidenrente pro Jahr", "risiko.iv_rente_pk", r"invalidenrente(?!.*kind)"),
    "iv_kinderrente_pk": ("Invaliden-Kinderrente pro Jahr", "risiko.iv_kinderrente_pk",
                          r"invaliden-?kinderrente|kinderrente bei invalidität"),
    "partnerrente_pk": ("Ehegatten-/Partnerrente pro Jahr", "risiko.partnerrente_pk",
                        r"(?:ehegatten|lebenspartner|partner|witwen|hinterlassenen)-?rente"),
    "waisenrente_pk": ("Waisenrente pro Jahr", "risiko.waisenrente_pk", r"waisenrente"),
    "todesfallkapital_pk": ("Todesfallkapital", "risiko.todesfallkapital_pk", r"todesfall(?:kapital|summe)"),
    "lohn": ("Jahreslohn (AHV-Lohn)", "lohn_brutto", r"(?:massgebender |gemeldeter )?(?:jahreslohn|ahv-lohn|jahresbruttolohn)"),
}

PENSIONSKASSEN = ["Asga", "Publica", "BVK", "Basellandschaftliche Pensionskasse", "Pensionskasse Basel-Stadt", "PKBS",
                  "Bernische Pensionskasse", "Previs", "Profond", "Nest", "Tellco", "Abendrot", "Noventus", "Gemini",
                  "Comunitas", "Swisscanto", "Copré", "Ascaro", "Spida", "GastroSocial", "Migros-Pensionskasse",
                  "Pensionskasse SBB", "PKZH", "Pensionskasse Stadt Zürich", "Luzerner Pensionskasse", "Vita",
                  "Swiss Life", "AXA", "Helvetia", "Baloise", "Allianz", "Mobiliar", "PAX"]

ANBIETER_3A = ["VIAC", "frankly", "finpension", "Selma", "True Wealth", "Descartes", "Mobiliar", "PostFinance",
               "Raiffeisen", "UBS", "ZKB", "Zürcher Kantonalbank", "BLKB", "Basellandschaftliche", "Swissquote",
               "Migros Bank", "Valiant", "Swiss Life", "AXA", "Helvetia", "Baloise", "Allianz", "Vaudoise", "Pax",
               "Generali", "Zurich", "BHW"]


def nur_police(text: str) -> bool:
    """Police (Vertragsurkunde) ohne aktuelle Werte – Guthaben und Prämien stehen in der jährlichen Information."""
    return bool(re.search(r"^\s*Police\s*$", text, re.M) and re.search(r"prämienübersicht|versicherte leistungen", text, re.I)
                and not re.search(r"informationen über den versicherungsvertrag|gesamtguthaben des vertrags", text, re.I))


def _mobiliar_guthaben(text: str) -> dict:
    """Mobiliar «Informationen über den Versicherungsvertrag»: Gesamtguthaben (Summe unter den Anlagen),
    Projektion am Vertragsende, Rückkaufswert. Beträge mit Leerzeichen als Tausendertrennung («12 345.60»)."""
    erg: dict = {}
    zeilen = [z.strip() for z in text.splitlines()]
    nur_betrag = re.compile(r"^(?:CHF|Fr\.)?\s*(\d{1,3}(?:[ '’]\d{3})*[.,]\d{2})$")
    for i, z in enumerate(zeilen):
        if re.search(r"gesamtguthaben des vertrags", z, re.I) and "guthaben" not in erg:
            for x in zeilen[i + 1:i + 14]:
                m = nur_betrag.match(x)
                if m:
                    erg["guthaben"] = vi.zahl(m.group(1))
                    break
        if re.search(r"projektion des vertragsguthabens", z, re.I) and "projektion" not in erg:
            w = [v for v in _betraege(re.sub(r"\d{1,2}\.\d{1,2}\.\d{2,4}", " ", z)) if v >= 100]
            if w:
                erg["projektion"] = w[-1]
        if re.search(r"^rückkaufswert per", z, re.I) and "rueckkauf" not in erg:
            rest = re.sub(r"\d{1,2}\.\d{1,2}\.\d{2,4}", " ", z)
            w = [v for v in _betraege(rest) if v >= 100]
            if not w:
                for x in zeilen[i + 1:i + 4]:
                    m = nur_betrag.match(x)
                    if m:
                        w = [vi.zahl(m.group(1))]
                        break
            if w:
                erg["rueckkauf"] = w[-1]
    return erg


def tabellen(db) -> None:
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS vorsorge_dok (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dateiname TEXT NOT NULL,
            datei TEXT NOT NULL DEFAULT '',
            hochgeladen TEXT NOT NULL,
            typ TEXT NOT NULL DEFAULT 'sonstiges',
            person TEXT NOT NULL DEFAULT '',
            anbieter TEXT NOT NULL DEFAULT '',
            stichtag TEXT NOT NULL DEFAULT '',
            werte TEXT NOT NULL DEFAULT '{}',
            uebernommen TEXT NOT NULL DEFAULT '',
            quelle TEXT NOT NULL DEFAULT 'muster',
            text TEXT NOT NULL DEFAULT ''
        );
        """
    )


def ordner(daten: Path) -> Path:
    o = daten / "vorsorge"
    o.mkdir(parents=True, exist_ok=True)
    return o


# ---------------------------------------------------------------- Erkennung

def typ_erkennen(text: str) -> str:
    t = text.lower()
    punkte = {
        "pk_ausweis": sum(t.count(w) for w in ("vorsorgeausweis", "pensionskasse", "altersguthaben", "umwandlungssatz",
                                                "bvg", "invalidenrente", "einkauf")),
        "saeule3a": sum(t.count(w) for w in ("säule 3a", "saeule 3a", "3a-konto", "vorsorgekonto", "vorsorgefonds",
                                              "gebundene vorsorge", "vorsorgestiftung 3a")) * 2,
        "saeule3b": sum(t.count(w) for w in ("säule 3b", "saeule 3b", "säule-3b", "3b-konto", "3b-police", "freie vorsorge",
                                              "rückkaufswert", "erlebensfallkapital", "erlebensfall")) * 2,
        "ik_auszug": sum(t.count(w) for w in ("individuelles konto", "ik-auszug", "kontoauszug ahv",
                                               "ausgleichskasse", "beitragsjahre", "rentenvorausberechnung")) * 2,
    }
    beste = max(punkte, key=punkte.get)
    return beste if punkte[beste] >= 2 else "sonstiges"


def _betraege(zeile: str) -> list[float]:
    werte = []
    for m in re.finditer(r"(?<![\d.])(\d{1,3}(?:['’ ]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,3})?)(?![\d])", zeile):
        roh = m.group(1)
        try:
            w = vi.zahl(roh)
        except ValueError:
            continue
        if 1900 <= w <= 2100 and not re.search(r"[.,']", roh):
            continue  # Jahreszahl
        werte.append(w)
    return werte


RISIKO = ("iv_rente_pk", "iv_kinderrente_pk", "partnerrente_pk", "waisenrente_pk", "todesfallkapital_pk")


def _wert_nach(text: str, muster: str, prozent: bool = False, alter65: bool = False,
               hoechster: bool = False, zeile_max: bool = False) -> float | None:
    """Erster Betrag nach der Beschriftung. `hoechster`: der höchste Betrag aller passenden Zeilen – für
    Risikoleistungen, wo Ausweise oft BVG-Minimum und reglementarische Leistung nebeneinander zeigen
    (reglementarisch ≥ BVG)."""
    kandidaten = []
    zeilen = text.splitlines()
    for i, zeile in enumerate(zeilen):
        if not re.search(muster, zeile, re.I):
            continue
        rest = re.split(muster, zeile, maxsplit=1, flags=re.I)[-1]
        if not _betraege(rest) and i + 1 < len(zeilen):
            rest += " " + zeilen[i + 1]
        rest = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b", " ", rest)  # Datumsangaben entfernen
        werte = [w for w in _betraege(rest) if (w < 20 if prozent else w >= 100)]
        if not werte:
            continue
        bonus = 1 if alter65 and re.search(r"\b65\b", zeile) else 0
        # zeile_max: Spalten «BVG | total» (z. B. Asga «Altersguthaben / Austrittsleistung») – das Total ist das grössere
        kandidaten.append((bonus, max(werte) if hoechster or zeile_max else werte[-1] if alter65 else werte[0]))
    if not kandidaten:
        return None
    if hoechster:
        return max(w for _, w in kandidaten)
    if alter65:
        beste = max(b for b, _ in kandidaten)
        return max(w for b, w in kandidaten if b == beste)
    return kandidaten[0][1]


_ZAHL = r"(\d{1,3}(?:['’]\d{3})*(?:[.,]\d{2})?)"


def _pk_tabellen(text: str) -> dict:
    """Werte aus Tabellen, deren Beschriftung in der Zeile darüber steht (z. B. «Alter Alterskapital Altersrente»)."""
    erg: dict = {}
    zeilen = [z.strip() for z in text.splitlines()]
    for i, kopf in enumerate(zeilen):
        k = kopf.lower()
        # Leistungen im Alter: Zeilen «Alter Kapital Rente», Zeile mit Alter 65 bzw. die letzte
        if re.search(r"\balter\b.*alterskapital.*altersrente", k) and not _betraege(re.sub(r"\balter\b", "", k)):
            reihen = []
            for z in zeilen[i + 1:i + 8]:
                m = re.match(r"(\d{2})\s+" + _ZAHL + r"\s+" + _ZAHL + r"\b", z)
                if not m:
                    break
                reihen.append((int(m.group(1)), vi.zahl(m.group(2)), vi.zahl(m.group(3))))
            if reihen:
                alter, kapital, rente = next((r for r in reihen if r[0] == 65), reihen[-1])
                erg["ausweis_alterskapital"], erg["ausweis_altersrente"] = kapital, rente
        # Beiträge: «Ihr Beitrag  Ihre Altersgutschrift» / «pro Monat  123.45  678.90»
        if "altersgutschrift" in k and i + 1 < len(zeilen):
            spalten = re.findall(r"(?:sparbeitrag|risikobeitrag|altersgutschrift|beitrag)", k)
            werte = _betraege(zeilen[i + 1])
            if len(spalten) > 1 and len(werte) >= len(spalten):
                w = werte[spalten.index("altersgutschrift")]
                faktor = 12 if re.search(r"monat", zeilen[i + 1], re.I) else 1
                erg["sparbeitrag_jahr"] = round(w * faktor, 2)
    m = re.search(r"(?:alterskapital|altersguthaben|guthaben)\s+mit\s+(\d{1,2}(?:[.,]\d{1,3})?)\s*%\s+verzinst", text, re.I)
    if m:
        erg["zins"] = vi.zahl(m.group(1))
    return erg


_DATUM = (r"(\d{1,2}\.\s?\d{1,2}\.\s?\d{4}|\d{1,2}\.\s?(?:januar|februar|märz|maerz|april|mai|juni|juli|august|"
          r"september|oktober|november|dezember)\s+\d{4})")
# Datum gehört zu einer Person oder einem Ereignis, nicht zum Stand des Dokuments
_KEIN_STICHTAG = re.compile(r"geburt|geboren|jahrgang|eintritt|austritt|rücktritt|pensionier|rentenbeginn|alter\s*\d|"
                            r"zivilstand|heirat|scheidung|einkauf|vorbezug|bezug|fällig|ablauf|vertragsende|beginn",
                            re.I)
# je kleiner, desto eher der Stand (Stichtag) des Dokuments
_STICHWORT = [(r"stichtag", 0), (r"gültig\s+(?:ab|per)", 1), (r"stand(?:\s+(?:per|am))?", 1),
              (r"(?:ausweis|auszug|bescheinigung|vorsorgeausweis|kontoauszug)\s+(?:per|vom|zum)", 1), (r"per", 2),
              (r"datum", 3)]


def _stichtag(text: str) -> str:
    """Stand des Dokuments: Datum nach «Stichtag», «gültig ab», «Stand», «per» – nicht Geburts-, Eintritts- oder
    Bezugsdaten. Ohne Stichwort das jüngste 1.1. bzw. 31.12., das nicht zu einer Person gehört."""
    kandidaten = []
    for wort, rang in _STICHWORT:
        for m in re.finditer(rf"(?<![\wäöü]){wort}(?![\wäöü])[^\d\n]{{0,15}}{_DATUM}", text, re.I):
            vor = text[max(0, m.start() - 30):m.start() + len(m.group(0)) - len(m.group(1))]
            if _KEIN_STICHTAG.search(vor):
                continue
            try:
                kandidaten.append((rang, m.start(), vi.datum_iso(m.group(1))))
            except (ValueError, IndexError, AttributeError):
                pass
    if kandidaten:
        return min(kandidaten)[2]
    jahrestage = []
    for m in re.finditer(r"(?<!\d)(01\.\s?01\.|1\.\s?1\.|31\.\s?12\.)\s?(\d{4})", text):
        if _KEIN_STICHTAG.search(text[max(0, m.start() - 30):m.start()]):
            continue
        try:
            jahrestage.append(vi.datum_iso(m.group(1).replace(" ", "") + m.group(2)))
        except (ValueError, IndexError):
            pass
    heute = date.today()
    jahrestage = [d for d in jahrestage if d <= f"{heute.year + 1}-12-31"]
    if jahrestage:
        return max(jahrestage)
    # sonst das jüngste Datum der letzten drei Jahre, das nicht zu einer Person gehört (z. B. «Basel, 15.02.2026»)
    rest = []
    for m in re.finditer(_DATUM, text, re.I):
        if _KEIN_STICHTAG.search(text[max(0, m.start() - 30):m.start()]):
            continue
        try:
            d = vi.datum_iso(m.group(1))
        except (ValueError, IndexError, AttributeError):
            continue
        if f"{heute.year - 3}-01-01" <= d <= f"{heute.year + 1}-12-31":
            rest.append(d)
    return max(rest) if rest else ""


def erkennen(text: str) -> dict:
    erg = {"typ": typ_erkennen(text), "werte": {}, "stichtag": _stichtag(text), "anbieter": ""}
    if not text.strip():
        return erg
    m = re.search(r"(?i:versicherte person|versicherter|name|kontoinhaber(?:in)?)\s*:?[ \t]*"
                  r"((?:Herr|Frau)\s+)?([A-ZÄÖÜ][\w-]+(?:[ \t][A-ZÄÖÜ0-9][\w-]*)?)", text)
    if m:
        erg["person"] = m.group(2).strip()
    if erg["typ"] == "pk_ausweis":
        for schluessel, (_, _, muster) in WERTE_PK.items():
            w = _wert_nach(text, muster, prozent=schluessel in ("umwandlungssatz", "zins"), hoechster=schluessel in RISIKO,
                           alter65=schluessel in ("ausweis_alterskapital", "ausweis_altersrente", "kinderrente_alter"),
                           zeile_max=schluessel == "altersguthaben")
            if w is not None:
                erg["werte"][schluessel] = w
        erg["werte"].update(_pk_tabellen(text))
        m = re.search(r"(?:pensionskasse|vorsorgeeinrichtung|stiftung)\s*:?\s*([A-ZÄÖÜ][^\n]{2,60})", text)
        bekannt = next((a for a in PENSIONSKASSEN if re.search(rf"\b{re.escape(a)}\b", text, re.I)), "")
        erg["anbieter"] = bekannt or (m.group(1).strip() if m else "")
    elif erg["typ"] == "saeule3a" and nur_police(text):
        erg["anbieter"] = next((a for a in ANBIETER_3A if re.search(rf"\b{re.escape(a)}\b", text, re.I)), "")
    elif erg["typ"] == "saeule3b" and nur_police(text):
        erg["anbieter"] = next((a for a in ANBIETER_3A if re.search(rf"\b{re.escape(a)}\b", text, re.I)), "")
    elif erg["typ"] == "saeule3a":
        mob = _mobiliar_guthaben(text)
        w = mob.get("guthaben") or _wert_nach(
            text, r"(?:saldo|kontostand|(?<!vertrags)guthaben(?!s)|gesamtvermögen|vermögen total|total vermögen|depotwert)")
        if w is not None:
            erg["werte"]["guthaben_3a"] = w
        ohne_spar3a = "\n".join(z for z in text.splitlines()
                                if not re.search(r"sparprämie|sparbetrag|sparanteil|% der|anlage mit", z, re.I))
        w = _wert_nach(ohne_spar3a, r"(?:einzahlungen|einzahlung|beiträge|jahresprämie|prämie pro jahr|gesamtprämie)\s*(?:\d{4})?")
        if w is not None and w <= 40000:
            erg["werte"]["beitrag_3a"] = w
        erg["anbieter"] = next((a for a in ANBIETER_3A if re.search(rf"\b{re.escape(a)}\b", text, re.I)), "")
    elif erg["typ"] == "saeule3b":
        mob = _mobiliar_guthaben(text)
        if mob.get("rueckkauf") or mob.get("guthaben"):
            erg["werte"]["guthaben_3b"] = mob.get("rueckkauf") or mob["guthaben"]
        if mob.get("projektion"):
            erg["werte"]["erlebensfall_3b"] = mob["projektion"]
        ohne_spar = "\n".join(z for z in text.splitlines()
                              if not re.search(r"sparprämie|sparbetrag|sparanteil|% der|projektion|anlage mit|fondsgebunden",
                                               z, re.I))
        for schluessel, muster in (
                ("guthaben_3b", r"(?:rückkaufswert|vertragswert|policenwert|saldo|kontostand|guthaben|depotwert|vermögen total)"),
                ("praemie_3b", r"(?:jahresprämie|prämie pro jahr|jährliche prämie|gesamtprämie|prämie|einzahlungen|einzahlung|beiträge)"),
                ("erlebensfall_3b", r"(?:garantiertes |voraussichtliches )?erlebensfall(?:kapital|leistung|summe)?"),
                ("todesfall_3b", r"(?:todesfallkapital|todesfallsumme|todesfallleistung|leistung im todesfall|bei tod)")):
            if schluessel in erg["werte"]:
                continue
            w = _wert_nach(ohne_spar, muster)
            if w is not None:
                erg["werte"][schluessel] = w
        erg["anbieter"] = next((a for a in ANBIETER_3A if re.search(rf"\b{re.escape(a)}\b", text, re.I)), "")
    elif erg["typ"] == "ik_auszug":
        jahre = {}
        for zeile in text.splitlines():
            mj = re.match(r"\s*((?:19|20)\d{2})\b(.*)", zeile)
            if mj:
                werte = [w for w in _betraege(mj.group(2)) if w >= 100]
                if werte:
                    jahre[int(mj.group(1))] = jahre.get(int(mj.group(1)), 0) + werte[-1]
        if jahre:
            erg["werte"]["beitragsjahre"] = len(jahre)
            erg["werte"]["einkommen_durchschnitt"] = round(sum(jahre.values()) / len(jahre))
        w = _wert_nach(text, r"(?:voraussichtliche |monatliche )?altersrente")
        if w is not None:
            erg["werte"]["ahv_rente_monat"] = w
    return erg


ZIELE = {
    **{s: (b, z) for s, (b, z, _) in WERTE_PK.items()},
    "guthaben_3a": ("3a-Guthaben", "saeule3a.guthaben"),
    "beitrag_3a": ("3a-Beitrag pro Jahr", "saeule3a.beitrag_jahr"),
    "guthaben_3b": ("3b-Guthaben bzw. Rückkaufswert → Saldo unter Vermögen", "vermoegen"),
    "praemie_3b": ("3b-Prämie bzw. Einzahlung pro Jahr (nur Info)", ""),
    "erlebensfall_3b": ("Erlebensfallkapital (nur Info)", ""),
    "todesfall_3b": ("Todesfallleistung → Todesfallkapital Policen (ersetzt)", "risiko.todesfallkapital_extern"),
    "beitragsjahre": ("AHV-Beitragsjahre bisher", "ahv.beitragsjahre_bisher"),
    "einkommen_durchschnitt": ("Ø AHV-Einkommen", "ahv.einkommen_durchschnitt"),
    "ahv_rente_monat": ("AHV-Altersrente pro Monat laut Vorausberechnung", "ahv.rente_monat_ausweis"),
}


# ---------------------------------------------------------------- Speicher

def _nur_ziffern(t: str) -> str:
    return re.sub(r"\D", "", t or "")


def beitrag_aus_police(db, text: str, typ: str, anbieter: str = "") -> float | None:
    """Jahresauszüge (z. B. Mobiliar «Informationen über den Versicherungsvertrag») nennen die Prämie oft nicht – die
    Police unter Versicherungen schon: gleiche Policennummer, sonst die einzige Spar-Police desselben Anbieters mit
    derselben Vorsorgeart (gebunden = 3a, frei = 3b)."""
    try:
        vertraege = [v for v in vi.alle(db) if v.get("sparte") == "leben_3b" and float(v.get("praemie_jahr") or 0) > 0]
    except Exception:  # noqa: BLE001
        return None
    nummern = {_nur_ziffern(m) for m in re.findall(r"Police(?:n)?[- ]?(?:Nr\.?|nummer)\s*:?\s*([0-9][0-9. ]{4,20}[0-9])",
                                                    text, re.I)}
    nummern.discard("")
    for v in vertraege:
        if nummern and _nur_ziffern(v.get("police", "")) in nummern:
            return float(v["praemie_jahr"])
    gebunden = typ == "saeule3a"
    def ist_gebunden(v: dict) -> bool:
        t = " ".join(str(v.get(x) or "") for x in ("notiz", "text", "dateiname")).lower()
        return bool(re.search(r"gebundene vorsorge|säule 3a|\b3a\b", t))
    passend = [v for v in vertraege if anbieter and anbieter.lower() in str(v.get("versicherer") or "").lower()
               and ist_gebunden(v) == gebunden]
    return float(passend[0]["praemie_jahr"]) if len(passend) == 1 else None


def erkennen_db(db, text: str) -> dict:
    """Wie `erkennen`, ergänzt um Werte aus den übrigen Daten (Prämie der zugehörigen Police)."""
    e = erkennen(text)
    schl = {"saeule3a": "beitrag_3a", "saeule3b": "praemie_3b"}.get(e["typ"])
    if schl and schl not in e["werte"]:
        b = beitrag_aus_police(db, text, e["typ"], e.get("anbieter", ""))
        if b and (e["typ"] == "saeule3b" or b <= 40000):
            e["werte"][schl] = round(b, 2)
    return e


def hochladen(db, daten: Path, dateiname: str, inhalt: bytes) -> int:
    tabellen(db)
    text = vi.text_auslesen(dateiname, inhalt)
    e = erkennen_db(db, text)
    name = vi._sicherer_name(dateiname)
    cur = db.execute(
        "INSERT INTO vorsorge_dok (dateiname, hochgeladen, typ, person, anbieter, stichtag, werte, quelle, text) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (name, datetime.now().isoformat(timespec="seconds"), e["typ"], e.get("person", ""), e["anbieter"],
         e["stichtag"], json.dumps(e["werte"]), "muster" if text.strip() else "ohne Text", text))
    vid = cur.lastrowid
    pfad = ordner(daten) / f"{vid}{Path(name).suffix.lower() or '.pdf'}"
    pfad.write_bytes(inhalt)
    db.execute("UPDATE vorsorge_dok SET datei = ? WHERE id = ?", (pfad.name, vid))
    db.commit()
    return vid


def alle(db) -> list[dict]:
    tabellen(db)
    return [_mit_werten(r) for r in db.execute("SELECT * FROM vorsorge_dok ORDER BY hochgeladen DESC")]


def einer(db, did: int) -> dict | None:
    tabellen(db)
    r = db.execute("SELECT * FROM vorsorge_dok WHERE id = ?", (did,)).fetchone()
    return _mit_werten(r) if r else None


def _mit_werten(r) -> dict:
    d = dict(r)
    d["werte"] = json.loads(d["werte"] or "{}")
    return d


def speichern(db, did: int, typ: str, person: str, werte: dict, quelle: str | None = None) -> None:
    db.execute("UPDATE vorsorge_dok SET typ = ?, person = ?, werte = ?" + (", quelle = ?" if quelle else "")
               + " WHERE id = ?", (typ, person, json.dumps(werte), *([quelle] if quelle else []), did))
    db.commit()


def neueste(doks: list[dict], typen: tuple[str, ...]) -> list[dict]:
    """Je Typ, Person und Anbieter nur das neueste Dokument (Stichtag, sonst Hochladedatum) – ältere Jahrgänge
    bleiben als Archiv, erscheinen aber z. B. im Notfallordner nicht mehrfach."""
    beste: dict[tuple, dict] = {}
    for d in doks:
        if d["typ"] not in typen:
            continue
        schl = (d["typ"], str(d.get("person") or "").strip().lower(),
                str(d.get("anbieter") or "").strip().lower())          # ohne Anbieter: je Typ und Person
        datum = (d.get("stichtag") or "", d.get("hochgeladen") or "")
        if schl not in beste or datum > (beste[schl].get("stichtag") or "", beste[schl].get("hochgeladen") or ""):
            beste[schl] = d
    return [d for d in doks if d in beste.values()]


def loeschen(db, daten: Path, did: int) -> None:
    d = einer(db, did)
    if d and d["datei"]:
        (ordner(daten) / d["datei"]).unlink(missing_ok=True)
    db.execute("DELETE FROM vorsorge_dok WHERE id = ?", (did,))
    db.commit()


def uebernehmen(k: dict, dok: dict, person_index: int, schluessel: list[str]) -> list[str]:
    """Ausgewählte Werte in personen.<i> der Konfiguration schreiben. Gibt die Beschriftungen zurück."""
    p = k["personen"][person_index]
    erledigt = []
    for s in schluessel:
        if s not in dok["werte"] or s not in ZIELE or not ZIELE[s][1] or ZIELE[s][1] == "vermoegen":
            continue
        ziel = ZIELE[s][1].split(".")
        obj = p
        for teil in ziel[:-1]:
            obj = obj.setdefault(teil, {})
        alt = obj.get(ziel[-1])
        wert = dok["werte"][s]
        obj[ziel[-1]] = int(round(wert)) if isinstance(alt, int) and not isinstance(alt, bool) else float(wert)
        erledigt.append(ZIELE[s][0])
    if dok["typ"] == "pk_ausweis" and dok.get("stichtag") and "altersguthaben" in schluessel:
        p["pk"]["stand"] = dok["stichtag"]
    return erledigt


WERTE_JE_TYP = {
    "pk_ausweis": list(WERTE_PK),
    "saeule3a": ["guthaben_3a", "beitrag_3a"],
    "saeule3b": ["guthaben_3b", "praemie_3b", "erlebensfall_3b", "todesfall_3b"],
    "ik_auszug": ["beitragsjahre", "einkommen_durchschnitt", "ahv_rente_monat"],
}


def konto_3b_vorschlag(dok: dict, person: str) -> str:
    return " ".join(x for x in ("3b", dok.get("anbieter") or "", person) if x).strip()


def guthaben_3b_uebernehmen(k: dict, db, dok: dict, person: str, konto: str) -> str:
    """3b-Guthaben als Saldo eines Vorsorge-Kontos unter «Vermögen»; verpfändete 3b unter Wohnen gleich nachführen."""
    import vermoegen as vm
    wert = float(dok["werte"]["guthaben_3b"])
    konto = (konto or konto_3b_vorschlag(dok, person)).strip()
    kid = vm.konto_anlegen(db, konto, "vorsorge", person)
    tag = dok.get("stichtag") or date.today().isoformat()
    vm.saldo_setzen(db, kid, tag, wert)
    for e in (k.get("wohnen") or {}).get("verpfaendet") or []:
        if str(e.get("name", "")).strip().lower() == konto.lower():
            e["guthaben"] = int(round(wert))
    return f"3b-Guthaben als Saldo «{konto}»"


KI_ANWEISUNG = """Lies dieses Schweizer Vorsorgedokument ({typ}) und antworte NUR mit einem JSON-Objekt.
Mögliche Schlüssel (nur vorhandene Werte, Zahlen ohne Tausendertrennzeichen, Renten pro Jahr):
{schluessel}, stichtag (JJJJ-MM-TT), anbieter, person.

Dokument:
{text}"""


def ki_auslesen(dok: dict, entity_id: str) -> dict:
    schluessel = ", ".join(f"{s} ({b})" for s, (b, _) in ZIELE.items())
    anweisung = KI_ANWEISUNG.format(typ=TYPEN.get(dok["typ"], "Vorsorge"), schluessel=schluessel, text=dok["text"][:30000])
    roh = vi.ki_aufgabe(anweisung, entity_id, "Vorsorgedokument auslesen")
    werte = {s: float(vi.zahl(str(v))) for s, v in roh.items() if s in ZIELE and v not in (None, "")}
    return {"werte": werte, "stichtag": str(roh.get("stichtag") or dok["stichtag"]),
            "anbieter": str(roh.get("anbieter") or dok["anbieter"])}
