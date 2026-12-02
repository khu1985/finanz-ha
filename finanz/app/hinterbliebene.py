"""Tod eines Partners im Ruhestand: Reicht das Geld für den Überlebenden – und mit welcher Bezugsvariante?

Je Person P, die mit `entnahme.tod_alter` (Standard 80) stirbt, und je Variante des Entnahmeplans (Rente, wie
eingestellt, halb/halb, Kapital):
- Vermögen beim Tod aus dem Entnahmeplan: Ehepaar je die Hälfte der gemeinsamen Einheit, Konkubinat je die eigene.
- Erbe an den Überlebenden: Ehepaar ohne Testament die Hälfte (neben Kindern) bzw. alles, mit Testament ¾ bzw. alles;
  Konkubinat ohne Testament nichts, mit Testament die verfügbare Quote (½ neben Kindern, sonst alles) minus
  Erbschaftssteuer (Nachlass-Checkliste «Testament»).
- Renten danach: eigene AHV (Ehepaar: ohne Plafonierung, mit Verwitwetenzuschlag 20 %, höchstens Maximalrente; bzw.
  80 % der Rente des Verstorbenen, falls höher), eigene PK-Rente und die Partnerrente der PK des Verstorbenen –
  `pk.partnerrente_anteil` (Standard 60 %) seiner Altersrente; im Konkubinat nur, wenn die Partnerschaft gemeldet ist.
- Bedarf allein: `entnahme.bedarf_allein` % des Haushaltsbedarfs (Standard 70 %).
Danach Jahr für Jahr bis zum Endalter des Überlebenden wie im Entnahmeplan (Rendite minus Teuerung, Steuern).
Vereinfacht: keine Waisenrenten, Steuern mit dem bisherigen Tarif, Liegenschaft nicht verkauft.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

STANDARD = {"tod_alter": 80, "bedarf_allein": 70}


@dataclass
class Szenario:
    verstorben: str
    ueberlebend: str
    jahr: int
    variante: str
    name: str
    renten_vorher: float          # Renten des Haushalts im Todesjahr (vor dem Tod)
    renten_nachher: float         # Renten des Überlebenden danach
    partnerrente_pk: float
    ahv_ueberlebend: float
    vermoegen_eigen: float
    erbe: float
    reicht_bis: int | None
    vermoegen_ende: float
    bis_alter: int


@dataclass
class Ergebnis:
    szenarien: list[Szenario]
    tod_alter: int
    hinweise: list[str] = field(default_factory=list)


def konfiguration(k: dict) -> dict:
    return STANDARD | {x: v for x, v in (k.get("entnahme") or {}).items() if x in STANDARD}


def _chf(v: float) -> str:
    from tausender import TS
    return f"CHF {v:,.0f}" >> TS


def rechnen(k: dict, db, jetzt: int | None = None) -> Ergebnis | None:
    import entnahme as en
    import nachlass as nl
    import steuern as st
    import vorsorge as vs
    import kinder as ki
    jetzt = jetzt or date.today().year
    if len(k["personen"]) < 2 or not float(k["haushalt"].get("bedarf_ruhestand", 0) or 0):
        return None
    c = konfiguration(k)
    ce = en.konfiguration(k)
    kz = k["kennzahlen"]
    verheiratet = k["haushalt"].get("zivilstand", "verheiratet") == "verheiratet"
    testament = ((k.get("nachlass") or {}).get("checkliste") or {}).get("testament") or {}
    plan = en.rechnen(k, db, jetzt)
    if not plan:
        return None
    rendite = float(k["haushalt"].get("entnahme_rendite", 0) or 0)
    real = (rendite - vs.teuerung(k)) / 100
    promille = float(kz.get("vermoegen_promille", 0) or 0) / 1000
    bedarf = float(k["haushalt"]["bedarf_ruhestand"]) * float(c["bedarf_allein"]) / 100
    ahv_max = float(kz.get("ahv_max", 2520)) * (13 if kz.get("ahv_13_rente", True) else 12)
    erg = []
    import copy
    for variante in plan.varianten:
        kk = copy.deepcopy(k)
        if variante.anteil is not None:
            for p in kk["personen"]:
                p["pk"]["kapitalbezug_anteil"] = variante.anteil
        ahv = {r.name: r for r in vs.ahv(kk, jetzt)}
        for tot, lebt in ((kk["personen"][0], kk["personen"][1]), (kk["personen"][1], kk["personen"][0])):
            jahr = vs.geburtsjahr(tot) + int(c["tod_alter"])
            if jahr < max(vs.pensionsjahr(tot), vs.pensionsjahr(lebt)):
                continue                                         # Tod vor der Pensionierung: siehe Risiko
            # Vermögen beim Tod
            def stand(einheit: str) -> float:
                zs = variante.jahre.get(einheit) or []
                z = next((z for z in zs if z.jahr == jahr - 1), None) or (zs[-1] if zs and zs[-1].jahr < jahr else None)
                return float(z.vermoegen) if z else 0.0
            e_tot, e_lebt = st.einheit_von(kk, tot["name"]), st.einheit_von(kk, lebt["name"])
            if e_tot.name == e_lebt.name:
                eigen = nachlass = stand(e_tot.name) / 2
            else:
                eigen, nachlass = stand(e_lebt.name), stand(e_tot.name)
            kinder = len(ki.eigene(kk, tot["name"]))
            if verheiratet:
                erbe = nachlass * ((0.75 if testament.get(tot["name"]) else 0.5) if kinder else 1.0)
            elif testament.get(tot["name"]):
                anteil_ = nachlass * (0.5 if kinder else 1.0)
                erbe = anteil_ - nl.partner_steuer(kk, anteil_)[0]
            else:
                erbe = 0.0
            f = vs.ahv_real_faktor(kk, jahr - jetzt)
            monate = 13 if kz.get("ahv_13_rente", True) else 12
            ahv_tot = ahv[tot["name"]].rente_jahr if tot["name"] in ahv else 0.0
            if verheiratet:
                eigen_roh = ahv[lebt["name"]].rente_monat * monate if lebt["name"] in ahv else 0.0
                tot_roh = ahv[tot["name"]].rente_monat * monate if tot["name"] in ahv else 0.0
                ahv_lebt = min(max(eigen_roh * 1.2, tot_roh * 0.8), ahv_max)
            else:
                ahv_lebt = ahv[lebt["name"]].rente_jahr if lebt["name"] in ahv else 0.0
            ahv_lebt *= f
            kf = vs.kaufkraft(kk, jahr - jetzt)
            pk_lebt = vs.pk(lebt, kk).rente_jahr * kf
            anteil_pr = float(tot["pk"].get("partnerrente_anteil", 60) or 0) / 100
            darf = verheiratet or bool((tot.get("risiko") or {}).get("partner_bei_pk_gemeldet"))
            pk_partner = vs.pk(tot, kk).rente_jahr * anteil_pr * kf if darf else 0.0
            renten_vorher = (ahv_tot * f + ahv[lebt["name"]].rente_jahr * f if lebt["name"] in ahv else ahv_tot * f) \
                + (vs.pk(tot, kk).rente_jahr + vs.pk(lebt, kk).rente_jahr) * kf
            renten = ahv_lebt + pk_lebt + pk_partner
            vermoegen = eigen + erbe
            ende = vs.geburtsjahr(lebt) + int(ce["bis_alter"])
            reicht = None
            for j in range(jahr, ende + 1):
                ertrag = max(0.0, vermoegen) * rendite / 100 / 3
                steuerbar = renten + ertrag - float(ce["abzuege"])
                steuer = en._einkommenssteuer(e_lebt, steuerbar, kz) + max(0.0, vermoegen) * promille
                vermoegen = vermoegen * (1 + real) - max(0.0, bedarf + steuer - renten)
                if vermoegen < 0:
                    reicht = reicht or j
                    vermoegen = 0.0
            erg.append(Szenario(tot["name"], lebt["name"], jahr, variante.schluessel, variante.name.split(" (")[0],
                                round(renten_vorher), round(renten), round(pk_partner), round(ahv_lebt), round(eigen),
                                round(erbe), reicht, round(vermoegen), int(ce["bis_alter"])))
    reihe = [p["name"] for p in k["personen"]]
    erg.sort(key=lambda s_: reihe.index(s_.verstorben))          # stabil: Varianten-Reihenfolge bleibt
    return Ergebnis(erg, int(c["tod_alter"]), _hinweise(k, erg, verheiratet, testament))


def _hinweise(k: dict, erg: list[Szenario], verheiratet: bool, testament: dict) -> list[str]:
    h = []
    for s in erg:
        if s.reicht_bis:
            h.append(f"Tod von {s.verstorben} ({s.jahr}), «{s.name}»: Für {s.ueberlebend} reicht das Geld nur bis "
                     f"{s.reicht_bis}.")
    if not verheiratet:
        for p in k["personen"]:
            if not testament.get(p["name"]):
                h.append(f"Ohne Testament von {p['name']} erbt der Partner nichts – das Vermögen geht an Kinder bzw. "
                         "Eltern und Geschwister.")
            if not (p.get("risiko") or {}).get("partner_bei_pk_gemeldet"):
                h.append(f"PK von {p['name']}: Lebenspartnerschaft nicht als gemeldet erfasst – ohne Meldung keine "
                         "Partnerrente nach dem Tod im Ruhestand.")
        h.append("Im Konkubinat gibt es keine AHV-Witwen- bzw. Witwerrente. Wer die PK als Kapital bezieht, kann es dem "
                 "Partner vererben (Testament); eine Rente endet dagegen mit dem Tod, wenn keine Partnerrente vorgesehen ist.")
    else:
        h.append("Ehepaar: Die AHV-Rente des Überlebenden ist nicht mehr plafoniert und erhält 20 % Verwitwetenzuschlag "
                 "(höchstens die Maximalrente); die PK zahlt eine Ehegattenrente.")
    beste = {}
    for s in erg:
        alt = beste.get(s.verstorben)
        if s.reicht_bis is None and (alt is None or s.vermoegen_ende > alt.vermoegen_ende):
            beste[s.verstorben] = s
    for s in beste.values():
        h.append(f"Stirbt {s.verstorben} zuerst, bleibt {s.ueberlebend} am meisten mit «{s.name}» "
                 f"({_chf(s.vermoegen_ende)} mit {s.bis_alter}).")
    return list(dict.fromkeys(h))
