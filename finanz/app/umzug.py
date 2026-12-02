"""Umzug: Gemeinden im gleichen Kanton nach Steuern, Krankenkasse, Wohnkosten und Arbeitsweg vergleichen.

`umzug`: wohnkosten_heute (pro Monat), arbeitsweg_km_heute (einfach, alle Erwerbstätigen zusammen), km_kosten (0.70),
arbeitstage (220) und `gemeinden` (Liste: name, steuerfuss in % der Staatssteuer, region (Prämienregion), wohnkosten
pro Monat, arbeitsweg_km).

Steuern: In Kantonen mit Gemeindezuschlag (z. B. BL) bleibt die Staatssteuer gleich; die Gemeindesteuer ist
Staatssteuer × Steuerfuss. Die App teilt die heutige Staats- und Gemeindesteuer jeder Steuereinheit mit dem heutigen
Steuerfuss auf und rechnet mit dem Fuss der neuen Gemeinde. Krankenkasse: günstigstes Angebot mit gleicher Franchise
und gleichem Modell in der neuen Prämienregion gegenüber der heutigen Region. Ein Wechsel des Kantons ändert den
Tarif – dafür ist der Vergleich nicht gedacht.
"""
from __future__ import annotations

from dataclasses import dataclass, field

STANDARD = {"km_kosten": 0.70, "arbeitstage": 220}


@dataclass
class Gemeinde:
    nr: int | None                # None = heute
    name: str
    steuerfuss: float
    region: int | None
    steuern: float                # Staats- und Gemeindesteuer pro Jahr
    krankenkasse: float | None    # Grundversicherung des Haushalts pro Jahr (gleiche Kasse/Modell/Franchise)
    wohnen: float                 # pro Jahr
    pendeln: float                # pro Jahr
    total: float = 0.0
    differenz: float = 0.0        # gegenüber heute (+ = teurer)
    hinweise: list[str] = field(default_factory=list)


def konfiguration(k: dict) -> dict:
    return STANDARD | (k.get("umzug") or {})


def _fuss_heute(k: dict, e) -> float:
    return float(e.st.get("gemeindesteuerfuss") or k["steuern"].get("gemeindesteuerfuss") or 0)


def steuern_bei(k: dict, fuss: float | None) -> float:
    import steuern as st
    total = 0.0
    for e in st.einheiten(k):
        kg = st.kantonssteuer(float(e.st["steuerbar_kanton"]), e.st)
        f0 = _fuss_heute(k, e)
        if not f0 or fuss is None:          # ohne heutigen Steuerfuss lässt sich die Gemeindesteuer nicht abtrennen
            total += kg
            continue
        total += kg / (1 + f0 / 100) * (1 + fuss / 100)
    return round(total)


def kk_bei(k: dict, db, region: int | None) -> float | None:
    import kkpraemien as kp
    import krankenkasse as kk
    import versicherungen as vi
    kanton = str(k["haushalt"].get("kanton") or "").upper()
    js = kp.jahre(db, kanton) if kanton else []
    if not js or region is None:
        return None
    summe = 0.0
    vertraege = vi.alle(db)
    for p in kk.personen(k, vertraege):
        typ = kp.MODELL_TYP.get(p.modell, "BASE")
        alle = kp.angebote(db, kanton, int(region), "KIN" if p.kind else "ERW", p.unfall, p.kosten_jahr, js[0])
        a = next((a for a in alle if a.franchise == p.franchise and kp._typ_von(a) == typ), None)
        if a is None:
            return None
        summe += a.praemie_monat * 12
    return round(summe)


def region_heute(k: dict, db) -> int | None:
    import kkpraemien as kp
    import versicherungen as vi
    r = (k.get("krankenkasse") or {}).get("region")
    if str(r or "").strip().isdigit():
        return int(r)
    return kp.region_aus_policen(vi.alle(db), str(k["haushalt"].get("kanton") or ""))


def vergleich(k: dict, db) -> list[Gemeinde]:
    import steuern as st
    c = konfiguration(k)
    pendel = float(c["km_kosten"]) * 2 * float(c["arbeitstage"])
    r0 = region_heute(k, db)
    fuss0 = _fuss_heute(k, st.einheiten(k)[0])
    heute = Gemeinde(None, "heute", fuss0, r0, steuern_bei(k, None), kk_bei(k, db, r0),
                     float(c.get("wohnkosten_heute") or 0) * 12, float(c.get("arbeitsweg_km_heute") or 0) * pendel)
    erg = [heute]
    for i, g in enumerate(c.get("gemeinden") or []):
        try:
            fuss = float(g.get("steuerfuss") or 0)
            region = int(g["region"]) if str(g.get("region") or "").strip().isdigit() else r0
            erg.append(Gemeinde(i, str(g.get("name") or f"Gemeinde {i + 1}"), fuss, region, steuern_bei(k, fuss),
                                kk_bei(k, db, region),
                                float(g.get("wohnkosten") or c.get("wohnkosten_heute") or 0) * 12,
                                float(g.get("arbeitsweg_km") or 0) * pendel))
        except (TypeError, ValueError):
            continue
    for g in erg:
        kk_ = g.krankenkasse if g.krankenkasse is not None else (heute.krankenkasse or 0)
        g.total = round(g.steuern + kk_ + g.wohnen + g.pendeln)
        if g.krankenkasse is None and g.nr is not None:
            g.hinweise.append("Krankenkasse wie heute gerechnet (Prämien der Region nicht geladen).")
    for g in erg:
        g.differenz = round(g.total - heute.total)
    return erg
