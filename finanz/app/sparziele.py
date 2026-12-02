"""Sparziele: benannte Ziele mit Betrag und Datum (Renovation, Auto, Reise, Ausbildung …).

`sparziele` (Liste): name, betrag, datum (YYYY-MM), konto (Name eines Kontos unter Vermögen, optional), stand (von
Hand, wenn kein Konto). Je Ziel: Stand (Saldo des Kontos bzw. von Hand), Fortschritt, Monate bis zum Datum und der
nötige Betrag pro Monat. Zusammen mit dem geplanten Sparen (`personen[].sparen_monat`) zeigt die Seite, ob alle Ziele
neben dem Vorsorgesparen Platz haben.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import ampel as am


@dataclass
class Ziel:
    nr: int
    name: str
    betrag: float
    datum: date
    konto: str
    stand: float
    monate: int
    noetig_monat: float
    status: str

    @property
    def fortschritt(self) -> float:
        return min(100.0, self.stand / self.betrag * 100) if self.betrag else 0.0


def _datum(t: str) -> date | None:
    t = str(t or "").strip()
    try:
        if len(t) == 7:
            return date(int(t[:4]), int(t[5:7]), 1)
        return date.fromisoformat(t[:10])
    except ValueError:
        return None


def rechnen(k: dict, db, heute: date | None = None) -> list[Ziel]:
    import vermoegen as vm
    heute = heute or date.today()
    konten = {x["name"].lower(): x["wert"] for x in vm.konten(db) if not x.get("aufgeloest")}
    erg = []
    for i, z in enumerate(k.get("sparziele") or []):
        d = _datum(z.get("datum"))
        try:
            betrag = float(z.get("betrag") or 0)
        except (TypeError, ValueError):
            continue
        if not d or betrag <= 0:
            continue
        konto = str(z.get("konto") or "")
        stand = float(konten.get(konto.lower(), 0.0)) if konto else float(z.get("stand") or 0)
        monate = max(0, (d.year - heute.year) * 12 + d.month - heute.month)
        rest = max(0.0, betrag - stand)
        noetig = rest / monate if monate else rest
        if rest <= 0:
            status = am.GRUEN
        elif monate == 0:
            status = am.ROT
        else:
            status = am.GRAU
        erg.append(Ziel(i, str(z.get("name") or "Ziel"), betrag, d, konto, round(stand), monate, round(noetig),
                        status))
    erg.sort(key=lambda z: z.datum)
    return erg


def tragbar(k: dict, ziele: list[Ziel]) -> tuple[float, float]:
    """(nötig pro Monat für alle offenen Ziele, geplantes Sparen pro Monat)"""
    sparen = sum(float(p.get("sparen_monat") or 0) for p in k["personen"])
    return round(sum(z.noetig_monat for z in ziele if z.status != am.GRUEN)), round(sparen)
