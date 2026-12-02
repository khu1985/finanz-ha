"""Nebenerwerb bzw. Selbständigkeit: Was bleibt von einem zusätzlichen Gewinn – und was ändert sich bei Vorsorge
und Absicherung?

`nebenerwerb` (Liste): person, gewinn (pro Jahr, nach Geschäftsaufwand), art («neben» = neben einer Anstellung,
«haupt» = ganz selbständig, ohne Pensionskasse).

AHV/IV/EO der Selbständigen 2026 (`kennzahlen` übersteuerbar): 10.0 % ab 60'500, sinkende Skala ab 10'100 mit
5.371 %, Mindestbeitrag 530 (bei Nebenerwerb unter 10'100: tiefster Satz); Nebenerwerb bis 2'500 nur auf Wunsch.
Die sinkende Skala ist hier linear angenähert. Säule 3a: mit Pensionskasse bleibt es beim kleinen Maximum; ohne
Pensionskasse 20 % des Erwerbseinkommens, höchstens 36'288. Steuern mit dem Tarif der Steuereinheit (Mehreinkommen
nach Abzug der AHV-Beiträge).
"""
from __future__ import annotations

from dataclasses import dataclass, field

STANDARD = {"ahv_satz": 10.0, "ahv_satz_min": 5.371, "ahv_skala_unten": 10_100, "ahv_skala_oben": 60_500,
            "ahv_mindestbeitrag": 530, "ahv_freigrenze_neben": 2_500, "dreia_gross": 36_288, "dreia_gross_satz": 20.0}


@dataclass
class Fall:
    nr: int
    person: str
    art: str
    gewinn: float
    ahv: float
    steuern: float
    netto: float
    dreia_max: float           # zusätzlich möglicher 3a-Betrag
    dreia_ersparnis: float     # Steuerersparnis, wenn voll einbezahlt
    hinweise: list[str] = field(default_factory=list)


def werte(k: dict) -> dict:
    return STANDARD | {x: k["kennzahlen"][x] for x in STANDARD if x in k.get("kennzahlen", {})}


def ahv_beitrag(gewinn: float, neben: bool, w: dict) -> float:
    if gewinn <= 0:
        return 0.0
    if neben and gewinn <= w["ahv_freigrenze_neben"]:
        return 0.0
    unten, oben = float(w["ahv_skala_unten"]), float(w["ahv_skala_oben"])
    if gewinn >= oben:
        satz = float(w["ahv_satz"])
    elif gewinn <= unten:
        if not neben:
            return float(w["ahv_mindestbeitrag"])
        satz = float(w["ahv_satz_min"])
    else:
        satz = float(w["ahv_satz_min"]) + (float(w["ahv_satz"]) - float(w["ahv_satz_min"])) * (gewinn - unten) / (oben - unten)
    return round(gewinn * satz / 100)


def rechnen(k: dict) -> list[Fall]:
    import steuern as st
    w = werte(k)
    namen = {p["name"]: p for p in k["personen"]}
    erg = []
    for i, n in enumerate(k.get("nebenerwerb") or []):
        person = str(n.get("person") or k["personen"][0]["name"])
        if person not in namen:
            continue
        try:
            gewinn = float(n.get("gewinn") or 0)
        except (TypeError, ValueError):
            continue
        art = "haupt" if n.get("art") == "haupt" else "neben"
        ahv = ahv_beitrag(gewinn, art == "neben", w)
        steuer = -st.ersparnis_abzug(k, -(gewinn - ahv), person)["total"] if gewinn > ahv else 0.0
        p = namen[person]
        pk = float((p.get("pk") or {}).get("altersguthaben") or 0) > 0 or float(p.get("lohn_brutto") or 0) > float(k["kennzahlen"].get("bvg_eintrittsschwelle", 22_680))
        hinweise = []
        if art == "haupt" or not pk:
            netto_erwerb = max(0.0, gewinn - ahv)
            dreia = min(float(w["dreia_gross"]), netto_erwerb * float(w["dreia_gross_satz"]) / 100)
            hinweise.append(f"Ohne Pensionskasse: «grosse» Säule 3a bis 20 % des Erwerbseinkommens "
                            f"(höchstens {w['dreia_gross']:,.0f}).".replace(",", "'"))
        else:
            dreia = 0.0
            hinweise.append("Mit Pensionskasse aus der Anstellung bleibt es beim kleinen 3a-Maximum – der Nebenerwerb "
                            "erhöht es nicht. Freiwillige BVG-Versicherung des Nebenerwerbs bei der Auffangeinrichtung "
                            "möglich.")
        ersparnis = st.ersparnis_abzug(k, dreia, person)["total"] if dreia else 0.0
        if art == "neben" and gewinn <= w["ahv_freigrenze_neben"]:
            hinweise.append("Bis CHF 2'500 Nebenerwerb pro Jahr werden AHV-Beiträge nur auf Wunsch erhoben.")
        hinweise.append("Bei der Ausgleichskasse als selbständig anmelden; die Beiträge werden zuerst provisorisch "
                        "erhoben und nach der Steuerveranlagung abgerechnet – Rückstellung bilden.")
        if art == "haupt":
            hinweise.append("Ohne Anstellung fehlen Unfallversicherung (UVG), Krankentaggeld und Pensionskasse: "
                            "Unfall in der Krankenkasse einschliessen, Taggeld- und Risikoversicherung prüfen.")
        erg.append(Fall(i, person, art, gewinn, ahv, round(steuer), round(gewinn - ahv - steuer), round(dreia),
                        round(ersparnis), hinweise))
    return erg
