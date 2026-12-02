"""Geld zwischen den Generationen: erwartete Erbschaften und Erbvorbezüge von den Eltern, Schenkungen an die Kinder,
Unterstützung der Eltern.

Posten unter `generationen.posten` (je Eintrag: art, person, wer, betrag, jahr, bis):
- `erbe` / `vorbezug`: erwartet bzw. erhalten von `wer` (z. B. «Eltern Anna») an `person` – einmalig im `jahr`.
- `schenkung`: an ein Kind (`wer`) von `person` – einmalig.
- `unterstuetzung`: an `wer` von `person`, `betrag` pro Jahr von `jahr` bis `bis`.

Die Seite zeigt die Flüsse Jahr für Jahr (heutige Franken), was davon bis zur Pensionierung zusammenkommt, und
Hinweise zu Steuern (Wohnkanton der Erblasser bzw. Schenkenden), Pflichtteil, Ausgleichung, Vermögensverzicht bei
Ergänzungsleistungen und zum Unterstützungsabzug. Vereinfachte Übersicht, keine Rechtsberatung.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

ARTEN = {"erbe": "Erbschaft (erwartet)", "vorbezug": "Erbvorbezug / Schenkung erhalten",
         "schenkung": "Schenkung an ein Kind", "unterstuetzung": "Unterstützung (pro Jahr)"}
REIN = ("erbe", "vorbezug")
VERZICHT_ABNAHME = 10_000          # ELG Art. 17e: Vermögensverzicht sinkt jährlich um 10'000


@dataclass
class Posten:
    nr: int
    art: str
    person: str
    wer: str
    betrag: float
    jahr: int
    bis: int

    @property
    def total(self) -> float:
        if self.art == "unterstuetzung":
            return self.betrag * max(1, self.bis - self.jahr + 1)
        return self.betrag

    @property
    def rein(self) -> bool:
        return self.art in REIN


@dataclass
class Plan:
    posten: list[Posten]
    jahre: dict[int, float]                # Jahr → netto (+ rein, − raus)
    rein: float
    raus: float
    bis_pension: dict[str, float]          # Person → netto bis zur Pensionierung
    verzicht: list[tuple[str, int, float]] = field(default_factory=list)   # (Person, Jahr Pflegeeintritt, Rest)
    hinweise: list[str] = field(default_factory=list)


def posten(k: dict) -> list[Posten]:
    erg = []
    for i, p in enumerate((k.get("generationen") or {}).get("posten") or []):
        try:
            jahr = int(p.get("jahr") or date.today().year)
            erg.append(Posten(i, str(p.get("art") or "erbe"), str(p.get("person") or ""), str(p.get("wer") or ""),
                              float(p.get("betrag") or 0), jahr, int(p.get("bis") or jahr)))
        except (TypeError, ValueError):
            continue
    return erg


def _chf(v: float) -> str:
    from tausender import TS
    return f"CHF {v:,.0f}" >> TS


def rechnen(k: dict, heute: date | None = None) -> Plan:
    import pflege as pf
    import vorsorge as vs
    heute = heute or date.today()
    ps = posten(k)
    jahre: dict[int, float] = {}
    for p in ps:
        for j in (range(p.jahr, p.bis + 1) if p.art == "unterstuetzung" else [p.jahr]):
            jahre[j] = jahre.get(j, 0.0) + (p.betrag if p.rein else -p.betrag)
    bis_pension = {}
    for person in k["personen"]:
        pj = vs.pensionsjahr(person)
        bis_pension[person["name"]] = sum(
            (p.betrag if p.rein else -p.betrag) * (len(range(max(p.jahr, heute.year), min(p.bis, pj) + 1))
                                                   if p.art == "unterstuetzung" else 1)
            for p in ps if p.person == person["name"] and (p.art == "unterstuetzung" or heute.year <= p.jahr <= pj))
    plan = Plan(ps, dict(sorted(jahre.items())), sum(p.total for p in ps if p.rein),
                sum(p.total for p in ps if not p.rein), bis_pension)
    # Vermögensverzicht: Schenkungen zählen bei Ergänzungsleistungen weiter mit (−10'000 pro Jahr)
    eintritt = int(pf.konfiguration(k)["eintritt_alter"])
    for person in k["personen"]:
        gj = vs.geburtsjahr(person)
        j_heim = gj + eintritt
        rest = sum(max(0.0, p.betrag - VERZICHT_ABNAHME * max(0, j_heim - p.jahr - 1))
                   for p in ps if p.art == "schenkung" and p.person == person["name"] and p.jahr <= j_heim)
        if rest > 0:
            plan.verzicht.append((person["name"], j_heim, round(rest)))
    plan.hinweise = _hinweise(k, plan)
    return plan


def _hinweise(k: dict, plan: Plan) -> list[str]:
    h = []
    kanton = str(k["haushalt"].get("kanton") or "").upper()
    arten = {p.art for p in plan.posten}
    if arten & {"erbe", "vorbezug"}:
        h.append("Erbschafts- und Schenkungssteuer richtet sich nach dem Wohnkanton der Verstorbenen bzw. Schenkenden "
                 "(Liegenschaften: nach dem Ort der Liegenschaft). Nachkommen sind in fast allen Kantonen befreit "
                 + ("– in BL ebenfalls." if kanton == "BL" else "– für den Wohnkanton der Eltern prüfen."))
        h.append("Erbvorbezüge werden bei der Erbteilung unter Geschwistern in der Regel ausgeglichen (ZGB Art. 626) – "
                 "das spätere Erbe fällt entsprechend kleiner aus.")
        if k["haushalt"].get("zivilstand", "verheiratet") != "verheiratet" and len(k["personen"]) > 1:
            h.append("Im Konkubinat gehört ein Erbe allein der erbenden Person. Fliesst es ins gemeinsame Haus "
                     "(z. B. Amortisation), im Konkubinatsvertrag festhalten, wem welcher Anteil zusteht.")
    if "schenkung" in arten:
        h.append("Schenkungen an Kinder sind "
                 + ("in BL steuerfrei. " if kanton == "BL" else "in den meisten Kantonen steuerfrei. ")
                 + "Sie zählen beim Pflichtteil anderer Erben mit (Nachkommen: halber gesetzlicher Erbteil) und gelten als "
                 "Erbvorbezug, wenn nichts anderes festgehalten ist.")
    for person, j, rest in plan.verzicht:
        h.append(f"{person}: Bei einem Heimeintritt um {j} zählten von den Schenkungen noch rund {_chf(rest)} als "
                 "Vermögensverzicht bei den Ergänzungsleistungen (sinkt um CHF 10'000 pro Jahr).")
    if "unterstuetzung" in arten:
        h.append("Unterstützung bedürftiger Eltern: Unterstützungsabzug in der Steuererklärung, wenn die Eltern ihren "
                 "Unterhalt nicht selbst bestreiten können (Bund und Kanton; Belege aufbewahren). Eine Pflicht zur "
                 "Verwandtenunterstützung besteht nur in günstigen Verhältnissen (ZGB Art. 328).")
    if not plan.posten:
        h.append("Noch keine Posten erfasst. Beispiele: erwartetes Erbe der Eltern, Erbvorbezug fürs Haus, Ausbildung "
                 "oder Startkapital für die Kinder, monatliche Unterstützung der Eltern.")
    return h
