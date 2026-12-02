"""Auszeit: Sabbatical, unbezahlter Urlaub oder Weiterbildung – was kostet sie, und welche Lücken entstehen?

`auszeit` (Liste): person, beginn (YYYY-MM), monate, lohn (% des Lohns während der Auszeit, 0 = unbezahlt),
kosten (Weiterbildung, Reise … einmalig), pk_weiter («ja»: Spar- und Risikobeiträge der PK selbst weiterzahlen).

- Lohnausfall: Bruttolohn × Monate/12 × (1 − Lohn %); netto mit `auszeit.sozialabzuege` (13 %).
- Steuern: im Auszeitjahr tiefer (Tarif der Steuereinheit) – die Rechnung kommt erst im Folgejahr.
- PK: ohne Lohn keine Altersgutschriften → kleineres Guthaben bzw. tiefere Rente mit dem Umwandlungssatz; die
  Risikodeckung endet meist einen Monat nach dem Lohn.
- AHV: Ein Beitragsjahr fehlt nur, wenn im Kalenderjahr weder Lohn noch Beiträge als Nichterwerbstätige anfallen; bei
  tiefem Jahreslohn können Beiträge als Nichterwerbstätige nötig sein.
- Unfall: Nichtberufsunfall-Deckung endet 31 Tage nach dem Lohn – Abredeversicherung (bis 6 Monate) oder Unfall in
  der Krankenkasse einschliessen.
- Säule 3a: im Jahr ohne Erwerbseinkommen keine Einzahlung möglich.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

STANDARD = {"sozialabzuege": 13.0}


@dataclass
class Fall:
    nr: int
    person: str
    beginn: date
    monate: int
    lohn_prozent: float
    brutto_ausfall: float
    netto_ausfall: float
    steuern_gespart: float
    kosten: float
    pk_gutschriften: float          # entgangene Altersgutschriften
    pk_rente_weniger: float         # pro Jahr ab der Pensionierung
    pk_selbst: float                # Beiträge, wenn die PK weitergeführt wird (AN + AG)
    total: float                    # was die Auszeit unter dem Strich kostet
    frei: float                     # frei verfügbares Vermögen heute
    hinweise: list[str] = field(default_factory=list)


def _chf(v: float) -> str:
    from tausender import TS
    return f"CHF {v:,.0f}" >> TS


def rechnen(k: dict, db, heute: date | None = None) -> list[Fall]:
    import steuern as st
    import vermoegen as vm
    import vorsorge as vs
    heute = heute or date.today()
    c = STANDARD | (k.get("auszeit_annahmen") or {})
    namen = {p["name"]: p for p in k["personen"]}
    try:
        frei = float(vm.nettovermoegen(db)["frei"])
    except Exception:  # noqa: BLE001
        frei = 0.0
    erg = []
    for i, a in enumerate(k.get("auszeit") or []):
        p = namen.get(str(a.get("person") or ""))
        if not p:
            continue
        try:
            b = str(a.get("beginn") or f"{heute.year + 1}-01")
            beginn = date(int(b[:4]), int(b[5:7] or 1), 1)
            monate = max(1, min(24, int(float(a.get("monate") or 3))))
            prozent = max(0.0, min(100.0, float(a.get("lohn") or 0)))
            kosten = float(a.get("kosten") or 0)
        except (TypeError, ValueError):
            continue
        lohn = float(p.get("lohn_brutto") or 0)
        brutto = lohn * monate / 12 * (1 - prozent / 100)
        netto = brutto * (1 - float(c["sozialabzuege"]) / 100)
        gespart = st.ersparnis_abzug(k, brutto * (1 - float(c["sozialabzuege"]) / 100), p["name"])["total"] if brutto else 0
        # PK: entgangene Altersgutschriften (AN + AG), mit Zins bis zur Pensionierung, in eine Rente umgerechnet
        cfg = p.get("pk") or {}
        kz = k["kennzahlen"]
        alter = beginn.year - vs.geburtsjahr(p)
        if float(cfg.get("sparbeitrag_jahr") or 0) > 0:
            gutschrift_jahr = float(cfg["sparbeitrag_jahr"])
        else:
            gutschrift_jahr = vs.bvg_koordinierter_lohn(lohn, kz) * vs.bvg_gutschriftsatz(alter, kz) / 100
        pk_luecke = gutschrift_jahr * monate / 12 * (1 - prozent / 100)
        zins = float(cfg.get("zins", kz["bvg_mindestzins"])) / 100
        jahre = max(0, vs.pensionsjahr(p) - beginn.year)
        uws = float(cfg.get("umwandlungssatz", kz["bvg_umwandlungssatz"])) / 100
        rente_weniger = pk_luecke * (1 + zins) ** jahre * uws
        weiter = str(a.get("pk_weiter") or "").lower() in ("ja", "1", "true")
        pk_selbst = pk_luecke * 1.1 if weiter else 0.0          # Spar- plus rund 10 % Risiko- und Verwaltungskosten
        total = netto - gespart + kosten + pk_selbst
        h = []
        ende = date(beginn.year + (beginn.month - 1 + monate) // 12, (beginn.month - 1 + monate) % 12 + 1, 1)
        ganzes_jahr = any(date(j, 1, 1) >= beginn and date(j + 1, 1, 1) <= ende for j in range(beginn.year, ende.year + 1))
        if ganzes_jahr and prozent == 0:
            h.append("Ein ganzes Kalenderjahr ohne Lohn: Bei der Ausgleichskasse als Nichterwerbstätige(r) anmelden "
                     "(Beitrag nach Vermögen, mindestens CHF 530), sonst fehlt ein AHV-Beitragsjahr. Kein 3a in diesem Jahr.")
        else:
            h.append("Mit Lohn im gleichen Kalenderjahr bleibt das AHV-Beitragsjahr in der Regel erhalten – bei tiefem "
                     "Jahreslohn prüfen, ob Beiträge als Nichterwerbstätige(r) nötig sind.")
        if prozent == 0:
            h.append("Unfall: Die Deckung für Nichtberufsunfälle endet 31 Tage nach dem letzten Lohn – beim Arbeitgeber "
                     "die Abredeversicherung (bis 6 Monate) abschliessen oder Unfall in der Krankenkasse einschliessen.")
            h.append("Pensionskasse: Die Risikodeckung (Invalidität, Tod) endet meist einen Monat nach dem Lohn – mit "
                     "der Kasse klären, ob sie gegen Beitrag weiterläuft.")
        if pk_luecke and not weiter:
            h.append(f"PK: {_chf(pk_luecke)} weniger Altersgutschriften – später mit einem Einkauf schliessen "
                     "(steuerlich abziehbar).")
        if netto + kosten > frei:
            h.append("Die Auszeit kostet mehr als das frei verfügbare Vermögen – vorher ansparen (Sparziel anlegen).")
        h.append("Die Steuerrechnung für das Auszeitjahr kommt im Folgejahr – sie ist tiefer, die provisorischen "
                 "Raten anpassen lassen.")
        erg.append(Fall(i, p["name"], beginn, monate, prozent, round(brutto), round(netto), round(gespart), round(kosten),
                        round(pk_luecke), round(rente_weniger), round(pk_selbst), round(total), round(frei), h))
    return erg
