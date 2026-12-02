"""HTML-Seiten der App (serverseitig gerendert, ohne JavaScript-Framework)."""
from __future__ import annotations

from tausender import TS  # noqa: E402

from datetime import date, timedelta
import re
from html import escape

import yaml

import konfig

import diagramme as dg
import steuern as st
import vermoegen as vm
import versicherungen as vi
import berater as br
import dokumente as dk
import steuerdokumente as sd
import ampel as am
import szenarien as sz
import vorsorge as vs
import wohnen as wo

# Hauptmenü: wenige Einträge; verwandte Seiten liegen als Reiter darunter (REITER)
NAVIGATION = [
    ("Heute", [("", "Heute")]),
    ("Geld", [("budget", "Budget"), ("vermoegen", "Vermögen"), ("steuern", "Steuern")]),
    ("Zukunft", [("vorsorge", "Vorsorge"), ("finanzplan", "Finanzplan")]),
    ("Familie & Wohnen", [("wohnen", "Wohnen"), ("kinder", "Kinder"), ("versicherungen", "Versicherungen")]),
    ("Absicherung", [("nachlass", "Nachlass")]),
    ("App", [("dokumente", "Dokumente"), ("einstellungen", "Einstellungen")]),
]
# Seiten, die als Reiter einer Seite erscheinen (erster Reiter = Menüeintrag)
REITER = [
    [("", "Heute"), ("checklisten", "Checklisten"), ("bericht", "Jahresbericht"), ("berater", "Berater")],
    [("budget", "Budget"), ("liquiditaet", "Liquidität 12 Monate")],
    [("vermoegen", "Vermögen"), ("sparplan", "Sparen & Anlegen"), ("sparziele", "Sparziele")],
    [("steuern", "Planung und Dokumente"), ("steuerzahlung", "Steuern bezahlen"), ("steuererklaerung", "Steuererklärung")],
    [("vorsorge", "Vorsorge"), ("entnahme", "Entnahmeplan"), ("pflege", "Pflege im Alter")],
    [("finanzplan", "Finanzplan"), ("szenarien", "Rechner"), ("simulationen", "Simulationen"),
     ("lebensereignisse", "Lebensereignisse"), ("nebenerwerb", "Nebenerwerb"), ("auszeit", "Auszeit")],
    [("wohnen", "Wohnen"), ("solar", "Solar & vZEV"), ("fahrzeuge", "Fahrzeuge"), ("umzug", "Umzug")],
    [("nachlass", "Nachlass"), ("konkubinat", "Konkubinat"), ("generationen", "Erben & Schenken"),
     ("verfuegungen", "Verfügungen"),
     ("notfall", "Notfallordner")],
    [("einstellungen", "Einstellungen"), ("datenqualitaet", "Datenqualität"), ("annahmen", "Annahmen"),
     ("daten", "Daten & Import"), ("vorschlaege", "Vorschläge"), ("protokoll", "Protokoll"), ("aenderungen", "Änderungen")],
]
# Unternavigation innerhalb langer Seiten: Teil → Karten (Titel beginnt mit … bzw. «#id-anfang» für die id des
# umschliessenden Elements). Karten ohne Treffer gehören zum Teil der Karte davor. Im Browser ist jeweils ein Teil sichtbar; ohne JavaScript und beim Drucken alles.
UNTERTEILE: dict[str, list[tuple[str, str, list[str]]]] = {
    "": [("jetzt", "Jetzt", ["Zu tun in den nächsten", "Wo es hakt"]),
         ("bereiche", "Alle Bereiche", ["Alle Bereiche", "Anstehend"]),
         ("zahlen", "Kennzahlen & Hinweise", ["Kennzahlen", "Hinweise", "Nettovermögen", "Ruhestand"])],
    "vermoegen": [("ueberblick", "Überblick", ["Vermögen pro Person", "Verlauf", "Nach Art"]),
                  ("konten", "Konten", ["Konten"]),
                  ("erfassen", "Erfassen & Import", ["Saldo erfassen", "Bank-Import", "CSV importieren"]),
                  ("anlagen", "3a & Anlagen", ["Säule 3a", "Wertschriften", "Nachhaltigkeit", "Anlage-Check"])],
    "wohnen": [("tragbarkeit", "Tragbarkeit", ["Tragbarkeit"]),
               ("amortisation", "Amortisation", ["Amortisation"]),
               ("zinsrisiko", "Zinsrisiko", ["Zinsrisiko"]),
               ("steuern", "Steuern", ["Liegenschaft in der Steuer", "Liegenschaft: Deklaration"]),
               ("unterhalt", "Unterhalt & Wert", ["Erneuerungen", "Liegenschaft: Wert", "Bauteile"])],
    "versicherungen": [("vertraege", "Verträge", ["Verträge", "Kündigungstermine", "Prämien nach Sparte"]),
                       ("krankenkasse", "Krankenkasse", ["Krankenkasse", "Alle Kassen"]),
                       ("deckung", "Deckung & Risiko", ["Deckungscheck", "Risiko"]),
                       ("import", "Hochladen & Import", ["Verträge hochladen", "Liste importieren"])],
    "kinder": [("ueberblick", "Überblick", ["Lebenslauf", "Hinweise"]),
               ("sparen", "Sparen", ["Sparen für"]),
               ("zulagen", "Zulagen & Steuern", ["Zulagen"]),
               ("erfassen", "Erfassen", ["Kinder erfassen", "Vergleichswerte"])],
    "szenarien": [("pk", "PK-Einkauf", ["PK-Einkauf"]),
                  ("teilzeit", "Teilzeit", ["Teilzeit"]),
                  ("fruehpension", "Frühpension", ["Frühpensionierung"]),
                  ("hypothek", "Hypothek", ["Hypothekar"]),
                  ("heirat", "Heirat", ["Verheiratet oder"])],
    "konkubinat": [("check", "Check", ["Tod", "Urteilsunfähigkeit", "Trennung", "Kinder", "Steuern und AHV"]),
                   ("checkliste", "Abhaken", ["Checkliste"])],
    "einstellungen": [("haushalt", "Haushalt", ["Zu prüfen", "Haushalt"]),
                      ("person", "", ["#b-person"]),        # je Person ein Teil (Titel = Name)
                      ("steuern", "Steuern", ["Steuern"]),
                      ("wohnen", "Wohnen", ["Wohnen"]),
                      ("weitere", "KI & Erinnerungen", ["KI", "Erinnerungen"])],
    "notfall": [("todesfall", "Im Todesfall", ["Personen", "Erste Schritte", "Wen melden"]),
                ("vermoegen", "Vermögen & Verträge", ["Konten", "Vorsorge", "Versicherungen", "Liegenschaft", "Testament"]),
                ("kontakte", "Kontakte & Ablage", ["Wichtige Kontakte", "Wo liegt was", "Weitere Hinweise"])],
    "entnahme": [("varianten", "Rente oder Kapital", ["Rente oder Kapital", "Bezugsplan", "Jahr für Jahr"]),
                 ("tod", "Tod eines Partners", ["Tod eines Partners"]),
                 ("crash", "Börsencrash", ["Börsencrash"])],
    "steuerzahlung": [("offen", "Offen & Konto", ["Offene Steuern", "Steuerkonto"]),
                      ("erfassen", "Erfassen & Bezug", ["Position erfassen", "Einstellungen zum Bezug", "So funktioniert"])],
    "vorschlaege": [("vorschlaege", "Vorschläge", ["Woher", "Vorschläge aus", "Weitergeben", "Eigene Idee"]),
                    ("ux", "UX & Leistung", ["UX", "Usability", "Leistung"])],
}


def teilleiste(pfad: str) -> str:
    teile = UNTERTEILE.get(pfad)
    if not teile:
        return ""
    import json as _json
    links = "".join(f'<a href="#t-{s_}" data-teil="{s_}">{escape(t)}</a>' for s_, t, _ in teile)
    daten = escape(_json.dumps([[s_, t, p] for s_, t, p in teile], ensure_ascii=False))
    return (f'<nav class="teilleiste" id="teilleiste" aria-label="Teile der Seite" data-teile="{daten}" hidden>'
            f'{links}</nav>')


TEIL_JS = r"""(function(){var l=document.getElementById('teilleiste');if(!l)return;
var cfg=JSON.parse(l.getAttribute('data-teile')),m=document.querySelector('main');
var karten=[].slice.call(m.querySelectorAll('.karte')).filter(function(e){return !e.parentElement.closest('.karte')});
function passt(k,t,p){if(p.charAt(0)!=='#')return t.indexOf(p)===0;var e=k.parentElement;
 return !!(e&&e.id&&e.id.indexOf(p.slice(1))===0)}
var cur=cfg[0][0],belegt={},n=0;
karten.forEach(function(k){var h=k.querySelector('h2'),t=h?h.textContent.trim():'',best='',bl=0,bc=null;
 cfg.forEach(function(c){c[2].forEach(function(p){if(passt(k,t,p)&&p.length>bl){best=c[0];bl=p.length;bc=c}})});
 if(bc&&!bc[1]){best=bc[0]+'-'+(n++);var a=document.createElement('a');a.href='#t-'+best;a.setAttribute('data-teil',best);
  a.textContent=t;var vor=l.querySelector('a[data-teil="'+bc[0]+'"]');l.insertBefore(a,vor)}
 if(best)cur=best;k.setAttribute('data-teil',cur);if(!k.closest('.nur-druck'))belegt[cur]=1});
// Blöcke zwischen den Karten (z. B. Kennzahlen über einer Karte) gehören zur nächsten Karte
var kinder=[].slice.call(m.children),erste=-1;
kinder.forEach(function(e,i){if(erste<0&&(e.matches('.karte')||e.querySelector('.karte')))erste=i});
kinder.forEach(function(e,i){if(i<=erste||e.matches('.karte,script,style')||e.querySelector('.karte'))return;
 for(var j=i+1;j<kinder.length;j++){var z=kinder[j].matches('[data-teil]')?kinder[j]:kinder[j].querySelector('[data-teil]');
  if(z){e.setAttribute('data-teil',z.getAttribute('data-teil'));karten.push(e);break}}});
var links=[].slice.call(l.querySelectorAll('a'));
links.forEach(function(a){if(!belegt[a.getAttribute('data-teil')])a.remove()});
links=[].slice.call(l.querySelectorAll('a'));if(links.length<2)return;
var schl='teil:'+location.pathname;
function zeige(t){if(!belegt[t])t=links[0].getAttribute('data-teil');
 karten.forEach(function(k){k.classList.toggle('teil-aus',k.getAttribute('data-teil')!==t)});
 links.forEach(function(a){var an=a.getAttribute('data-teil')===t;a.classList.toggle('aktiv',an);
  if(an){a.setAttribute('aria-current','true');l.scrollLeft=Math.max(0,a.offsetLeft-l.offsetLeft-16)}
  else a.removeAttribute('aria-current')});
 try{sessionStorage.setItem(schl,t)}catch(e){}}
function oeffne(z){for(var d=z&&z.closest('details');d;d=d.parentElement&&d.parentElement.closest('details'))d.open=true}
function ausHash(){var h=decodeURIComponent(location.hash.slice(1));if(!h)return '';oeffne(document.getElementById(h));
 if(h.indexOf('t-')===0&&belegt[h.slice(2)])return h.slice(2);
 var z=document.getElementById(h);var k=z&&(z.closest('[data-teil]')||z.querySelector('[data-teil]'));
 return k?k.getAttribute('data-teil'):''}
links.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var t=a.getAttribute('data-teil');
 zeige(t);history.replaceState(null,'','#t-'+t);l.scrollIntoView({block:'nearest'})})});
addEventListener('hashchange',function(){var t=ausHash();if(t){zeige(t);var z=document.getElementById(location.hash.slice(1));
 if(z)z.scrollIntoView()}});
document.addEventListener('invalid',function(e){oeffne(e.target);var k=e.target.closest&&e.target.closest('[data-teil]');
 if(k&&k.classList.contains('teil-aus'))zeige(k.getAttribute('data-teil'))},true);
var start=ausHash();if(!start){try{start=sessionStorage.getItem(schl)||''}catch(e){}}
l.hidden=false;zeige(start||links[0].getAttribute('data-teil'));
if(location.hash&&location.hash.indexOf('#t-')!==0){var z=document.getElementById(location.hash.slice(1));if(z)z.scrollIntoView()}
})();"""


# Seiten ohne eigenen Menüeintrag → Eintrag, der dafür hervorgehoben wird (Reiter bzw. Unterseite)
MENU_ALIAS = {p: gruppe[0][0] for gruppe in REITER for p, _ in gruppe[1:]} | {"uebersicht": ""}
OFFEN_IMMER = {g for g, _ in NAVIGATION}          # wenige Einträge: alle Gruppen offen


def reiter(pfad: str, warnungen: int = 0) -> str:
    for gruppe in REITER:
        if any(pfad == p for p, _ in gruppe):
            return '<div class="reiterleiste" role="navigation" aria-label="Reiter">' + "".join(
                f'<a href="{p or "./"}" class="{"aktiv" if p == pfad else ""}"{" aria-current=\"page\"" if p == pfad else ""}>'
                f'{escape(t)}' + (f'<span class="zahl" title="Warnungen heute">{warnungen}</span>'
                                  if p == "protokoll" and warnungen else "") + "</a>" for p, t in gruppe) + "</div>"
    return ""
NAV = [e for _, gruppe in NAVIGATION for e in gruppe]

CSS = """
:root{--bg:#f6f7f9;--karte:#fff;--text:#1c2430;--leise:#5d6b7a;--linie:#e3e7ec;--akzent:#0a708f;
--gut:#2e7d4f;--warn:#b26a00;--schlecht:#b3261e;--c1:#0a708f;--c2:#e08a2e;--c3:#6b8f3a;--c4:#8a5bb5;--c5:#c2457a}
:root{color-scheme:light}
html[data-theme=dark]{--bg:#111418;--karte:#1b2027;--text:#e7ebef;--leise:#9aa7b4;
--linie:#2b323b;--akzent:#4fb3d4;--gut:#6cc58f;--warn:#e7a948;--schlecht:#f08a82;--c1:#4fb3d4;--c2:#f0a75a;
--c3:#9cc46a;--c4:#b48be0;--c5:#e57aa8;color-scheme:dark}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}a{color:var(--akzent)}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);
font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.side{background:var(--karte)}
.top{display:flex;align-items:center;gap:8px}
.marke{font-weight:700;font-size:17px;color:var(--text);text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.version{font-size:12px;color:var(--leise);background:var(--bg);border:1px solid var(--linie);border-radius:999px;
padding:1px 8px;text-decoration:none;flex-shrink:0}.version:hover{color:var(--text)}
#thema{min-height:30px;padding:0 10px;font-size:12px;font-weight:600;border-radius:999px;background:var(--bg);
color:var(--text);border:1px solid var(--linie);flex-shrink:0}
#menu{display:none;min-height:40px;margin-left:auto;flex-shrink:0;background:var(--bg);color:var(--text);border:1px solid var(--linie)}
nav a{display:inline-flex;align-items:center;padding:8px 10px;border-radius:8px;color:var(--leise);text-decoration:none;
white-space:nowrap;font-weight:500}
nav a:hover{background:var(--bg);color:var(--text)}
nav a.aktiv{background:color-mix(in srgb,var(--akzent) 16%,transparent);color:var(--text)}
nav .gl{display:none;font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--leise);font-weight:600;
font-family:inherit;background:none;border:0;text-align:left;min-height:0;padding:0}
nav button.gl{cursor:pointer;align-items:center;gap:6px;width:calc(100% - 20px)}
nav button.gl::after{content:"▾";margin-left:auto;font-size:12px;transition:transform .15s}
nav .grp.zu button.gl::after{transform:rotate(-90deg)}
nav .grp:not(.zu) button.gl .ampel{display:none}
nav button.gl .ampel{width:8px;height:8px;box-shadow:none}
.reiterleiste{display:flex;gap:4px;border-bottom:1px solid var(--linie);margin:-4px 0 16px;overflow-x:auto}
.reiterleiste a{padding:8px 14px;color:var(--leise);text-decoration:none;font-weight:600;border-bottom:2px solid transparent;
white-space:nowrap;margin-bottom:-1px}
.reiterleiste a.aktiv{color:var(--text);border-bottom-color:var(--akzent)}
.teilleiste{display:flex;gap:6px;margin:-6px 0 14px;overflow-x:auto;padding:2px 0;scrollbar-width:none}
.teilleiste[hidden]{display:none}
.teilleiste a{padding:5px 12px;border:1px solid var(--linie);border-radius:999px;color:var(--leise);text-decoration:none;
font-size:14px;font-weight:600;white-space:nowrap;background:var(--karte)}
.teilleiste a.aktiv{color:var(--karte);background:var(--akzent);border-color:var(--akzent)}
.teil-aus{display:none!important}
details.mehr{display:inline}details.mehr>summary{display:inline;cursor:pointer;color:var(--akzent);font-size:14px;list-style:none}
details.mehr>summary::-webkit-details-marker{display:none}details.mehr[open]>summary{display:none}
a.chip{text-decoration:none}
details.abschnitt{border-top:1px solid var(--linie);padding:8px 0}details.abschnitt>summary{cursor:pointer;font-weight:600;padding:4px 0}
details.abschnitt>.felder{margin-top:8px}
.speicherleiste{position:sticky;bottom:0;z-index:4;display:flex;align-items:center;justify-content:space-between;gap:12px;
margin:12px 0;padding:10px 16px;padding-bottom:calc(10px + env(safe-area-inset-bottom));background:var(--karte);
border:1px solid var(--akzent);border-radius:12px;box-shadow:0 -4px 16px rgba(0,0,0,.15);font-weight:600}
.speicherleiste[hidden]{display:none}
.filterleiste{margin:0 0 10px;border:1px solid var(--linie);border-radius:10px;padding:6px 12px;background:var(--bg)}
.filterleiste.an{border-color:var(--akzent)}.filterleiste>summary{cursor:pointer;font-weight:600;color:var(--text);padding:4px 0}
.filterleiste .felder{margin-top:8px}.filterleiste .zeile{margin-top:6px}
.filterleiste details.mehrfach{border:1px solid var(--linie);border-radius:8px;background:var(--karte);padding:6px 10px;margin-top:4px}
.filterleiste details.mehrfach summary{cursor:pointer;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.filterleiste .wahlfeld{display:flex;flex-direction:column;gap:4px;font-size:14px;color:var(--leise)}
.filterleiste details.mehrfach label{display:flex!important;flex-direction:row!important;align-items:center;justify-content:flex-start;
gap:8px;font-weight:400;padding:4px 0;color:var(--text);text-align:left}
.filterleiste details.mehrfach input{width:auto!important;min-height:0;margin:0;flex:0 0 auto}
[id^="b-"]{scroll-margin-top:80px}
.meldung.schwebend{position:fixed;top:calc(12px + env(safe-area-inset-top));left:50%;transform:translateX(-50%);z-index:20;
max-width:min(560px,calc(100vw - 32px));box-shadow:0 6px 20px rgba(0,0,0,.25);transition:opacity .4s}
.meldung.weg{opacity:0;pointer-events:none}
.reiterleiste .zahl{margin-left:6px;font-size:11px;font-weight:700;border-radius:999px;padding:0 7px;background:color-mix(in srgb,var(--warn) 20%,transparent);color:var(--warn)}
nav .zahl{margin-left:6px;font-size:11px;font-weight:700;border-radius:999px;padding:0 7px;background:color-mix(in srgb,var(--warn) 20%,transparent);color:var(--warn)}
@media (min-width:1200px){
 .app{display:grid;grid-template-columns:232px minmax(0,1fr);min-height:100vh}
 .side{position:sticky;top:0;height:100vh;overflow-y:auto;border-right:1px solid var(--linie);padding:20px 12px}
 .top{padding:0 10px;flex-wrap:wrap;gap:6px 8px}.marke{white-space:normal;flex-basis:100%}
 nav a{display:flex}nav .grp.zu a{display:none}
 nav .grp{display:block;border:0;border-top:1px solid var(--linie);margin:0;padding:4px 0 6px}nav .grp:first-child{border-top:0}
 nav .gl{display:flex;margin:0;padding:10px 10px 6px;width:100%;color:var(--text);font-size:12px;letter-spacing:.07em}
 nav .grp:not(.einzeln) a{margin-left:12px;padding-left:12px;border-left:2px solid var(--linie);border-radius:0 8px 8px 0}
 nav .grp:not(.einzeln) a.aktiv{border-left-color:var(--akzent)}
 nav .grp.einzeln{padding:6px 0}nav .grp.einzeln a{font-weight:600;color:var(--text)}
 nav .grp.zu{padding-bottom:0}nav .grp.zu .gl{padding-bottom:10px}
 nav{margin-top:12px}
 main{padding:24px 32px}}
@media (max-width:1199px){
 .side{position:sticky;top:0;z-index:5;border-bottom:1px solid var(--linie);padding:10px 16px 0;padding-top:calc(10px + env(safe-area-inset-top))}
 nav{display:flex;overflow-x:auto;scrollbar-width:none;padding:6px 0 8px;-webkit-overflow-scrolling:touch}nav::-webkit-scrollbar{display:none}
 nav .grp{display:flex;flex-shrink:0}nav .grp+.grp{border-left:1px solid var(--linie);margin-left:6px;padding-left:6px}}
@media (max-width:759px){
 #menu{display:inline-flex}.marke{flex:1 1 0}nav{display:none}
 .side{padding:10px 16px;padding-top:calc(10px + env(safe-area-inset-top))}
 .side.offen nav{display:grid;grid-template-columns:1fr;align-items:start;gap:0;padding:8px 0 12px;max-height:calc(100vh - 70px);overflow-y:auto}
 .side.offen nav a{display:flex}.side.offen nav .grp.zu a{display:none}
 .side.offen nav .grp{display:block;border:0;border-top:1px solid var(--linie);margin:0;padding:4px 0 6px}.side.offen nav .grp:first-child{border-top:0}
 .side.offen nav .gl{display:flex;margin:0;padding:10px 10px 6px;width:100%;color:var(--text);font-size:12px;letter-spacing:.07em}
 .side.offen nav .grp:not(.einzeln) a{margin-left:12px;padding-left:12px;border-left:2px solid var(--linie);border-radius:0 8px 8px 0}
 .side.offen nav .grp:not(.einzeln) a.aktiv{border-left-color:var(--akzent)}
 .side.offen nav .grp.einzeln{padding:6px 0}.side.offen nav .grp.einzeln a{font-weight:600;color:var(--text)}
 .side.offen nav .grp.zu{padding-bottom:0}.side.offen nav .grp.zu .gl{padding-bottom:10px}}
footer{max-width:1100px;margin:8px auto 0;padding:16px 16px calc(24px + env(safe-area-inset-bottom));
color:var(--leise);font-size:12px;text-align:center}footer a{color:var(--leise)}
#lade{position:fixed;top:0;left:0;height:3px;width:0;background:var(--akzent);z-index:20;opacity:0}
#lade.an{opacity:1;animation:lade 8s cubic-bezier(.1,.7,.2,1) forwards}
@keyframes lade{from{width:0}to{width:92%}}
#status{position:fixed;inset:0;z-index:30;display:none;align-items:center;justify-content:center;
background:color-mix(in srgb,var(--bg) 70%,transparent);backdrop-filter:blur(2px)}
#status.an{display:flex}
.status-box{background:var(--karte);border:1px solid var(--linie);border-radius:14px;padding:20px 24px;max-width:320px;
margin:16px;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.15)}.status-box p{margin:12px 0 0}
.spinner{width:34px;height:34px;margin:0 auto;border:3px solid var(--linie);border-top-color:var(--akzent);
border-radius:50%;animation:dreh .8s linear infinite}@keyframes dreh{to{transform:rotate(360deg)}}
button:disabled{opacity:.6;cursor:progress}
.meldung{transition:opacity .6s,max-height .6s;max-height:200px;overflow:hidden}.meldung.weg{opacity:0;max-height:0;padding:0;margin:0}
.status-zeile{display:flex;flex-wrap:wrap;gap:6px;margin:-6px 0 14px}
.chip{font-size:12px;border:1px solid var(--linie);background:var(--karte);border-radius:999px;padding:3px 10px;color:var(--leise)}
.chip.gut{color:var(--gut);border-color:color-mix(in srgb,var(--gut) 40%,var(--linie))}
.chip.warn{color:var(--warn);border-color:color-mix(in srgb,var(--warn) 40%,var(--linie))}
.log{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px}.log td{vertical-align:top;white-space:pre-wrap;word-break:break-word}
.log .ERROR,.log .CRITICAL{color:var(--schlecht)}.log .WARNING{color:var(--warn)}.log .DEBUG{color:var(--leise)}
.tab{position:relative}
.ampel{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px;vertical-align:baseline;flex:none;
background:var(--leise);opacity:.45}
.ampel.gruen{background:#2fa35b;opacity:1;box-shadow:0 0 0 3px color-mix(in srgb,#2fa35b 20%,transparent)}
.ampel.gelb{background:#e6a817;opacity:1;box-shadow:0 0 0 3px color-mix(in srgb,#e6a817 22%,transparent)}
.ampel.rot{background:#d93b30;opacity:1;box-shadow:0 0 0 3px color-mix(in srgb,#d93b30 20%,transparent)}
nav a .ampel{width:8px;height:8px;margin-right:6px;box-shadow:none}
.kpi{position:relative}.kpi>.ampel{position:absolute;top:12px;right:10px;margin:0}
details.woher{margin-top:4px}details.woher>summary{list-style:none;display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;border:1px solid var(--linie);font-size:12px;font-weight:700;color:var(--leise);cursor:pointer}
details.woher>summary::-webkit-details-marker{display:none}details.woher[open]>summary{background:var(--akzent);color:var(--karte);border-color:var(--akzent)}
details.woher>div{font-size:13px;line-height:1.45;margin-top:6px;padding:8px 10px;border-left:3px solid var(--akzent);background:var(--bg)}
details.woher>div p{margin:0 0 6px}details.woher ul.hinweise{margin:0 0 6px;padding-left:0;list-style:none}details.woher li{margin:2px 0}
.kpi details.woher b,.kpi details.woher strong{display:inline;font-size:inherit;font-weight:600;margin:0}
.kpi details.woher span,.kpi details.woher small{display:inline;font-size:12px;margin:0}
.kpis .kpi:has(details.woher[open]){grid-column:1/-1}
p.kurz{font-size:17px;font-weight:600;margin:4px 0 14px;padding:10px 14px;border-left:4px solid var(--akzent);background:var(--karte);border-radius:6px}
.vergleich-form{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:end}.vergleich-form .felder{display:flex;flex-wrap:wrap;gap:12px;margin:0}
.vergleich-form .felder label{width:150px;max-width:calc(50% - 6px)}.vergleich-form .zeile{margin:0}
.erklaer-zeile{margin:10px 0 4px;display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.erklaer-zeile>details.woher{margin:0}.erklaer-zeile>details.woher[open]{flex-basis:100%}td details.woher{margin-top:4px}
.ampeln{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));margin-bottom:16px}
.ampel-kachel{display:flex;gap:10px;align-items:flex-start;background:var(--karte);border:1px solid var(--linie);
border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--text)}
.ampel-kachel .ampel{margin-top:5px}.ampel-kachel b{display:block;font-size:14px}.ampel-kachel span{color:var(--leise);font-size:12px}
.ampel-kachel.rot{border-color:color-mix(in srgb,#d93b30 45%,var(--linie))}
.ampel-kachel.gelb{border-color:color-mix(in srgb,#e6a817 45%,var(--linie))}
.ampel-legende{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--leise);margin:-8px 0 14px}
.inhalt{min-width:0}main{max-width:1100px;margin:0 auto;padding:16px;overflow-wrap:break-word}
h1{font-size:22px;margin:4px 0 16px}h2{font-size:17px;margin:0 0 12px}
.raster{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}
.karte{background:var(--karte);border:1px solid var(--linie);border-radius:12px;padding:16px;margin-bottom:16px}
details.klapp>summary{cursor:pointer;list-style:none;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
details.klapp>summary::-webkit-details-marker{display:none}
details.klapp>summary h2{margin:0;display:inline}details.klapp>summary h2::before{content:"▸ ";color:var(--leise)}
details.klapp[open]>summary{margin-bottom:12px}details.klapp[open]>summary h2::before{content:"▾ "}
details.klapp>summary span{font-size:13px}.raster>details.klapp:not([open]){align-self:start}
.kpis{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-bottom:16px}
.kpi{background:var(--karte);border:1px solid var(--linie);border-radius:12px;padding:12px 14px}
.kpi b{display:block;font-size:22px;font-variant-numeric:tabular-nums}.kpi span{color:var(--leise);font-size:13px}
.gut{color:var(--gut)}.warn{color:var(--warn)}.schlecht{color:var(--schlecht)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:6px 8px;border-bottom:1px solid var(--linie);text-align:left}
td.z,th.z{text-align:right}th{color:var(--leise);font-weight:600;font-size:13px}
.tab{overflow-x:auto}
.diagramm{margin:0}.diagramm svg{width:100%;height:auto;display:block}
.gitter{stroke:var(--linie)}.achse{fill:var(--leise);font-size:11px}
.ziel{stroke:var(--schlecht);stroke-dasharray:5 4;stroke-width:1.5}.ziel-text{fill:var(--schlecht);paint-order:stroke;stroke:var(--karte);stroke-width:4px;stroke-linejoin:round;font-weight:600}
fieldset.kind{border:1px solid var(--linie);border-radius:10px;padding:10px 14px 12px;margin:0 0 14px}
fieldset.kind legend{font-weight:600;padding:0 6px}
.ueq{border-bottom:1px solid var(--linie);padding:8px 0;display:grid;grid-template-columns:1fr repeat(7,auto) 1fr;align-items:center;gap:4px}
.ueq.ueq5{grid-template-columns:1fr repeat(5,auto) 1fr}.ueq-frage{margin:12px 0 0;font-weight:600}
.ueq>span{font-size:14px}.ueq>span:first-child{text-align:right}
.ueq label{display:flex;flex-direction:column;align-items:center;margin:0;min-width:32px;cursor:pointer}.ueq label i{font-style:normal;font-size:11px;color:var(--leise)}
.ueq input{width:20px;height:20px;margin:0}
@media(max-width:600px){.ueq{grid-template-columns:repeat(7,1fr)}.ueq.ueq5{grid-template-columns:repeat(5,1fr)}.ueq>span{grid-column:1/-1;text-align:left!important}.ueq>span:last-child{text-align:right!important}}
label.entfernen{display:inline-flex;flex-direction:row;align-items:center;gap:8px;margin-top:8px;font-size:14px;color:var(--leise)}
label.entfernen input{width:auto;margin:0}
.legende{display:flex;flex-wrap:wrap;gap:12px;font-size:13px;color:var(--leise);margin-top:6px}
.leg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
.hinweise{margin:0;padding-left:18px}.hinweise li{margin:4px 0}
.leise{color:var(--leise);font-size:13px}.leer{color:var(--leise)}
form .felder{display:grid;gap:10px 16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))}
label{display:flex;flex-direction:column;font-size:13px;color:var(--leise);gap:4px}
input,select,textarea{font:inherit;color:var(--text);background:var(--bg);border:1px solid var(--linie);
border-radius:8px;padding:8px 10px;width:100%}
textarea{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px;min-height:420px}
textarea.kurz{min-height:0;font-family:inherit}textarea.mittel{min-height:240px}
.felder label.breit,.felder fieldset.breit{grid-column:1/-1}
.wahl-gruppe{border:1px solid var(--linie);border-radius:10px;padding:8px 12px}.wahl-gruppe legend{padding:0 6px}
label.wahl{display:flex;flex-direction:row;align-items:flex-start;gap:8px;padding:5px 0;color:var(--text)}
label.wahl input{width:auto;margin-top:3px;flex:none}
.entwurf-druck{white-space:pre-wrap;font-family:Georgia,serif;font-size:13pt;line-height:1.6}
.hbalken{display:grid;grid-template-columns:1fr auto;gap:4px 12px;align-items:baseline;padding:6px 0}
.hb-spur{grid-column:1/-1;background:var(--linie);border-radius:4px;height:10px;overflow:hidden}
.hb-wert{display:block;height:100%;background:var(--akzent);border-radius:4px}
.zeilen-posten{display:block}.hb-zahl{font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}.hb-zahl small{color:var(--leise)}
.st-spur{display:flex;height:16px;gap:1px;background:transparent}.st-teil{display:block;height:100%}
.st-teil:first-child{border-radius:4px 0 0 4px}.st-teil:last-child{border-radius:0 4px 4px 0}
table.matrix td,table.matrix th{white-space:nowrap}
table.matrix td:first-child,table.matrix th:first-child{position:sticky;left:0;z-index:1;background:var(--karte);
box-shadow:1px 0 0 var(--linie)}
@media (max-width:640px){table.matrix{font-size:12px}table.matrix td,table.matrix th{padding:6px 5px}}
.vorschlag{display:flex;flex-direction:row;gap:10px;align-items:flex-start;font-size:inherit;color:inherit;padding:8px 0;border-bottom:1px solid var(--linie)}
.vorschlag input{margin-top:3px;flex:none;width:auto!important}.vorschlag>span{flex:1;min-width:0}.vorschlag span.leise{display:block;font-size:.9em}
button,.knopf{font:inherit;background:var(--akzent);color:#fff;border:0;border-radius:8px;padding:8px 16px;
cursor:pointer;text-decoration:none;display:inline-block}
.knopf.zweit,button.zweit{background:transparent;color:var(--akzent);border:1px solid var(--akzent)}
html[data-theme=dark] button:not(.zweit):not(.gl),html[data-theme=dark] .knopf:not(.zweit){color:#0d1b22}
button.klein,.knopf.klein{padding:2px 10px;font-size:13px}
.aktionen{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}.aktionen button,.aktionen .knopf{white-space:nowrap}
.zeile{display:flex;gap:8px;flex-wrap:wrap;align-items:end;margin-top:12px}
.meldung{padding:10px 14px;border-radius:8px;margin-bottom:16px;background:var(--karte);border-left:4px solid var(--akzent)}
.meldung.fehler{border-color:var(--schlecht)}
details summary{cursor:pointer;color:var(--akzent);padding:4px 0}
@media (max-width:600px){
main{padding:12px}h1{font-size:20px;margin:2px 0 12px}h2{font-size:16px}
.karte{padding:12px;border-radius:10px;margin-bottom:12px}.raster{gap:0}
.kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:12px}
.kpi{padding:10px 12px}.kpi b{font-size:18px}.kpi span{font-size:12px}
table{font-size:13px}th,td{padding:6px 4px}th{font-size:12px}
input,select,textarea{font-size:16px!important}button,.knopf{min-height:44px}button.klein,.knopf.klein{min-height:32px}
input[type=checkbox]{width:22px!important;height:22px;flex:0 0 auto}
.diagramm .achse{font-size:19px}.diagramm .x2{display:none}.diagramm .ziel-text{font-size:19px}.diagramm path{stroke-width:3.5}
.zeile>*{flex:1 1 auto}
table.responsiv thead{display:none}table.responsiv tr{display:block;border-bottom:1px solid var(--linie);padding:6px 0}
table.responsiv td{display:flex;justify-content:space-between;gap:12px;border:0;padding:2px 2px;text-align:right}
table.responsiv td::before{content:attr(data-label);color:var(--leise);font-size:12px;text-align:left;flex:0 0 auto;max-width:40%}
table.responsiv td{overflow-wrap:anywhere}table.responsiv td>*{min-width:0}
table.responsiv td:first-child{font-weight:600;text-align:left}table.responsiv td:first-child::before{content:none}
table.responsiv td:empty{display:none}
table.log thead{display:none}table.log tr{display:block;padding:6px 0;border-bottom:1px solid var(--linie)}
table.log td{display:inline;border:0;padding:0 8px 0 0}table.log td:last-child{display:block;padding-top:2px}.zeile input[type=file]{max-width:none!important}
}
.hinweise.ohne{list-style:none;padding:0}.deckung{margin:8px 0}.deckung .ampel{margin-right:8px}
code.entitaet{font-size:12px;word-break:break-all;white-space:normal}
.status-stb{font-size:12px;padding:1px 7px;border-radius:9px;white-space:nowrap}
.status-stb.daten{background:color-mix(in srgb,var(--gut) 15%,transparent);color:var(--gut)}
.status-stb.fehlt{background:color-mix(in srgb,var(--schlecht) 15%,transparent);color:var(--schlecht)}
.status-stb.beleg{background:color-mix(in srgb,var(--leise) 15%,transparent);color:var(--leise)}
.stb-punkt{display:flex;gap:10px;align-items:flex-start;padding:9px 0;border-bottom:1px solid var(--linie)}
.stb-punkt:last-child{border-bottom:0}.stb-punkt input{width:22px;height:22px;margin:1px 0 0;flex:0 0 auto}
.stb-punkt .text{flex:1;min-width:0}.stb-punkt .text b{font-weight:600}.stb-punkt .text small{display:block;color:var(--leise)}
.stb-punkt.erledigt .text{opacity:.55}.stb-punkt.info{padding-left:32px}
.fortschritt{height:8px;border-radius:4px;background:var(--linie);overflow:hidden;margin:4px 0 12px}
.fortschritt i{display:block;height:100%;background:var(--gut)}
.druck-kopf,.nur-druck{display:none}
.hinweis-text{margin:0 0 10px}.reiter{flex-wrap:wrap;gap:6px;margin-bottom:12px}
button.loeschen{color:var(--schlecht)}form.loesch-form td:first-child{width:28px}
label[id^="f-"]{scroll-margin-top:110px}.feld-titel{display:flex;align-items:baseline;gap:6px}.feld-titel .ampel{flex:0 0 auto;transform:translateY(1px)}
label small.feld-gelb,label small.feld-rot{display:block;font-size:12px;margin-top:3px;line-height:1.3}
label small.feld-gelb{color:var(--warn,#b7791f)}label small.feld-rot{color:var(--schlecht)}.text-original{white-space:nowrap}form.inline{display:inline;margin:0}form.inline select{width:auto;min-width:72px;padding:4px 6px;font-size:13px}
@media print{
.side,#nav,footer,#status,#lade,.nicht-drucken,form .zeile,button{display:none!important}
body,.inhalt,main{background:#fff!important;color:#000!important}main{max-width:none;padding:0}
.karte{break-inside:avoid;box-shadow:none;border:1px solid #bbb}.druck-kopf,.nur-druck{display:block}
.kpis.nicht-drucken,form.nicht-drucken{display:none!important}
table.responsiv thead{display:table-header-group!important}table.responsiv tr{display:table-row!important}
table.responsiv td{display:table-cell!important;text-align:left!important}table.responsiv td::before{content:none!important}
a{color:#000;text-decoration:none}input,textarea{border:0!important;background:none!important;padding:0!important;color:#000}
.teil-aus{display:block!important}.teilleiste{display:none!important}
}
.erinnerung{display:flex;gap:6px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--linie)}
.erinnerung>div{flex:1}.erinnerung .ampel{margin-top:6px}.erinnerung form{margin-left:8px}
.antwort h3{font-size:15px;margin:14px 0 6px}.antwort p{margin:6px 0}.antwort ul{margin:6px 0;padding-left:20px}
pre.text{white-space:pre-wrap;font-size:12px;max-height:480px;overflow:auto}
"""


def chf(v: float, vorzeichen: bool = False) -> str:
    s = f"{abs(v):,.0f}" >> TS
    if v < 0:
        return "−" + s
    return ("+" if vorzeichen and v > 0 else "") + s


STATUS_TEXTE = [
    ("berater/fragen", "Berater arbeitet … das kann bis zu zwei Minuten dauern."),
    ("/ki", "KI liest das Dokument … das kann eine Minute dauern."),
    ("versicherungen/hochladen", "Verträge werden hochgeladen und analysiert …"),
    ("vorsorge/hochladen", "Vorsorgedokumente werden hochgeladen und analysiert …"),
    ("steuern/hochladen", "Steuerdokumente werden hochgeladen und analysiert …"),
    ("steuern/steuerauszug", "Steuerauszug wird gelesen …"),
    ("versicherungen/praemien_laden", "Prämien werden geladen (rund 25 MB) …"),
    ("importordner", "Import-Ordner wird eingelesen …"),
    ("import", "Daten werden importiert …"),
    ("liste", "Liste wird importiert …"),
    ("vermoegen/bank", "Kontoauszüge werden gelesen …"),
    ("uebernehmen", "Werte werden übernommen …"),
    ("loeschen", "Wird gelöscht …"),
]

JS = """
(function(){
  var texte = %s;
  var ov = document.getElementById('status'), txt = document.getElementById('status-text'), bar = document.getElementById('lade');
  function zeige(t){ txt.textContent = t; ov.classList.add('an'); }
  // Kopieren: im iframe von Home Assistant ist die Zwischenablage-API oft gesperrt – zuerst execCommand (geht im
  // iframe bei einem Klick), dann die API, sonst den Text markieren, damit man selbst kopieren kann
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('[data-kopieren]');
    if (!b) return;
    var el = document.getElementById(b.getAttribute('data-kopieren'));
    if (!el) return;
    var t = el.value, alt = b.textContent;
    function zeigen(s){ b.textContent = s; setTimeout(function(){ b.textContent = alt; }, 4000); }
    function markieren(){ el.focus(); el.select(); zeigen('Markiert – jetzt kopieren (Strg+C)'); }
    var ok = false;
    try { el.focus(); el.select(); el.setSelectionRange(0, t.length); ok = document.execCommand('copy'); } catch (x) { ok = false; }
    if (ok) { zeigen('Kopiert ✓'); return; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(t).then(function(){ zeigen('Kopiert ✓'); }, markieren);
    } else { markieren(); }
  });
  document.addEventListener('change', function(e){
    if (e.target.matches && e.target.matches('[data-alle]')) {
      var f = e.target.closest('form');
      if (f) f.querySelectorAll('input[name^="sel_"]').forEach(function(c){ c.checked = e.target.checked; });
    }
  });
  document.addEventListener('submit', function(e){
    if (e.defaultPrevented) return;
    var f = e.target, ziel = (e.submitter && e.submitter.getAttribute('formaction')) || f.getAttribute('action') || '';
    var t = f.dataset.status || 'Wird gespeichert …';
    for (var i = 0; i < texte.length; i++) { if (ziel.indexOf(texte[i][0]) >= 0) { t = texte[i][1]; break; } }
    var dateien = f.querySelectorAll('input[type=file]'), n = 0, groesse = 0;
    dateien.forEach(function(d){ for (var j = 0; j < d.files.length; j++) { n++; groesse += d.files[j].size; } });
    if (n) t += ' (' + n + ' Datei' + (n > 1 ? 'en' : '') + ', ' + (groesse / 1048576).toFixed(1) + ' MB)';
    var feld = dateien.length === 1 ? dateien[0] : null;
    if (feld && window.fetch && window.FormData && (n > 1 || groesse > GRENZE)) {
      e.preventDefault();
      einzeln(f, feld, ziel, t);
      return;
    }
    zeige(t);
    setTimeout(function(){ f.querySelectorAll('button').forEach(function(b){ b.disabled = true; }); }, 0);
  });
  // Home Assistant nimmt pro Anfrage höchstens 16 MB an: mehrere Dateien einzeln hochladen
  var GRENZE = 15.5 * 1048576;
  function einzeln(f, feld, ziel, t){
    var liste = Array.prototype.slice.call(feld.files), meldungen = [], fehler = false, weiter = ziel.split('/')[0];
    f.querySelectorAll('button').forEach(function(b){ b.disabled = true; });
    function naechste(i){
      if (i >= liste.length) {
        location.href = weiter + (weiter.indexOf('?') >= 0 ? '&' : '?') + 'm=' + encodeURIComponent(meldungen.join(' · '))
          + (fehler ? '&f=1' : '');
        return;
      }
      var d = liste[i];
      zeige(t.replace(/\\s*\\(.*\\)$/, '') + ' – Datei ' + (i + 1) + ' von ' + liste.length + ': ' + d.name);
      if (d.size > GRENZE) {
        meldungen.push(d.name + ': grösser als 16 MB – über den Import-Ordner hinzufügen'); fehler = true;
        return naechste(i + 1);
      }
      var fd = new FormData(f);
      fd.delete(feld.name);
      fd.append(feld.name, d, d.name);
      fetch(ziel, {method: 'POST', body: fd, headers: {'X-Einzeln': '1'}, credentials: 'same-origin'})
        .then(function(r){ if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
        .then(function(j){ meldungen.push(liste.length > 1 ? d.name + ': ' + j.meldung : j.meldung);
                           if (j.fehler) fehler = true; if (j.ziel && liste.length === 1) weiter = j.ziel; })
        .catch(function(err){ meldungen.push(d.name + ': ' + err.message); fehler = true; })
        .then(function(){ naechste(i + 1); });
    }
    naechste(0);
  }
  document.addEventListener('click', function(e){
    var a = e.target.closest('a');
    if (!a || a.target || a.hasAttribute('download') || e.ctrlKey || e.metaKey) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('://') >= 0 || h.charAt(0) === '#' || /datei$|export$|\\.csv$|\\.log$/.test(h)) return;
    bar.classList.add('an');
  });
  window.addEventListener('pageshow', function(){ ov.classList.remove('an'); bar.classList.remove('an');
    document.querySelectorAll('button').forEach(function(b){ b.disabled = false; }); });
  var m = document.querySelector('.meldung:not(.fehler)');
  if (m) setTimeout(function(){ m.classList.add('weg'); }, 6000);
  if (location.search.indexOf('m=') >= 0 && history.replaceState) history.replaceState(null, '', location.pathname + location.hash);
  function zeigen(){ if (!location.hash) return; var z = document.getElementById(location.hash.slice(1)); if (!z) return;
    for (var d = z.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
    z.scrollIntoView(); }
  addEventListener('load', zeigen); addEventListener('hashchange', zeigen);
})();
"""

THEMA_KOPF = """<script>(function(){var t='auto';try{t=localStorage.getItem('finanz-theme')||'auto'}catch(e){}
var d=t==='dark'||(t==='auto'&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);
document.documentElement.setAttribute('data-theme',d?'dark':'light');document.documentElement.setAttribute('data-wahl',t)})();</script>"""

THEMA_JS = """(function(){var b=document.getElementById('thema');if(!b)return;var h=document.documentElement,folge=['auto','light','dark'],
txt={auto:'Auto',light:'Hell',dark:'Dunkel'};function zeigen(){b.textContent=txt[h.getAttribute('data-wahl')||'auto']}
function setzen(t){try{localStorage.setItem('finanz-theme',t)}catch(e){}h.setAttribute('data-wahl',t);
var d=t==='dark'||(t==='auto'&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);h.setAttribute('data-theme',d?'dark':'light');
var m=document.querySelector('meta[name=theme-color]');if(m)m.setAttribute('content',d?'#1b2027':'#ffffff');zeigen()}
b.addEventListener('click',function(){var t=h.getAttribute('data-wahl')||'auto';setzen(folge[(folge.indexOf(t)+1)%3])});
if(window.matchMedia)matchMedia('(prefers-color-scheme: dark)').addEventListener('change',function(){if((h.getAttribute('data-wahl')||'auto')==='auto')setzen('auto')});
setzen(h.getAttribute('data-wahl')||'auto')})();
(function(){var a=document.querySelector('nav a.aktiv');if(a&&innerWidth<1200&&innerWidth>=760)a.scrollIntoView({block:'nearest',inline:'center'})})();
document.querySelectorAll('nav button.gl').forEach(function(b){b.addEventListener('click',function(){
var g=b.parentNode;var zu=g.classList.toggle('zu');b.setAttribute('aria-expanded',zu?'false':'true')})});
document.querySelectorAll('main form[method=post]').forEach(function(f){
if(f.id==='einstellungen-form')return;
var n=f.querySelectorAll('input:not([type=hidden]):not([type=file]):not([type=checkbox]),select,textarea').length;if(n<8)return;
var k=f.querySelector('button:not([name=aktion]):not(.loeschen)'),l=document.createElement('div');
l.className='speicherleiste';l.hidden=true;l.innerHTML='<span>Ungespeicherte Änderungen</span><button></button>';
l.querySelector('button').textContent=k?k.textContent:'Speichern';f.appendChild(l);
var g=false;function an(){if(!g){g=true;l.hidden=false}}
f.addEventListener('input',an);f.addEventListener('change',an);f.addEventListener('submit',function(){g=false});
addEventListener('beforeunload',function(e){if(g){e.preventDefault();e.returnValue=''}})});
(function(){var m=document.querySelector('main .meldung');if(m&&location.hash){m.classList.add('schwebend');
setTimeout(function(){m.classList.add('weg')},4000)}})();"""

# Filterleiste für Tabellen mit data-filter: pro Spalte Textsuche oder (bei 2–12 verschiedenen kurzen Werten)
# Mehrfachauswahl; Zustand pro Seite in sessionStorage
FILTER_JS = r"""(function(){
function txt(td){return (td?td.textContent:'').replace(/\s+/g,' ').trim()}
document.querySelectorAll('table[data-filter]').forEach(function(tab,ti){
 var kopf=[].slice.call(tab.querySelectorAll('thead th')).map(function(th){return th.textContent.trim()});
 var zeilen=[].slice.call(tab.tBodies[0].rows);if(zeilen.length<2)return;
 var schl='filter:'+location.pathname+':'+ti,zustand={};try{zustand=JSON.parse(sessionStorage.getItem(schl)||'{}')}catch(e){}
 var leiste=document.createElement('details');leiste.className='filterleiste';
 var sum=document.createElement('summary');leiste.appendChild(sum);
 var feld=document.createElement('div');feld.className='felder';leiste.appendChild(feld);
 var spalten=[];
 kopf.forEach(function(name,i){
  if(!name)return;
  var werte={};zeilen.forEach(function(z){var t=txt(z.cells[i]);if(t)werte[t]=1});
  var liste=Object.keys(werte).sort(function(a,b){return a.localeCompare(b,'de')});
  if(!liste.length)return;
  var mehr=liste.length>=2&&liste.length<=12&&(liste.length<=3||liste.length<=zeilen.length*0.7)
   &&liste.every(function(w){return w.length<=40});
  var lab=document.createElement(mehr?'div':'label');if(mehr)lab.className='wahlfeld';
  if(mehr){
   var d=document.createElement('details');d.className='mehrfach';var s=document.createElement('summary');d.appendChild(s);
   var gew=zustand[i]||[];
   liste.forEach(function(w){var l=document.createElement('label');var c=document.createElement('input');c.type='checkbox';
    c.value=w;c.checked=gew.indexOf(w)>=0;c.addEventListener('change',anwenden);l.appendChild(c);l.appendChild(document.createTextNode(' '+w));d.appendChild(l)});
   var t=document.createElement('span');t.textContent=name;lab.appendChild(t);lab.appendChild(d);
   spalten.push({i:i,name:name,art:'wahl',el:d,sum:s});
  }else{
   var e=document.createElement('input');e.type='search';e.placeholder='enthält …';e.value=zustand[i]||'';
   e.setAttribute('aria-label','Filter '+name);e.addEventListener('input',anwenden);
   lab.appendChild(document.createTextNode(name));lab.appendChild(e);spalten.push({i:i,name:name,art:'text',el:e});
  }
  feld.appendChild(lab);
 });
 var unten=document.createElement('div');unten.className='zeile';var reset=document.createElement('button');reset.type='button';
 reset.className='zweit klein';reset.textContent='Filter zurücksetzen';unten.appendChild(reset);leiste.appendChild(unten);
 reset.addEventListener('click',function(){spalten.forEach(function(sp){if(sp.art==='text')sp.el.value='';
  else sp.el.querySelectorAll('input').forEach(function(c){c.checked=false})});anwenden()});
 tab.parentNode.parentNode.insertBefore(leiste,tab.parentNode);
 function anwenden(){
  var neu={},aktiv=0;
  spalten.forEach(function(sp){if(sp.art==='text'){var v=sp.el.value.trim();if(v){neu[sp.i]=v;aktiv++}}
   else{var g=[].slice.call(sp.el.querySelectorAll('input:checked')).map(function(c){return c.value});
    sp.sum.textContent=g.length?g.join(', '):'alle';if(g.length){neu[sp.i]=g;aktiv++}}});
  var n=0;zeilen.forEach(function(z){var ok=spalten.every(function(sp){var f=neu[sp.i];if(!f)return true;var t=txt(z.cells[sp.i]);
   return sp.art==='text'?t.toLowerCase().indexOf(f.toLowerCase())>=0:f.indexOf(t)>=0});z.style.display=ok?'':'none';if(ok)n++});
  sum.textContent='Filter'+(aktiv?' ('+aktiv+' aktiv)':'')+' · '+n+' von '+zeilen.length;
  leiste.classList.toggle('an',aktiv>0);
  try{sessionStorage.setItem(schl,JSON.stringify(neu))}catch(e){}
 }
 anwenden();if(Object.keys(zustand).length)leiste.open=true;
});})();"""

MENU_KNOPF = ("<button id=\"menu\" type=\"button\" aria-expanded=\"false\" aria-controls=\"nav\" "
              "onclick=\"var s=document.getElementById('side');var o=s.classList.toggle('offen');"
              "this.setAttribute('aria-expanded',o);this.textContent=o?'Schliessen':'Menü'\">Menü</button>")


def _warnungen_heute() -> int:
    try:
        import konfig
        import meta
        heute = date.today().isoformat()
        # gleiche Meldung mehrfach (z. B. bei jedem Durchlauf) zählt einmal
        return len({re.sub(r"\d+", "#", e[2])[:80] for e in meta.protokoll(konfig.datenordner() / "finanz.log",
                                                                             "WARNING", 200) if e[0][:10] == heute})
    except Exception:  # noqa: BLE001
        return 0


def seite(titel: str, pfad: str, inhalt: str, basis: str = "", meldung: str = "", fehler: bool = False,
          ampeln: dict | None = None) -> str:
    import json as _json

    import meta
    ampeln = ampeln or {}
    warnungen = _warnungen_heute()
    gruppen = []
    menu_pfad = next((ziel for quelle, ziel in MENU_ALIAS.items() if pfad == quelle or pfad.startswith(quelle + "/")),
                     pfad)
    for gruppe, eintraege in NAVIGATION:
        links, stati, offen = [], [], gruppe in OFFEN_IMMER
        for p, n in eintraege:
            aktiv = p == menu_pfad or (bool(p) and menu_pfad.startswith(p + "/"))
            offen = offen or aktiv
            st_ = am.schlechteste([ampeln[q] for q in [p] + [q for q, z in MENU_ALIAS.items() if z == p] if ampeln.get(q)])
            stati.append(st_)
            punkt = licht(st_) if st_ in (am.GELB, am.ROT) else ""
            zahl = (f'<span class="zahl" title="Warnungen heute im Protokoll">{warnungen}</span>'
                    if p == "einstellungen" and warnungen else "")
            aktuell = ' aria-current="page"' if aktiv else ""
            links.append(f'<a href="{p or "./"}" class="{"aktiv" if aktiv else ""}"{aktuell}>{punkt}{n}{zahl}</a>')
        gst = am.schlechteste(stati) if stati else ""
        gpunkt = licht(gst) if gst in (am.GELB, am.ROT) else ""
        if len(eintraege) == 1:                         # eine Seite: kein eigener Gruppenkopf
            gruppen.append(f'<div class="grp einzeln">{"".join(links)}</div>')
            continue
        if gruppe in OFFEN_IMMER:
            kopf = f'<span class="gl">{gruppe}</span>'
        else:
            kopf = (f'<button type="button" class="gl" aria-expanded="{"true" if offen else "false"}">'
                    f'<span>{gruppe}</span>{gpunkt}</button>')
        gruppen.append(f'<div class="grp{"" if offen else " zu"}">{kopf}{"".join(links)}</div>')
    m = f'<div class="meldung{" fehler" if fehler else ""}" role="status">{escape(meldung)}</div>' if meldung else ""
    # Dateiauswahl ohne eigene Beschriftung: für Screenreader benennen
    inhalt = re.sub(r'<input type="file"(?![^>]*aria-label)', '<input type="file" aria-label="Datei auswählen"', inhalt)
    if 'id="sichtung-laeuft"' not in inhalt:
        m += sichtung_fortschritt()
    v = meta.version()
    return f"""<!doctype html><html lang="de-CH"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><base href="{escape(basis)}/">
<meta name="theme-color" content="#ffffff"><title>{escape(titel)} – Finanzplanung</title>{THEMA_KOPF}<style>{CSS}</style></head>
<body><div id="lade"></div><div class="app"><aside class="side" id="side"><div class="top">
<a class="marke" href="./">💰 Finanzen</a><a class="version" href="aenderungen" title="Was ist neu in dieser Version">v{escape(v)}</a>
<button id="thema" type="button" title="Darstellung umstellen: Auto (wie das Gerät) → Hell → Dunkel" aria-label="Darstellung umstellen">Auto</button>
{MENU_KNOPF}</div>
<nav id="nav" aria-label="Hauptmenü">{"".join(gruppen)}</nav></aside>
<div class="inhalt"><main><h1>{escape(titel)}</h1>{reiter(pfad, warnungen)}{teilleiste(pfad)}{m}{inhalt}</main>
<footer>Finanzplanung v{escape(v)} · <a href="aenderungen">Änderungen</a> · <a href="protokoll">Protokoll</a>
<br>Keine Anlage-, Steuer- oder Rechtsberatung.</footer></div></div>
<div id="status" aria-live="polite"><div class="status-box"><div class="spinner"></div><p id="status-text">Bitte warten …</p></div></div>
<script>{JS % _json.dumps(STATUS_TEXTE, ensure_ascii=False)}</script><script>{THEMA_JS}</script><script>{FILTER_JS}</script><script>{TEIL_JS}</script></body></html>"""


def licht(status: str, titel: str = "") -> str:
    """Ampel-Punkt; Text für Screenreader und Tooltip."""
    t = titel or am.TEXT.get(status, "")
    return f'<span class="ampel {status}" title="{escape(t)}" role="img" aria-label="Ampel {escape(am.TEXT.get(status, ""))}"></span>'


def kurztext(text: str, mehr: str = "mehr") -> str:
    """Erster Satz sichtbar, der Rest zum Aufklappen (für lange Erinnerungs- und Hinweistexte)."""
    t = (text or "").strip()
    m = re.search(r"(?<=[^\d\s.][.!?])\s+(?=[A-ZÄÖÜ«(])", t[25:]) if len(t) > 110 else None
    if not m:
        return f"<span>{escape(t)}</span>"
    i = 25 + m.start()
    return (f'<span>{escape(t[:i])}</span> <details class="mehr"><summary>{mehr}</summary>'
            f'<span>{escape(t[i:].strip())}</span></details>')


def kpi(wert: str, text: str, klasse: str = "", ampel: str = "", woher_: str = "") -> str:
    punkt = licht(ampel) if ampel else ""
    return f'<div class="kpi">{punkt}<b class="{klasse}">{wert}</b><span>{escape(text)}</span>{woher_}</div>'


HERKUNFT_STATUS = {"ok": ("bestätigt", am.GRUEN), "standard": ("Standardwert", am.GRAU),
                   "pruefen": ("zu prüfen", am.GELB), "unbekannt": ("Herkunft unbekannt", am.GRAU),
                   "veraltet": ("veraltet?", am.GELB), "beispiel": ("Beispielwert der Vorlage", am.ROT)}


def woher(k: dict, db, rechnung: str, pfade: list[str] | None = None, zusatz: list[str] | None = None) -> str:
    """Aufklappbares «i» an einer Kennzahl: wie sie gerechnet wird, aus welchen Werten (mit Herkunft und Stand)."""
    import herkunft
    try:
        infos = herkunft.alle(db, k)
    except Exception:  # noqa: BLE001
        infos = {}
    zeilen, schlecht = [], False
    for p in pfade or []:
        i = infos.get(p)
        if i is None:
            continue
        name = _gruppe_name(k, p) + _feld_titel(k, p)
        st_, farbe = HERKUNFT_STATUS.get(i.status, ("", am.GRAU))
        schlecht |= i.status == "beispiel"
        wert = i.wert if not isinstance(i.wert, (int, float)) or isinstance(i.wert, bool) else (
            chf(i.wert) if abs(i.wert) >= 100 else f"{i.wert:g}")
        detail = i.text if i.text == st_ else f"{i.text} · {st_}"
        zeilen.append(f'<li>{licht(farbe)}<a href="einstellungen#f-{p.replace(".", "-")}">{escape(name)}</a>: '
                      f'<strong>{escape(str(wert))}</strong> <small class="leise">{escape(detail)}</small></li>')
    zeilen += [f"<li>{z}</li>" for z in zusatz or []]
    warn = ('<p class="schlecht">Mindestens ein Wert ist noch der Beispielwert der Vorlage – diese Zahl stimmt so '
            'nicht.</p>' if schlecht else "")
    return (f'<details class="woher"><summary title="Woher kommt die Zahl?" aria-label="Woher kommt die Zahl?">'
            f'{"!" if schlecht else "i"}</summary><div>{warn}<p>{rechnung}</p>'
            + (f'<ul class="hinweise">{"".join(zeilen)}</ul>' if zeilen else "")
            + '<p class="leise"><a href="datenqualitaet">Alle Werte prüfen</a> · <a href="annahmen">Annahmen</a></p>'
              '</div></details>')


def _feld_titel(k: dict, pfad: str) -> str:
    for p, t in alle_felder(k):
        if p == pfad:
            return t
    return pfad.rsplit(".", 1)[-1]


def karte(titel: str, inhalt: str, zu: bool = False, kurz: str = "") -> str:
    """Karte; `zu`: zugeklappt (selten Gebrauchtes) mit Titel und optional einem kurzen Hinweis daneben."""
    if zu:
        return (f'<details class="karte klapp"><summary><h2>{escape(titel)}</h2>'
                f'{f"<span class=leise>{escape(kurz)}</span>" if kurz else ""}</summary>{inhalt}</details>')
    return f'<section class="karte"><h2>{escape(titel)}</h2>{inhalt}</section>'


def tabelle(kopf: list[str], zeilen: list[list], zahlen_ab: int = 1, karten: bool = False,
            responsiv: bool | None = None, filter: bool = False) -> str:
    """Tabelle; ab fünf Spalten auf dem Handy als Karten (Beschriftung je Zelle). `filter`: Filterleiste darüber
    (pro Spalte Textsuche bzw. Mehrfachauswahl bei wenigen verschiedenen Werten; nur im Browser)."""
    th = "".join(f'<th class="{"z" if i >= zahlen_ab else ""}">{escape(h)}</th>' for i, h in enumerate(kopf))
    tr = []
    for z in zeilen:
        tds = "".join(f'<td class="{"z" if i >= zahlen_ab else ""}" data-label="{escape(kopf[i]) if i < len(kopf) else ""}">'
                      f'{c}</td>' for i, c in enumerate(z))
        tr.append(f"<tr>{tds}</tr>")
    # lange Texte in Wertspalten: auf dem Handy ebenfalls als Karten
    lang = len(kopf) >= 3 and any(len(re.sub(r"<[^>]+>", "", str(c))) > 45 for z in zeilen for c in z[1:])
    if responsiv is None:
        responsiv = len(kopf) > 4 or lang or karten
    klasse = ' class="responsiv"' if responsiv else ' class="matrix"' if responsiv is False and len(kopf) > 4 else ""
    daten = ' data-filter="1"' if filter and len(zeilen) > 1 else ""
    return f'<div class="tab"><table{klasse}{daten}><thead><tr>{th}</tr></thead><tbody>{"".join(tr)}</tbody></table></div>'


def hinweisliste(punkte: list[str]) -> str:
    if not punkte:
        return '<p class="gut">Keine Auffälligkeiten.</p>'
    return '<ul class="hinweise">' + "".join(f"<li>{escape(p)}</li>" for p in punkte) + "</ul>"


# ---------------------------------------------------------------- Übersicht

def _checkliste_html(liste) -> str:
    zeilen = []
    for p in liste.punkte:
        st_ = am.GRUEN if p.fertig else am.GELB if p.auto is False else ""
        knopf = (f'<form method="post" action="checklisten/abhaken" class="zeile"><input type="hidden" name="liste" '
                 f'value="{escape(liste.schluessel)}"><input type="hidden" name="punkt" value="{escape(p.schluessel)}">'
                 + (f'<input type="hidden" name="aus" value="1"><button class="zweit klein">zurücksetzen</button>'
                    if p.erledigt else '<button class="klein">erledigt</button>') + "</form>")
        if p.auto is True and not p.erledigt:
            knopf = '<span class="chip gut">laut Daten erledigt</span>'
        zeilen.append(f'<li class="erinnerung">{licht(st_ or am.GRAU, "")}<div><b>{escape(p.titel)}</b>'
                      f'<br><span>{escape(p.text)}</span>'
                      + (f'<br><small class="leise">{escape(p.grund)}</small>' if p.grund else "")
                      + f' <a href="{p.seite}">öffnen</a></div>{knopf}</li>')
    fertig = sum(1 for p in liste.punkte if p.fertig)
    return (f'<p class="leise">{fertig} von {len(liste.punkte)} erledigt · fällig {liste.faellig:%d.%m.%Y}</p>'
            f'<ul class="hinweise ohne">{"".join(zeilen)}</ul>')


def konkubinat_seite(k: dict, db) -> str:
    """Konkubinat-Check: je Bereich, was im Konkubinat gilt und was bei euch geregelt ist."""
    import konkubinat as ko
    if not ko.aktiv(k):
        return karte("Konkubinat", '<p class="leise">Der Konkubinat-Check gilt für unverheiratete Paare (Zivilstand '
                                   'unter Einstellungen → Haushalt).</p>')
    punkte = ko.pruefen(k, db)
    gut, offen = ko.zusammenfassung(punkte)
    teile = [f'<div class="kpis">{kpi(str(gut), "Bereiche geregelt", ampel=am.GRUEN if gut else "")}'
             f'{kpi(str(offen), "Bereiche zu regeln", ampel=am.GELB if offen else am.GRUEN)}</div>']
    for bereich in dict.fromkeys(p.bereich for p in punkte):
        zeilen = []
        for p in (x for x in punkte if x.bereich == bereich):
            tun = (f'<b>{escape(p.tun)}</b>' if p.tun else
                   ('<span class="gut">geregelt</span>' if p.status == am.GRUEN else '<span class="leise">Information</span>'))
            link = f' <a href="{escape(p.seite)}" style="white-space:nowrap">öffnen</a>' if p.seite else ""
            zeilen.append([f'{licht(p.status)} <b>{escape(p.titel)}</b>', escape(p.lage), tun + link])
        teile.append(karte(bereich, tabelle(["Thema", "Lage im Konkubinat", "Nächster Schritt"], zeilen, zahlen_ab=9,
                                            karten=True)))
    teile.append(nachlass_checkliste_karte(k, k.get("nachlass") or {}, "konkubinat#t-checkliste"))
    teile.append('<p class="leise">Status aus der Checkliste, der PK-Meldung, dem Beginn '
                 'des gemeinsamen Haushalts und dem <a href="szenarien">Heiratsvergleich</a>. Vereinfachte Übersicht, '
                 'keine Rechtsberatung – für Testament, Erbvertrag und Konkubinatsvertrag eine Fachperson beiziehen.</p>')
    return "".join(teile)


def zinsrisiko_karte(k: dict, db) -> str:
    import zinsrisiko as zr
    try:
        r_ = zr.rechnen(k, db)
    except Exception:  # noqa: BLE001
        return ""
    if not r_:
        return ""
    zeilen = []
    for z in r_.zeilen:
        bleibt = f'<span class="{"schlecht" if z.bleibt_monat < 0 else ""}">{chf(z.bleibt_monat)}</span>'
        trag = f'<span class="{"schlecht" if z.tragbarkeit > k["kennzahlen"]["tragbarkeit_max"] else ""}">{z.tragbarkeit:.1f} %</span>'
        zeilen.append([f"{z.zins:.0f} %", "–" if not z.direkt else chf(z.direkt), chf(z.rest), chf(z.netto_jahr),
                       ("+" if z.mehr_monat > 0 else "") + chf(z.mehr_monat), bleibt, trag])
    kpis = (f'<div class="kpis">{kpi(f"{r_.schmerzgrenze:.1f} %" if r_.schmerzgrenze is not None else "–", "Schmerzgrenze Zins", ampel=am.GRUEN if (r_.schmerzgrenze or 99) >= 5 else am.GELB if (r_.schmerzgrenze or 0) >= 3.5 else am.ROT)}'
            f'{kpi(chf(r_.hypothek_heute), f"Hypothek heute zu {r_.zins_heute:g} %")}'
            f'{kpi(chf(r_.sparen_monat), "Sparen pro Monat heute")}</div>')
    spalten = erklaerung(
        '<ul class="hinweise"><li><b>direkt:</b> zusätzliche direkte Amortisation bei der Fälligkeit (– = keine).</li>'
        '<li><b>Zinsen netto:</b> pro Jahr nach Steuern; nach dem Wegfall des Eigenmietwerts nur noch der vermietete '
        'Anteil abziehbar.</li><li><b>Mehrkosten:</b> pro Monat gegenüber heute, inklusive übriger Wirkung des '
        'Systemwechsels (Eigenmietwert, Unterhalt).</li><li><b>Sparen danach:</b> geplantes Sparen minus Mehrkosten.'
        '</li><li><b>Tragbarkeit:</b> Zins und 1 % Unterhalt im Verhältnis zu den heutigen Löhnen.</li></ul>',
        "Was bedeuten die Spalten?")
    return karte(f"Zinsrisiko ab {r_.faellig:%m.%Y}", kpis + tabelle(
        ["Zins", "direkt", "Resthypothek", "Zinsen netto", "Mehrkosten/Monat", "Sparen danach", "Tragbarkeit"],
        zeilen, zahlen_ab=1, responsiv=False) + spalten + hinweisliste(r_.hinweise))


def entnahme_seite(k: dict, db) -> str:
    import entnahme as en
    p = en.rechnen(k, db)
    if not p:
        return karte("Entnahmeplan", '<p>Zuerst den Bedarf im Ruhestand erfassen: <a href="einstellungen#f-haushalt-'
                                     'bedarf_ruhestand">Einstellungen → Haushalt</a>.</p>')
    zeilen = []
    for v in p.varianten:
        reicht = ('<span class="gut">bis ' + str(p.bis_alter) + "</span>") if v.reicht_bis is None else \
            f'<span class="schlecht">bis {v.reicht_bis}</span>'
        zeilen.append([f"<b>{escape(v.name)}</b>", chf(v.rente_jahr), chf(v.steuern_kapital), chf(v.steuern_laufend),
                       chf(v.steuern), chf(v.vermoegen_85), chf(v.vermoegen_ende), reicht])
    c = en.konfiguration(k)
    form = (f'<form method="post" action="entnahme/annahmen" class="vergleich-form"><div class="felder">'
            f'<label>Rechnen bis Alter<input name="bis_alter" inputmode="numeric" value="{int(c["bis_alter"])}"></label>'
            f'<label>Abzüge pro Person<input name="abzuege" inputmode="numeric" value="{int(c["abzuege"])}"></label>'
            '</div><div class="zeile"><button>Aktualisieren</button></div></form>')
    spalten = erklaerung(
        '<ul class="hinweise"><li>Alle Beträge in heutigen Franken, je Steuereinheit gerechnet und zusammengezählt.</li>'
        '<li><b>Renten 1. Jahr:</b> AHV und PK-Rente im ersten Ruhestandsjahr.</li>'
        '<li><b>Kapitalsteuer:</b> auf PK-Kapital und 3a (gestaffelt).</li>'
        '<li><b>laufende Steuern:</b> Einkommens- und Vermögenssteuer bis zum Endalter.</li>'
        f'<li><b>Vermögen mit 85 / {p.bis_alter}:</b> freies Vermögen nach Bedarf und Steuern '
        f'(Rendite {float(k["haushalt"].get("entnahme_rendite", 0) or 0):g} % minus Teuerung).</li></ul>',
        "Was bedeuten die Spalten?")
    teile = [karte("Rente oder Kapital", form + tabelle(
        ["Variante", "Renten 1. Jahr", "Kapitalsteuer", "laufende Steuern", "Steuern total", "Vermögen mit 85",
         f"Vermögen mit {p.bis_alter}", "Geld reicht"], zeilen, zahlen_ab=1, responsiv=False) + spalten
        + hinweisliste(p.hinweise))]
    if p.bezugsplan:
        teile.append(karte("Bezugsplan (wie eingestellt)", tabelle(
            ["Jahr", "Steuereinheit", "Kapitalbezug", "Kapitalsteuer"],
            [[str(j), escape(e), chf(b), chf(st_)] for j, e, b, st_ in p.bezugsplan], zahlen_ab=2)
            + '<p class="leise">PK-Kapitalanteil und 3a-Konten unter <a href="einstellungen#t-person-0">Einstellungen '
              '→ Personen</a>; geplante Einkäufe unter Vorsorge.</p>'))
    eing = next((v for v in p.varianten if v.schluessel == "eingestellt"), None)
    if eing:
        for e, js in eing.jahre.items():
            z_ = [[str(z.jahr), chf(z.einnahmen), chf(z.kapital_netto), chf(z.steuern), chf(z.entnahme),
                   chf(z.vermoegen)] for z in js if (z.jahr - js[0].jahr) % 5 == 0 or z.kapital_netto or z.luecke]
            teile.append(karte(f"Jahr für Jahr – {e}", tabelle(
                ["Jahr", "Renten", "Kapital netto", "Steuern", "aus Vermögen", "Vermögen Ende"], z_, zahlen_ab=1),
                zu=True, kurz="alle 5 Jahre und Bezugsjahre"))
    teile.append(hinterbliebene_karte(k, db))
    teile.append(stresstest_karte(k, db))
    teile.append('<p class="leise">Vereinfachte Planung: Tarife in heutigen Franken, keine Waisenrenten, keine '
                 'Rückzahlung der Hypothek. Annahmen unter <a href="annahmen">Annahmen</a>.</p>')
    return "".join(teile)


def hinterbliebene_karte(k: dict, db) -> str:
    import entnahme as en
    import hinterbliebene as hb
    e = hb.rechnen(k, db)
    if not e:
        return ""
    c = hb.konfiguration(k)
    zeilen = []
    for s_ in e.szenarien:
        reicht = ('<span class="gut">ja</span>' if s_.reicht_bis is None else
                  f'<span class="schlecht">bis {s_.reicht_bis}</span>')
        zeilen.append([f"<b>{escape(s_.verstorben)}</b> ({s_.jahr})", escape(s_.ueberlebend), escape(s_.name),
                       chf(s_.renten_vorher), chf(s_.renten_nachher), chf(s_.partnerrente_pk) if s_.partnerrente_pk else "–",
                       chf(s_.vermoegen_eigen), chf(s_.erbe) if s_.erbe else "–", reicht, chf(s_.vermoegen_ende)])
    form = ('<form method="post" action="entnahme/annahmen" class="vergleich-form"><div class="felder">'
            f'<label>Tod mit Alter<input name="tod_alter" inputmode="numeric" value="{int(c["tod_alter"])}"></label>'
            f'<label>Bedarf allein in %<input name="bedarf_allein" inputmode="numeric" value="{float(c["bedarf_allein"]):g}"></label>'
            '</div><div class="zeile"><button>Aktualisieren</button></div></form>')
    spalten = erklaerung(
        '<ul class="hinweise"><li>Heutige Franken pro Jahr. <b>Renten vorher:</b> AHV und PK beider im Todesjahr; '
        '<b>nachher:</b> des Überlebenden inklusive Partnerrente der PK (Ehepaar: AHV ohne Plafonierung mit 20 % '
        'Zuschlag).</li><li><b>Vermögen eigen / Erbe:</b> was dem Überlebenden gehört bzw. zufällt (Konkubinat nur mit '
        'Testament, minus Erbschaftssteuer).</li><li><b>reicht:</b> bis zum Endalter des Überlebenden, mit '
        f'{float(c["bedarf_allein"]):g} % des Haushaltsbedarfs.</li></ul>', "Was ist gerechnet?")
    return karte("Tod eines Partners im Ruhestand", form + tabelle(
        ["Tod (Jahr)", "überlebt", "Variante", "Renten vorher", "nachher", "davon PK-Partnerrente", "Vermögen eigen",
         "Erbe", "reicht", f"Vermögen mit {en.konfiguration(k)['bis_alter']}"], zeilen, zahlen_ab=3, responsiv=False)
        + spalten + hinweisliste(e.hinweise))


def stresstest_karte(k: dict, db) -> str:
    import entnahme as en
    t = en.stresstest(k, db)
    if not t:
        return ""
    erg, reserve, luecke, h = t
    c = en.konfiguration(k)
    zeilen = []
    for x in erg:
        def reicht(j):
            return '<span class="gut">ja</span>' if j is None else f'<span class="schlecht">bis {j}</span>'
        zeilen.append([f"<b>{escape(x.name.split(' (')[0])}</b>", reicht(x.reicht_normal), reicht(x.reicht_crash),
                       chf(x.vermoegen_85_normal), chf(x.vermoegen_85_crash), chf(x.verlust)])
    form = ('<form method="post" action="entnahme/annahmen" class="vergleich-form"><div class="felder">'
            f'<label>Crash in %<input name="crash" inputmode="numeric" value="{float(c["crash"]):g}"></label>'
            f'<label>Aktienanteil in %<input name="aktienanteil" inputmode="numeric" value="{float(c["aktienanteil"]):g}"></label>'
            f'<label>Reserve in Jahren<input name="reserve_jahre" inputmode="numeric" value="{float(c["reserve_jahre"]):g}"></label>'
            '</div><div class="zeile"><button>Aktualisieren</button></div></form>')
    kpis = (f'<div class="kpis">{kpi(chf(reserve), "empfohlene Reserve auf Konten")}'
            f'{kpi(chf(luecke), "Entnahme pro Jahr aus dem Vermögen")}</div>')
    return karte("Börsencrash zum Pensionsbeginn", kpis + form + tabelle(
        ["Variante", "reicht normal", "reicht mit Crash", "Vermögen mit 85", "mit Crash", "weniger am Ende"], zeilen,
        zahlen_ab=1, responsiv=False) + hinweisliste(h)
        + '<p class="leise">Verlust im ersten Ruhestandsjahr, danach die normale Rendite – ohne Aufholeffekt '
          '(vorsichtig).</p>')


def pflege_seite(k: dict, db) -> str:
    import pflege as pf
    c = pf.konfiguration(k)
    faelle = pf.rechnen(k, db)
    zeilen = []
    for f in faelle:
        gedeckt = ('<span class="gut">Renten decken</span>' if f.jahre_gedeckt is None else
                   f'<span class="{"gut" if f.jahre_gedeckt >= f.dauer * 2 else "schlecht" if f.jahre_gedeckt < f.dauer else ""}">'
                   f'{f.jahre_gedeckt:.0f} Jahre</span>' if f.jahre_gedeckt <= 30 else '<span class="gut">über 30 Jahre</span>')
        el = ("Hausanteil zählt" if f.haus_zaehlt else "–" if f.el_ab is None else
              "sofort" if f.el_ab == 0 else f"nach {f.el_ab:.0f} Jahren")
        zeilen.append([f"<b>{escape(f.person)}</b> ({f.jahr})", chf(f.kosten), chf(f.renten), chf(f.hilflosen),
                       chf(f.luecke), chf(f.vermoegen), chf(f.hausanteil), gedeckt, chf(f.kosten_dauer), el])
    grade = "".join(f'<option value="{g}"{" selected" if c["hilflosigkeit"] == g else ""}>{g}</option>'
                    for g in ("keine", "leicht", "mittel", "schwer"))
    form = ('<form method="post" action="pflege/annahmen" class="vergleich-form"><div class="felder">'
            f'<label>Heimtaxe pro Tag<input name="taxe_tag" inputmode="numeric" value="{float(c["taxe_tag"]):g}"></label>'
            f'<label>Eintritt mit Alter<input name="eintritt_alter" inputmode="numeric" value="{int(c["eintritt_alter"])}"></label>'
            f'<label>Dauer Jahre<input name="dauer_jahre" inputmode="numeric" value="{int(c["dauer_jahre"])}"></label>'
            f'<label>Hilflosigkeit<select name="hilflosigkeit">{grade}</select></label>'
            '</div><div class="zeile"><button>Aktualisieren</button></div></form>')
    spalten = erklaerung(
        '<ul class="hinweise"><li>Pro Person und Jahr, heutige Franken.</li>'
        f'<li><b>Heimkosten:</b> Taxe {float(c["taxe_tag"]):g} + Pflege-Eigenanteil {float(c["pflege_tag"]):g} pro Tag '
        f'plus {float(c["auslagen_monat"]):g} persönliche Auslagen pro Monat.</li>'
        '<li><b>Renten:</b> AHV und PK-Rente im Eintrittsjahr; <b>HE:</b> Hilflosenentschädigung der AHV.</li>'
        '<li><b>Vermögen:</b> freies Vermögen der Person bei Eintritt laut Entnahmeplan (wie eingestellt).</li>'
        '<li><b>reicht für:</b> Vermögen geteilt durch die jährliche Lücke (ohne Hausanteil).</li>'
        '<li><b>EL möglich:</b> wann das Vermögen unter die Schwelle der Ergänzungsleistungen fällt.</li></ul>',
        "Was bedeuten die Spalten?")
    hinw = [h for f in faelle for h in f.hinweise]
    teile = [karte("Pflegeheim: Kosten und Deckung", form + tabelle(
        ["Person (Eintritt)", "Heimkosten", "Renten", "HE", "Lücke pro Jahr", "Vermögen", "Hausanteil", "reicht für",
         f"Lücke {int(c['dauer_jahre'])} Jahre", "EL möglich"], zeilen, zahlen_ab=1, responsiv=False) + spalten
        + hinweisliste(list(dict.fromkeys(hinw)))),
        karte("Was ihr tun könnt", hinweisliste(pf.massnahmen(k))),
        '<p class="leise">Vereinfachte Übersicht, keine Rechtsberatung. Taxen je Heim, Pflegestufe und die genaue '
        'EL-Berechnung bei der Ausgleichskasse (SVA) prüfen.</p>']
    return "".join(teile)


def _liste_form(name: str, felder: list[str], knopf: str = "Hinzufügen") -> str:
    return (f'<form method="post" action="liste/{name}" class="vergleich-form"><input type="hidden" name="aktion" '
            f'value="neu"><div class="felder">{"".join(felder)}</div><div class="zeile"><button>{knopf}</button></div>'
            '</form>')


def _weg_knopf(name: str, nr: int, frage: str) -> str:
    return (f'<form method="post" action="liste/{name}" class="inline"><input type="hidden" name="aktion" value="weg">'
            f'<input type="hidden" name="nr" value="{nr}"><button class="zweit klein loeschen" title="löschen" aria-label="löschen" '
            f'onclick="return confirm(\'{escape(frage)}\')">✕</button></form>')


def _person_wahl(k: dict, gewaehlt: str = "") -> str:
    return "".join(f'<option{" selected" if p["name"] == gewaehlt else ""}>{escape(p["name"])}</option>'
                   for p in k["personen"])


def generationen_seite(k: dict, db) -> str:
    import generationen as ge
    p = ge.rechnen(k)
    teile = []
    if p.posten:
        kpis = (f'<div class="kpis">{kpi(chf(p.rein), "erwartet bzw. erhalten")}'
                f'{kpi(chf(p.raus), "an Kinder und Eltern")}'
                + "".join(kpi(("+" if v >= 0 else "") + chf(v), f"{escape(n)} bis zur Pensionierung")
                          for n, v in p.bis_pension.items() if v) + "</div>")
        zeilen = [[escape(ge.ARTEN.get(x.art, x.art)), escape(x.person), escape(x.wer),
                   chf(x.betrag) + (" pro Jahr" if x.art == "unterstuetzung" else ""),
                   str(x.jahr) + (f"–{x.bis}" if x.art == "unterstuetzung" and x.bis != x.jahr else ""),
                   _weg_knopf("generationen", x.nr, "Posten löschen?")] for x in p.posten]
        teile.append(karte("Geld zwischen den Generationen", kpis + tabelle(
            ["Art", "Person", "von / an", "Betrag", "Jahr", ""], zeilen, zahlen_ab=3)))
        if len(p.jahre) > 1:
            teile.append(karte("Jahr für Jahr", tabelle(["Jahr", "netto"], [[str(j), ("+" if v >= 0 else "") + chf(v)]
                                                                         for j, v in p.jahre.items()], zahlen_ab=1),
                               zu=True, kurz=f"{len(p.jahre)} Jahre"))
    arten = "".join(f'<option value="{a}">{escape(t)}</option>' for a, t in ge.ARTEN.items())
    form = _liste_form("generationen", [
        f'<label>Art<select name="art">{arten}</select></label>',
        f'<label>Person<select name="person">{_person_wahl(k)}</select></label>',
        '<label>von bzw. an<input name="wer" placeholder="z. B. Eltern, Kind" required></label>',
        '<label>Betrag (pro Jahr bei Unterstützung)<input name="betrag" inputmode="numeric" required></label>',
        f'<label>Jahr<input name="jahr" inputmode="numeric" value="{date.today().year}" required></label>',
        '<label>bis Jahr (Unterstützung)<input name="bis" inputmode="numeric"></label>'])
    teile.append(karte("Posten erfassen", form, zu=bool(p.posten)))
    teile.append(karte("Hinweise", hinweisliste(p.hinweise)))
    teile.append('<p class="leise">Heutige Franken, ohne Rendite. Vereinfachte Übersicht, keine Rechts- oder '
                 'Steuerberatung.</p>')
    return "".join(teile)


def sparziele_seite(k: dict, db) -> str:
    import sparziele as sz
    import vermoegen as vm
    ziele = sz.rechnen(k, db)
    teile = []
    if ziele:
        noetig, sparen = sz.tragbar(k, ziele)
        kpis = (f'<div class="kpis">{kpi(chf(noetig), "nötig pro Monat für alle Ziele", ampel=am.GRUEN if noetig <= sparen else am.GELB)}'
                f'{kpi(chf(sparen), "geplantes Sparen pro Monat")}'
                f'{kpi(str(sum(1 for z in ziele if z.status == am.GRUEN)) + " von " + str(len(ziele)), "Ziele erreicht")}</div>')
        zeilen = []
        for z in ziele:
            balken = (f'<div class="fortschritt" role="progressbar" aria-valuenow="{z.fortschritt:.0f}" aria-valuemin="0" '
                      f'aria-valuemax="100"><i style="width:{z.fortschritt:.0f}%"></i></div>')
            stand = (f'{chf(z.stand)}<br><small class="leise">Konto {escape(z.konto)}</small>' if z.konto else
                     f'<form method="post" action="liste/sparziele" class="inline"><input type="hidden" name="aktion" '
                     f'value="aendern"><input type="hidden" name="nr" value="{z.nr}"><input name="stand" '
                     f'aria-label="Stand {escape(z.name)}" value="{z.stand:.0f}" inputmode="numeric" style="width:6em">'
                     '<button class="zweit klein">✓</button></form>')
            zeilen.append([f'{licht(z.status)} <b>{escape(z.name)}</b>', chf(z.betrag), f"{z.datum:%m.%Y}", stand,
                           balken + f'<small>{z.fortschritt:.0f} %</small>',
                           "erreicht" if z.status == am.GRUEN else chf(z.noetig_monat),
                           _weg_knopf("sparziele", z.nr, f"Ziel {z.name} löschen?")])
        hinw = []
        if noetig > sparen:
            hinw.append(f"Die Ziele brauchen zusammen {chf(noetig - sparen)} pro Monat mehr als das geplante Sparen – "
                        "Datum verschieben, Betrag senken oder das Sparen erhöhen.")
        hinw.append("Für Ziele in weniger als fünf Jahren ein Sparkonto statt Wertschriften – Kursschwankungen haben "
                    "keine Zeit, sich zu erholen.")
        teile.append(karte("Sparziele", kpis + tabelle(["Ziel", "Betrag", "bis", "Stand", "Fortschritt",
                                                        "nötig pro Monat", ""], zeilen, zahlen_ab=1, responsiv=True)
                           + hinweisliste(hinw)))
    konten = "".join(f"<option>{escape(x['name'])}</option>" for x in vm.konten(db)
                     if not x.get("aufgeloest") and x["art"] in ("bank", "kindersparen", "depot"))
    form = _liste_form("sparziele", [
        '<label>Ziel<input name="name" placeholder="z. B. Küche, Auto, Reise" required></label>',
        '<label>Betrag<input name="betrag" inputmode="numeric" required></label>',
        '<label>bis (Monat)<input name="datum" type="month" required></label>',
        f'<label>Konto (optional)<select name="konto"><option value="">– Stand von Hand –</option>{konten}</select></label>',
        '<label>Stand heute<input name="stand" inputmode="numeric"></label>'])
    teile.append(karte("Ziel erfassen", form + '<p class="leise">Mit einem Konto zählt dessen Saldo als Stand.</p>',
                       zu=bool(ziele)))
    return "".join(teile)


def umzug_seite(k: dict, db) -> str:
    import umzug as uz
    c = uz.konfiguration(k)
    gem = uz.vergleich(k, db)
    zeilen = []
    for g in gem:
        diff = ("" if g.nr is None else
                f'<span class="{"gut" if g.differenz < 0 else "schlecht" if g.differenz > 0 else ""}">'
                f'{"+" if g.differenz > 0 else ""}{chf(g.differenz)}</span>')
        zeilen.append([f"<b>{escape(g.name)}</b>" + ("" if g.nr is None else f' {_weg_knopf("umzug", g.nr, "Gemeinde löschen?")}'),
                       f"{g.steuerfuss:g} %", "–" if g.region is None else str(g.region), chf(g.steuern),
                       "–" if g.krankenkasse is None else chf(g.krankenkasse), chf(g.wohnen), chf(g.pendeln),
                       chf(g.total), diff])
    heute = ('<form method="post" action="umzug/heute" class="vergleich-form"><div class="felder">'
             f'<label>Wohnkosten heute pro Monat<input name="wohnkosten_heute" inputmode="numeric" value="{float(c.get("wohnkosten_heute") or 0):g}"></label>'
             f'<label>Arbeitsweg heute km (einfach, alle)<input name="arbeitsweg_km_heute" inputmode="decimal" value="{float(c.get("arbeitsweg_km_heute") or 0):g}"></label>'
             '</div><div class="zeile"><button class="zweit">Speichern</button></div></form>')
    form = _liste_form("umzug", [
        '<label>Gemeinde<input name="name" required></label>',
        '<label>Steuerfuss % der Staatssteuer<input name="steuerfuss" inputmode="decimal" required></label>',
        '<label>Prämienregion<input name="region" inputmode="numeric" placeholder="1, 2 oder 3"></label>',
        '<label>Wohnkosten pro Monat<input name="wohnkosten" inputmode="numeric"></label>',
        '<label>Arbeitsweg km (einfach)<input name="arbeitsweg_km" inputmode="decimal"></label>'])
    spalten = erklaerung(
        '<ul class="hinweise"><li>Alles pro Jahr. <b>Steuern:</b> Staats- und Gemeindesteuer auf dem Einkommen; die '
        'Staatssteuer bleibt gleich, die Gemeindesteuer folgt dem Steuerfuss.</li><li><b>Krankenkasse:</b> '
        'Grundversicherung des Haushalts mit gleicher Franchise und gleichem Modell in der Prämienregion.</li>'
        f'<li><b>Arbeitsweg:</b> km × 2 × {float(c["arbeitstage"]):g} Tage × CHF {float(c["km_kosten"]):.2f} '
        '(Auto, Vollkosten).</li></ul>', "Was ist gerechnet?")
    teile = [karte("Gemeinden im Vergleich", tabelle(
        ["Gemeinde", "Steuerfuss", "Region", "Steuern", "Krankenkasse", "Wohnen", "Arbeitsweg", "Total", "gegenüber heute"],
        zeilen, zahlen_ab=1, responsiv=False) + spalten + heute
        + hinweisliste(list(dict.fromkeys(h for g in gem for h in g.hinweise))
                       + ["Den Steuerfuss jeder Gemeinde findest du auf der Website des Kantons (Steuerfüsse der Gemeinden)."
                          " Vermögenssteuer, Liegenschaftssteuer, Handänderung und Umzugskosten sind nicht gerechnet."])),
             karte("Gemeinde hinzufügen", form, zu=len(gem) > 1)]
    if not gem[0].steuerfuss:
        teile.insert(0, '<p class="leise">⚠️ Ohne den heutigen Gemeindesteuerfuss rechnet die App die Steuern der '
                        'Gemeinden wie heute – bitte unter <a href="einstellungen#f-steuern-gemeindesteuerfuss">'
                        'Einstellungen → Steuern</a> eintragen.</p>')
    return "".join(teile)


def nebenerwerb_seite(k: dict, db) -> str:
    import nebenerwerb as ne
    faelle = ne.rechnen(k)
    teile = []
    if faelle:
        zeilen = [[f"<b>{escape(f.person)}</b> " + _weg_knopf("nebenerwerb", f.nr, "Eintrag löschen?"),
                   "Nebenerwerb" if f.art == "neben" else "ganz selbständig", chf(f.gewinn), chf(f.ahv), chf(f.steuern),
                   f"<b>{chf(f.netto)}</b>", chf(f.dreia_max) if f.dreia_max else "–",
                   chf(f.dreia_ersparnis) if f.dreia_ersparnis else "–"] for f in faelle]
        teile.append(karte("Was vom Gewinn bleibt", tabelle(
            ["Person", "Art", "Gewinn", "AHV/IV/EO", "Steuern", "bleibt", "3a zusätzlich", "Steuern gespart mit 3a"],
            zeilen, zahlen_ab=2, responsiv=False)
            + hinweisliste(list(dict.fromkeys(h for f in faelle for h in f.hinweise)))))
    form = _liste_form("nebenerwerb", [
        f'<label>Person<select name="person">{_person_wahl(k)}</select></label>',
        '<label>Gewinn pro Jahr (nach Aufwand)<input name="gewinn" inputmode="numeric" required></label>',
        '<label>Art<select name="art"><option value="neben">neben der Anstellung</option>'
        '<option value="haupt">ganz selbständig (ohne PK)</option></select></label>'], "Rechnen")
    teile.append(karte("Szenario erfassen", form, zu=bool(faelle)))
    teile.append('<p class="leise">AHV-Beiträge 2026 (10 %, sinkende Skala ab CHF 10\'100 linear angenähert), Steuern '
                 'mit eurem Tarif. Vereinfacht – die Ausgleichskasse rechnet mit dem Gewinn laut Steuerveranlagung.</p>')
    return "".join(teile)


def auszeit_seite(k: dict, db) -> str:
    import auszeit as az
    faelle = az.rechnen(k, db)
    teile = []
    for f in faelle:
        kpis = (f'<div class="kpis">{kpi(chf(f.total), "kostet unter dem Strich")}'
                f'{kpi(chf(f.netto_ausfall), "Lohnausfall netto")}{kpi(chf(f.steuern_gespart), "Steuern gespart")}'
                f'{kpi(chf(f.pk_rente_weniger), "PK-Rente pro Jahr weniger" if not f.pk_selbst else "PK weitergeführt")}</div>')
        zeilen = [["Lohnausfall brutto", chf(f.brutto_ausfall)], ["Lohnausfall netto", chf(f.netto_ausfall)],
                  ["Steuern gespart (Folgejahr)", "−" + chf(f.steuern_gespart)], ["Kosten (Weiterbildung, Reise …)", chf(f.kosten)],
                  ["PK selbst weitergeführt", chf(f.pk_selbst) if f.pk_selbst else "–"],
                  ["<b>Total</b>", f"<b>{chf(f.total)}</b>"],
                  ["Entgangene PK-Altersgutschriften", chf(f.pk_gutschriften)],
                  ["Frei verfügbares Vermögen heute", chf(f.frei)]]
        titel = (f"Auszeit {f.person}: {f.monate} Monate ab {f.beginn:%m.%Y}"
                 + (f" ({f.lohn_prozent:g} % Lohn)" if f.lohn_prozent else " (unbezahlt)"))
        teile.append(karte(titel, kpis + tabelle(["", "CHF"], zeilen, zahlen_ab=1) + hinweisliste(f.hinweise)
                           + _weg_knopf("auszeit", f.nr, "Auszeit löschen?")))
    form = _liste_form("auszeit", [
        f'<label>Person<select name="person">{_person_wahl(k)}</select></label>',
        f'<label>Beginn<input name="beginn" type="month" required value="{date.today().year + 1}-01"></label>',
        '<label>Monate<input name="monate" inputmode="numeric" value="3" required></label>',
        '<label>Lohn während der Auszeit in %<input name="lohn" inputmode="numeric" value="0"></label>',
        '<label>Kosten (einmalig)<input name="kosten" inputmode="numeric"></label>',
        '<label>PK selbst weiterführen<select name="pk_weiter"><option value="nein">nein</option>'
        '<option value="ja">ja</option></select></label>'], "Rechnen")
    teile.append(karte("Auszeit planen", form, zu=bool(faelle)))
    teile.append('<p class="leise">Vereinfacht: Sozialabzüge 13 %, PK-Lücke mit Zins und Umwandlungssatz bis zur '
                 'Pensionierung, Steuern mit eurem Tarif. Details mit Arbeitgeber, PK und Ausgleichskasse klären.</p>')
    return "".join(teile)


def nachhaltigkeit_karte(k: dict, db) -> str:
    import wertschriften as ws
    u = ws.uebersicht(k, db)
    if not u or not u.positionen:
        return ""
    n = ws.nachhaltigkeit(k, u)
    zeilen = []
    for p, ja, quelle in n["positionen"]:
        schl = escape(p.isin or p.name)
        wahl = "".join(f'<option value="{w}"{" selected" if s_ else ""}>{t}</option>' for w, t, s_ in (
            ("auto", "automatisch", quelle != "eigene Einstufung"), ("ja", "nachhaltig", quelle == "eigene Einstufung" and ja),
            ("nein", "nicht nachhaltig", quelle == "eigene Einstufung" and ja is False)))
        zeilen.append([escape(p.name), chf(p.wert),
                       '<span class="gut">ja</span>' if ja else '<span class="leise">unbekannt</span>' if ja is None else "nein",
                       escape(quelle) or "–", f'<select name="esg_{schl}" aria-label="Einstufung {escape(p.name)}">{wahl}</select>'])
    kpis = (f'<div class="kpis">{kpi(f"{n["anteil"]:.0f} %", "nachhaltig ausgerichtet")}'
            f'{kpi(str(n["unbekannt"]), "Positionen ohne Angabe")}</div>')
    return karte("Nachhaltigkeit", kpis + '<form method="post" action="vermoegen/wertschriften/esg">'
                 + tabelle(["Titel", "Wert", "nachhaltig", "Quelle", "Einstufung"], zeilen, zahlen_ab=1, responsiv=True)
                 + '<div class="zeile"><button class="zweit">Einstufung speichern</button></div></form>'
                 + '<p class="leise">Automatisch aus dem Fondsnamen (ESG, SRI, Sustainable, Climate, Paris-aligned …) – '
                   'eine Selbstdeklaration des Anbieters, kein Gütesiegel. Genauer: Factsheet bzw. Nachhaltigkeitsbericht '
                   'des Fonds; die eigene Einstufung geht vor.</p>', zu=True, kurz=f'{n["anteil"]:.0f} % nachhaltig')


def checklisten(k: dict, db) -> str:
    """Monats-Check und Jahresabschluss: geführt, mit Status aus den Daten."""
    import checklisten as cl
    tag = date.today()
    m = cl.monat(k, db, tag)
    j = cl.jahr(k, db, tag)
    kurz_ = ("Monats-Check erledigt." if not m.offen else
             f"Monats-Check: noch {len(m.offen)} von {len(m.punkte)} Punkten offen.")
    return (f'<p class="kurz">{escape(kurz_)}</p>'
            + karte(m.titel, '<p>Einmal im Monat, rund 10 Minuten: Auszüge importieren, Saldi und erkannte Werte '
                    "bestätigen, Fälliges erledigen. Punkte mit Status aus den Daten haken sich selbst ab.</p>"
                    + _checkliste_html(m))
            + f'<div id="jahr">' + karte(j.titel, "<p>Für die Steuererklärung und einen sauberen Jahresstand – von "
                                         "Januar bis März.</p>" + _checkliste_html(j), zu=not 1 <= tag.month <= 4,
                                         kurz=f"{len(j.punkte) - len(j.offen)} von {len(j.punkte)} erledigt")
            + "</div>")


def heute(k: dict, db) -> str:
    """Startseite: was jetzt zählt – fällige Aufgaben, Bereiche zum Handeln, vier Kennzahlen."""
    import erinnerungen as er
    tag = date.today()
    try:
        ampeln = am.bewerten(k, db)
    except Exception:  # noqa: BLE001
        ampeln = []
    handeln = sorted((a for a in ampeln if a.status in (am.ROT, am.GELB)), key=lambda a: -am.RANG[a.status])
    rot = [a for a in handeln if a.status == am.ROT]
    try:
        aufgaben = [e for e in er.alle(k, db, tag) if e.tage(tag) <= 30]
    except Exception:  # noqa: BLE001
        aufgaben = []
    dringend = [e for e in aufgaben if e.tage(tag) <= 7]

    # Kurz: ein Satz
    teile = []
    if dringend:
        teile.append(f"{len(dringend)} Aufgabe{'' if len(dringend) == 1 else 'n'} diese Woche")
    if rot:
        teile.append(f"{len(rot)} Bereich{'' if len(rot) == 1 else 'e'} zum Handeln")
    if teile:
        kurz = " und ".join(teile) + " – alles andere kann warten."
    elif aufgaben or handeln:
        kurz = "Nichts Dringendes. " + (f"{len(aufgaben)} Aufgabe{'' if len(aufgaben) == 1 else 'n'} im nächsten Monat"
                                         if aufgaben else f"{len(handeln)} Bereich{'' if len(handeln) == 1 else 'e'} zum Prüfen") + "."
    else:
        kurz = "Alles im grünen Bereich – heute gibt es nichts zu tun."
    html = [f'<p class="kurz">{escape(kurz)}</p>']

    # Kennzahlen
    kpis = []
    try:
        nv = vm.nettovermoegen(db)
        verl = vm.verlauf(db)
        vor = next((w for d, w in reversed(verl) if str(d)[:10] <= (tag - timedelta(days=30)).isoformat()), None)
        plausibel = vor and abs(nv["total"] - vor) <= 0.2 * max(abs(nv["total"]), 1)   # sonst fehlten damals Saldi
        diff = (f" ({'+' if nv['total'] - vor >= 0 else '−'}{chf(abs(nv['total'] - vor))} in 30 Tagen)"
                if plausibel else "")
        kpis.append(kpi(chf(nv["total"]), "Nettovermögen" + diff))
        bank = sum(x["wert"] for x in vm.konten(db) if x["art"] == "bank" and not x.get("aufgeloest"))
        kpis.append(kpi(chf(bank), "auf den Bankkonten"))
    except Exception:  # noqa: BLE001
        pass
    try:
        import steuerzahlung as sz_
        posten = sz_.auswerten(k, db, tag)
        offen = [p for p in posten if p.offen > 0]
        naechst = min(offen, key=lambda p: p.faellig, default=None)
        kpis.append(kpi(chf(sz_.offen_total(posten)), "Steuern offen" + (f" · nächste {naechst.faellig:%d.%m.%Y}"
                                                                         if naechst else ""),
                        "", am.ROT if any(p.faellig < tag and p.quelle != "definitiv" for p in offen) else ""))
    except Exception:  # noqa: BLE001
        pass
    try:
        l_ = vs.pensionsluecke(k, vm.nettovermoegen(db)["frei"], tag.year)
        kpis.append(kpi(chf(-l_.luecke / 12) if l_.luecke else "keine", f"Pensionslücke pro Monat ab {l_.jahr}",
                        "schlecht" if l_.luecke else "gut", am.luecke_status(l_.luecke, l_.bedarf)))
    except Exception:  # noqa: BLE001
        pass
    if kpis:
        html.append(f'<div class="kpis">{"".join(kpis)}</div>')

    # Aufgaben
    if aufgaben:
        zeilen = []
        for e in aufgaben[:5]:
            t = e.tage(tag)
            wann = "überfällig" if t < 0 else "heute" if t == 0 else f"in {t} Tagen"
            link = f' <a href="{e.seite}">öffnen</a>' if e.seite else ""
            zeilen.append(
                f'<li class="erinnerung">{licht(er.status(e, tag), wann)}<div><b>{escape(e.titel)}</b>'
                f'<span class="leise"> · {wann}</span><br>{kurztext(e.text)}{link}</div>'
                f'<form method="post" action="erinnerungen/erledigt" data-status="Wird gespeichert …">'
                f'<input type="hidden" name="schluessel" value="{escape(e.schluessel)}"><button class="zweit klein">'
                'erledigt</button></form></li>')
        mehr = (f'<p class="leise">{len(aufgaben) - 5} weitere im nächsten Monat – <a href="#t-bereiche">alle anzeigen</a>.</p>'
                if len(aufgaben) > 5 else "")
        html.append(karte("Zu tun in den nächsten 30 Tagen", f'<ul class="hinweise ohne">{"".join(zeilen)}</ul>' + mehr))
    # Bereiche
    if handeln:
        kacheln = "".join(
            f'<a class="ampel-kachel {a.status}" href="{a.seite}">{licht(a.status)}<div><b>{escape(a.bereich)}</b>'
            f'<span>{escape(a.text)}</span></div></a>' for a in handeln[:5])
        gruen = sum(1 for a in ampeln if a.status == am.GRUEN)
        html.append(karte("Wo es hakt", f'<div class="ampeln">{kacheln}</div>'
                          + (f'<p class="leise">{len(handeln) - 5} weitere – ' if len(handeln) > 5 else '<p class="leise">')
                          + f'{gruen} Bereiche in Ordnung. <a href="#t-bereiche">Alle Bereiche</a>.</p>'))
    # Warnungen der App (Saldi alt, Import-Ordner, Protokoll)
    try:
        chips = re.findall(r'<(?:span|a) class="chip warn"[^>]*>.*?</(?:span|a)>', statuszeile(k, db))
        if chips:
            html.append(f'<div class="status-zeile">{"".join(chips)}</div>')
    except Exception:  # noqa: BLE001
        pass
    # früher eigene Seite «Übersicht»: alle Ampeln und Erinnerungen, Kennzahlen, Hinweise, Verläufe
    try:
        html.append(karte("Alle Bereiche", ampel_karte(k, db)) + erinnerungen_karte(k, db))
    except Exception:  # noqa: BLE001
        pass
    try:
        html.append(uebersicht(k, db, teil=True))
    except Exception:  # noqa: BLE001
        pass
    return "".join(html)


def uebersicht(k: dict, db, teil: bool = False) -> str:
    """Kennzahlen, Hinweise und Verläufe – heute als Teil «Kennzahlen & Hinweise» der Startseite (`teil`)."""
    jetzt = date.today().year
    nv = vm.nettovermoegen(db)
    luecke = vs.pensionsluecke(k, nv["frei"], jetzt)
    steuer = st.steuern_heute(k)
    pks = [vs.pk(p, k) for p in k["personen"]]
    drei = [vs.saeule3a(p, k, jetzt) for p in k["personen"]]
    kap = st.kapitalbezug_varianten(k, pks, drei)

    # Steuerpotenzial: 3a ausschöpfen + nächster Einkauf (höchstens Potenzial, max. 20'000 als Beispiel)
    kz = k["kennzahlen"]
    offen_3a = sum(max(0.0, kz["saeule3a_max"] - float(p["saeule3a"].get("beitrag_jahr", 0)))
                   for p in k["personen"] if float(p.get("lohn_brutto", 0)) > 0)
    pot_3a = sum(st.ersparnis_abzug(k, max(0.0, kz["saeule3a_max"] - float(p["saeule3a"].get("beitrag_jahr", 0))),
                                    p["name"])["total"]
                 for p in k["personen"] if float(p.get("lohn_brutto", 0)) > 0) if offen_3a else 0

    hinweise = []
    try:
        import herkunft
        beispiel = [p_ for p_, i_ in herkunft.alle(db, k).items() if i_.status == "beispiel"]
        if beispiel:
            hinweise.append(f"{len(beispiel)} Wert(e) sind noch Beispielwerte der Vorlage (z. B. "
                            f"{_gruppe_name(k, beispiel[0])}{_feld_titel(k, beispiel[0])}) – die Zahlen, die sie "
                            "brauchen, stimmen so nicht. Unter Einstellungen → Datenqualität eintragen.")
    except Exception:  # noqa: BLE001
        pass
    for e in pks:
        hinweise += e.warnungen
    for d in drei:
        hinweise += d.hinweise
    if kap["ersparnis"] > 1000:
        hinweise.append(f"Gestaffelter Kapitalbezug spart rund CHF {chf(kap['ersparnis'])} Steuern (siehe «Steuern»).")
    if k["wohnen"].get("aktiv"):
        hinweise += wo.tragbarkeit(k, jetzt)["pruefungen"]
    for t in vi.kuendigungstermine(vi.alle(db), date.today()):
        if (t.kuendigen_bis - date.today()).days <= 45:
            hinweise.append(f"Kündigungsfrist {t.vertrag['versicherer'] or vi.SPARTEN[t.vertrag['sparte']]}: "
                            f"bis {t.kuendigen_bis.strftime('%d.%m.%Y')} (siehe «Versicherungen»).")
    hinweise += [f"{thema}: {text}" for status, thema, text in vi.deckungscheck(k, vi.alle(db))
                 if status == "fehlt" and vi.alle(db)]
    if luecke.luecke > 0:
        hinweise.append(f"Pensionslücke von CHF {chf(luecke.luecke)} pro Jahr ab {luecke.jahr}.")
    import zuzug as zz
    hinweise += zz.hinweise(k)
    try:
        import sichtung
        sb = sichtung.letzte(db)
        if sb and sb.ausloeser.startswith("Update") and (sb.geaendert or sb.neu) and \
                (date.today() - date.fromisoformat(sb.zeit[:10])).days <= 14:
            hinweise.append(f"Nach dem {sb.ausloeser} wurden {len(sb.geaendert)} Dokument(e) mit neuen Werten gelesen"
                            + (f" und {len(sb.neu)} neu angelegt" if sb.neu else "")
                            + " – Details unter Einstellungen → Dokumente neu sichten.")
    except Exception:  # noqa: BLE001
        pass

    letzter_saldo = db.execute("SELECT MAX(datum) FROM saldi").fetchone()[0]
    pfade_rente = [f"personen.{i}.{f}" for i in range(len(k["personen"]))
                   for f in ("geburtsdatum", "pensionierung_alter", "lohn_brutto", "pk.altersguthaben", "pk.sparbeitrag_jahr",
                             "pk.umwandlungssatz", "pk.kapitalbezug_anteil", "ahv.beitragsjahre_bisher",
                             "ahv.rente_monat_ausweis", "saeule3a.guthaben")]
    pfade_rente += ["haushalt.bedarf_ruhestand", "annahmen.teuerung", "haushalt.entnahme_jahre", "haushalt.entnahme_rendite"]
    w_rente = woher(k, db, f"AHV CHF {chf(luecke.ahv)}"
                    f" + PK-Rente CHF {chf(luecke.pk_rente)} + Kapitalverzehr CHF {chf(luecke.kapitalverzehr)} "
                    f"(Kapital nach Steuern über die Entnahmejahre) – in heutigen Franken. Lücke = Bedarf CHF "
                    f"{chf(luecke.bedarf)} − Einkommen. Ersatzquote = Einkommen ÷ heutiger Bruttolohn.", pfade_rente)
    pfade_steuer = [p_ for p_, _ in felder_steuern(k) if p_.rsplit(".", 1)[-1] in (
        "steuerbar_kanton", "steuerbar_bund", "staatssteuer", "gemeindesteuer", "grenzsteuersatz_kanton",
        "steuerbar_vermoegen", "vermoegenssteuer")]
    kpis = "".join([
        kpi(chf(nv["total"]), "Nettovermögen (CHF)", woher_=woher(
            k, db, "Summe aller Konten unter Vermögen (Bank, Wertschriften, 3a, 3b, Immobilie, Fahrzeug, Kindersparen) "
                   "minus Hypothek und Kredite, jeweils mit dem letzten erfassten Saldo"
                   + (f" (neuester Saldo vom {date.fromisoformat(letzter_saldo[:10]):%d.%m.%Y})." if letzter_saldo else "."))),
        kpi(chf(luecke.einkommen), f"Einkommen im Ruhestand ab {luecke.jahr} (CHF/Jahr)", woher_=w_rente),
        kpi(chf(-luecke.luecke) if luecke.luecke else "keine", "Pensionslücke (CHF/Jahr)",
            "schlecht" if luecke.luecke else "gut", am.luecke_status(luecke.luecke, luecke.bedarf), woher_=w_rente),
        kpi(f"{luecke.ersatzquote:.0f} %", "Ersatzquote zum heutigen Lohn", "", am.schwelle(luecke.ersatzquote, 70, 60)),
        kpi(chf(steuer["total_inkl"]), f"Steuern pro Jahr · Grenzsatz {steuer['grenz_total']:.0f} %", woher_=woher(
            k, db, "Bundessteuer nach Tarif auf dem steuerbaren Einkommen Bund; Staats- und Gemeindesteuer laut "
                   "Einstellungen (Rechnung bzw. Steuererklärung), sonst geschätzt; dazu Vermögenssteuer.", pfade_steuer)),
        kpi(chf(pot_3a), "Mögliche Ersparnis 3a (CHF/Jahr)", "gut" if pot_3a else "", woher_=woher(
            k, db, "Steuerersparnis, wenn jede erwerbstätige Person das 3a-Maximum einzahlt (Grenzsteuersatz).",
            [f"personen.{i}.saeule3a.beitrag_jahr" for i in range(len(k["personen"]))]
            + [p_ for p_ in pfade_steuer if not p_.endswith(("vermoegen", "vermoegenssteuer"))])),
    ])
    verl = vm.verlauf(db)
    kopf = "" if teil else statuszeile(k, db) + ampel_karte(k, db) + erinnerungen_karte(k, db)
    return kopf + karte("Kennzahlen", f'<div class="kpis">{kpis}</div>') + '<div class="raster">' + karte("Hinweise", hinweisliste(hinweise)) + karte(
        "Nettovermögen", dg.linie({"Nettovermögen": verl}, "Nettovermögen")
        + '<p class="leise">Saldi unter «Vermögen» erfassen oder als CSV importieren.</p>') + "</div>" + karte(
        "Ruhestand: Einkommen und Bedarf", _luecke_diagramm(luecke))


def _luecke_diagramm(l: vs.Luecke) -> str:
    if l.teuerung and l.verlauf:
        sp = l.verlauf[min(l.spaeter_jahre, len(l.verlauf) - 1)]
        serien = {"AHV": [0, l.ahv + l.kinderrenten - l.pk_kinderrenten, sp[1]],
                  "Pensionskasse": [0, l.pk_rente + l.pk_kinderrenten, sp[2]],
                  "Kapitalverzehr": [0, l.kapitalverzehr, sp[3]]}
        if any(v[4] for v in l.verlauf):
            serien["Rente Ausland"] = [0, l.ausland, sp[4]]
        serien["Lohn"] = [l.lohn_heute, 0, 0]
        return dg.saeulen(["Heute (Lohn)", f"Ruhestand {l.jahr}", f"nach {l.spaeter_jahre} J. ({sp[0]})"], serien,
                          linie_bei=l.bedarf, linie_text=f"Bedarf {chf(l.bedarf)}")
    serien = {"AHV": [0, l.ahv + l.kinderrenten - l.pk_kinderrenten], "Pensionskasse": [0, l.pk_rente + l.pk_kinderrenten],
              "Kapitalverzehr": [0, l.kapitalverzehr]}
    if l.ausland:
        serien["Rente Ausland"] = [0, l.ausland]
    serien["Lohn"] = [l.lohn_heute, 0]
    return dg.saeulen(["Heute (Lohn)", f"Ruhestand {l.jahr}"], serien,
                      linie_bei=l.bedarf, linie_text=f"Bedarf {chf(l.bedarf)}")


# ---------------------------------------------------------------- Vorsorge

def zuzug_karte(k: dict) -> str:
    import zuzug as zz
    stati = zz.status(k)
    if not any(x.datum for x in stati):
        return ""
    zeilen = []
    for x in stati:
        if not x.datum:
            zeilen.append([escape(x.person), "–", "", "", "keine", "nein", ""])
            continue
        zeilen.append([escape(x.person), x.datum.strftime("%d.%m.%Y"), f"{x.jahre_ch:g}",
                       f"{x.ahv_moeglich} von 44" + (f" ({licht(am.GELB)}{x.ahv_luecke} fehlen)" if x.ahv_luecke else ""),
                       (f"{chf(x.einkauf_limit)}/Jahr bis {x.einkauf_bis:%m.%Y}" if x.einkauf_limit is not None else "keine"),
                       "ja" if x.quellensteuer else "nein", chf(x.rente_ausland) if x.rente_ausland else "–"])
    return karte("Zuzug in die Schweiz", tabelle(["Person", "Zuzug", "Jahre in CH", "AHV-Jahre bis 65", "PK-Einkaufsgrenze",
                                                   "Quellensteuer", "Rente Ausland/Jahr"], zeilen)
                 + hinweisliste(zz.hinweise(k))
                 + '<p class="leise">Angaben unter Einstellungen bei der Person. AHV-Beitragsjahre ohne IK-Auszug ab Zuzug '
                   'geschätzt; Erziehungsgutschriften und 3a-Nachzahlungen nur für Jahre in der Schweiz.</p>')


def vorsorge(k: dict, db) -> str:
    jetzt = date.today().year
    kz = k["kennzahlen"]
    ahv = vs.ahv(k, jetzt)
    pks = [vs.pk(p, k) for p in k["personen"]]
    drei = [vs.saeule3a(p, k, jetzt) for p in k["personen"]]
    luecke = vs.pensionsluecke(k, vm.nettovermoegen(db)["frei"], jetzt)

    zeilen_ahv = [[escape(r.name), r.alter, r.beitragsjahre, r.erziehungsjahre, chf(r.einkommen),
                   chf(r.rente_monat) + ('<br><small class="leise">laut Vorausberechnung</small>'
                                         if r.quelle == "Vorausberechnung" else ""),
                   chf(r.rente_monat_plafoniert), chf(r.rente_jahr)] for r in ahv]
    monate = 13 if kz.get("ahv_13_rente") else 12
    ahv_html = tabelle(["Person", "Alter", "Beitragsjahre", "Erz.-Jahre", "Ø Einkommen", "Rente/Mt.",
                        "plafoniert", f"pro Jahr (×{monate})"], zeilen_ahv) + (
        f'<p class="leise">Rentenskala 44, Einkommenssplitting und Erziehungsgutschriften vereinfacht. '
        f'Plafond Ehepaar: CHF {chf(kz["ahv_max"] * kz["ahv_plafond_ehepaar"] / 100)}/Monat. '
        f'Den genauen Wert liefert die Rentenvorausberechnung der Ausgleichskasse (kostenlos) – unter '
        f'<a href="einstellungen">Einstellungen</a> als «AHV-Altersrente/Monat laut Vorausberechnung» eintragen '
        f'oder das PDF unter Dokumente hochladen; dann rechnet die App damit statt mit der Schätzung.</p>')

    zeilen_pk = []
    for p, e in zip(k["personen"], pks):
        zeilen_pk.append([escape(e.name), vs.pensionsjahr(p), chf(e.guthaben_pensionierung), chf(e.einkaeufe),
                          chf(e.kapital), chf(e.rente_jahr)])
    pk_html = tabelle(["Person", "Pension", "Altersguthaben", "Einkäufe", "Kapital", "Rente/Jahr"], zeilen_pk)
    pk_html += dg.linie({e.name: e.verlauf for e in pks}, "Altersguthaben")

    zeilen_3a = [[escape(d.name), chf(d.beitrag), chf(d.kapital)] for d in drei]
    teile = [st.ersparnis_abzug(k, d.beitrag, p["name"]) for p, d in zip(k["personen"], drei)]
    if st.einheiten(k)[0].verheiratet:
        teile = [st.ersparnis_abzug(k, sum(d.beitrag for d in drei))]
    ersparnis = {x: sum(t[x] for t in teile) for x in ("bund", "kanton", "total")}
    drei_html = tabelle(["Person", "Beitrag/Jahr", "Kapital bei Pensionierung"], zeilen_3a) + (
        f'<p>Steuerersparnis der heutigen 3a-Beiträge: <b>CHF {chf(ersparnis["total"])}</b> pro Jahr '
        f'(Bund {chf(ersparnis["bund"])}, Kanton/Gemeinde {chf(ersparnis["kanton"])}).</p>')

    lk = luecke
    luecke_html = tabelle(["Position", f"CHF/Jahr ab {lk.jahr}"], [
        ["AHV" + (" (plafoniert)" if st.einheiten(k)[0].verheiratet and len(k["personen"]) > 1 else ""), chf(lk.ahv)],
        ["Pensionskassen-Renten", chf(lk.pk_rente)],
        *([["Renten aus dem Ausland", chf(lk.ausland)]] if lk.ausland else []),
        *([["AHV-Kinderrenten (Kinder bis 18 bzw. in Ausbildung)", chf(lk.kinderrenten - lk.pk_kinderrenten)]]
          if lk.kinderrenten - lk.pk_kinderrenten else []),
        *([["PK-Pensionierten-Kinderrenten" + ("" if all(float(p["pk"].get("kinderrente_ausweis") or 0) > 0
                                                         for p in k["personen"]) else
                                                " (ohne Ausweiswert geschätzt: 20 % der Altersrente)"),
            chf(lk.pk_kinderrenten)]] if lk.pk_kinderrenten else []),
        [f"Kapitalverzehr ({k['haushalt']['entnahme_jahre']} Jahre, {k['haushalt']['entnahme_rendite']} %"
         + (f", real {float(k['haushalt']['entnahme_rendite']) - lk.teuerung:g} %" if lk.teuerung else "") + ") "
         f"aus CHF {chf(lk.kapital_netto)} netto", chf(lk.kapitalverzehr)],
        ["<b>Einkommen total</b>", f"<b>{chf(lk.einkommen)}</b>"],
        ["Bedarf", chf(lk.bedarf)],
        [licht(am.luecke_status(lk.luecke, lk.bedarf)) + "<b>Lücke</b>", f'<b class="{"schlecht" if lk.luecke else "gut"}">{chf(lk.luecke)}</b>'],
    ] + ([
        [f"Lücke im Durchschnitt über {k['haushalt']['entnahme_jahre']} Jahre", chf(lk.luecke_mittel)],
        [f"Lücke nach {lk.spaeter_jahre} Jahren ({lk.jahr + lk.spaeter_jahre})", chf(lk.luecke_spaeter)],
    ] if lk.teuerung else [])) + f'<p class="leise">Kapital nach Kapitalbezugssteuer von CHF {chf(lk.kapitalsteuer)} (gestaffelt), inkl. freiem Vermögen.</p>'
    if lk.teuerung:
        luecke_html += (f'<p class="leise">Alle Beträge in heutigen Franken bei {lk.teuerung:g} % Teuerung: die nominalen '
                        f'Prognosen (Vorsorgeausweis, 3a) sind bis {lk.jahr} auf {lk.kaufkraft * 100:.0f} % abgezinst '
                        f'(PK-Rente nominal CHF {chf(lk.pk_rente_nominal)}). PK-Renten sind meist nicht der Teuerung '
                        'angepasst und verlieren im Ruhestand jedes Jahr Kaufkraft; die AHV folgt dem Mischindex. '
                        'Einstellbar unter <code>annahmen.teuerung</code>.</p>')

    return (karte("Pensionslücke", _luecke_diagramm(lk) + luecke_html)
            + zuzug_karte(k)
            + karte("1. Säule – AHV", ahv_html)
            + karte("2. Säule – Pensionskasse", pk_html)
            + karte("Säule 3a", drei_html + dg.linie({d.name: d.verlauf for d in drei}, "3a"))
            + vorsorge_dokumente_karte(k, db))


# ---------------------------------------------------------------- Steuern

def steuern(k: dict, db) -> str:
    jetzt = date.today().year
    s = st.steuern_heute(k)
    kz = k["kennzahlen"]
    heute = "".join([
        kpi(chf(s["bund"]), "Direkte Bundessteuer"),
        kpi(chf(s["kanton"]), "Staats- und Gemeindesteuer"),
        kpi(chf(s["total"]), f"Einkommenssteuern · effektiv {s['effektiv']:.1f} %"),
        kpi(f"{s['grenz_total']:.1f} %", f"Grenzsteuersatz (Bund {s['grenz_bund']:.1f} %)"),
        kpi(chf(s["vermoegen"]), "Vermögenssteuer", "", am.GRAU if not s["vermoegen"] else ""),
        kpi(chf(s["total_inkl"]), "Steuern total pro Jahr"),
    ])
    einheiten_html = ""
    if len(s["einheiten"]) > 1:
        einheiten_html = karte("Pro Steuererklärung", tabelle(
            ["Steuerpflichtig", "Bund", "Kanton/Gemeinde", "Vermögen", "Total", "Grenzsatz", "effektiv"],
            [[escape(e["name"]), chf(e["bund"]), chf(e["kanton"]), chf(e["vermoegen"]), chf(e["total"] + e["vermoegen"]),
              f'{e["grenz_total"]:.1f} %', f'{e["effektiv"]:.1f} %'] for e in s["einheiten"]]))
    # Abzüge simulieren
    zeilen = []
    for p in k["personen"]:
        pot = float(p["pk"].get("einkauf_potenzial", 0) or 0)
        for betrag in sorted({10000, 20000, round(pot)} - {0}):
            if betrag <= pot:
                e = st.ersparnis_abzug(k, betrag, p["name"])
                zeilen.append([f"PK-Einkauf {escape(p['name'])}", chf(betrag), chf(e["total"]),
                               f"{e['total'] / betrag * 100:.0f} %"])
    for i, p in enumerate(k["personen"]):
        e3 = st.ersparnis_abzug(k, kz["saeule3a_max"], p["name"])
        zeilen.insert(i, [f"3a-Maximalbeitrag {escape(p['name'])}", chf(kz["saeule3a_max"]), chf(e3["total"]),
                          f"{e3['total'] / kz['saeule3a_max'] * 100:.0f} %"])
    abzuege = tabelle(["Massnahme", "Abzug", "Ersparnis", "in % des Abzugs"], zeilen) + (
        '<p><a href="szenarien">→ Optimalen PK-Einkauf über mehrere Jahre berechnen</a></p>' +
        '<p class="leise">PK-Einkäufe auf mehrere Jahre verteilen glättet die Progression. '
        'In den 3 Jahren vor einem Kapitalbezug sind Einkäufe steuerlich heikel.</p>')

    pks = [vs.pk(p, k) for p in k["personen"]]
    drei = [vs.saeule3a(p, k, jetzt) for p in k["personen"]]
    kap = st.kapitalbezug_varianten(k, pks, drei)

    def plan(v):
        mehrere = len(st.einheiten(k)) > 1
        z = [[j] + ([escape(n)] if mehrere else []) + [chf(b), chf(t["bund"]), chf(t["kanton"]), chf(t["total"])]
             for j, n, b, t in v["zeilen"]]
        z.append(["<b>Total</b>"] + ([""] if mehrere else []) + ["", "", "", f"<b>{chf(v['steuer_total'])}</b>"])
        return tabelle(["Jahr"] + (["Person"] if mehrere else []) + ["Bezug", "Bund", "Kanton", "Steuer"], z,
                       zahlen_ab=2 if mehrere else 1)

    kap_html = (f'<p>Ersparnis durch Staffelung: <b class="gut">CHF {chf(kap["ersparnis"])}</b></p>'
                '<div class="raster"><div><h2>Alles im Pensionsjahr</h2>' + plan(kap["alles_auf_einmal"])
                + '</div><div><h2>3a-Konten gestaffelt</h2>' + plan(kap["gestaffelt"]) + "</div></div>"
                '<p class="leise">Bund: ein Fünftel des ordentlichen Tarifs. Kanton: effektiver Satz aus der Tabelle '
                'unter Einstellungen (Schätzung – mit dem kantonalen Rechner prüfen). Ehepaare werden pro Jahr addiert, '
                'Konkubinatspaare getrennt besteuert.</p>')
    return heute.join(['<div class="kpis">', '</div>']) + einheiten_html + fristen_karte(k) + steuerdokumente_karten(k, db) + steuerauszug_karte(k, db) + karte("Abzüge simulieren", abzuege) + karte(
        "Kapitalbezug PK und 3a", kap_html)


# ---------------------------------------------------------------- Wohnen

def liegenschaft_steuer_html(k: dict, e: dict) -> tuple[str, str]:
    """Steuerwerte der Liegenschaft heute und nach dem Wegfall des Eigenmietwerts (gemischte Nutzung, Anteile)."""
    gemischt = e["vermietet"] > 0 or e["mieteinnahmen"]
    bund_anders = e["eigenmietwert_bund"] != e["eigenmietwert"] or e["pauschal_bund"] != e["pauschal"]
    p = "&nbsp;%"
    z = []
    if e["vermietet"] or e["unternutzung"]:
        z.append(["Eigenmietwert ganze Liegenschaft", chf(e["emw_voll"]), chf(e["emw_bund_voll"]), ""])
    if e["vermietet"]:
        z.append([f"× selbst bewohnt {e['selbst']:g}{p}", "", "", ""])
    if e["unternutzung"]:
        z.append([f"− Unternutzung {e['unternutzung']:g}{p}", chf(-e["unternutzung_betrag"]),
                  chf(-round(e["unternutzung_betrag"] * e["emw_bund_voll"] / e["emw_voll"])) if e["emw_voll"] else "", ""])
    z.append(["Eigenmietwert steuerbar", chf(e["eigenmietwert"]), chf(e["eigenmietwert_bund"]), "–"])
    if e["mieteinnahmen"]:
        z.append([f"+ Mieteinnahmen ({e['vermietet']:g}{p} vermietet)", chf(e["mieteinnahmen"]), chf(e["mieteinnahmen"]),
                  chf(e["mieteinnahmen"])])
    zq = f" ({e['zins_quote']:g}{p} abziehbar ab {e['ab']})" if gemischt else ""
    z.append([f"− Schuldzinsen{zq}", chf(-e["schuldzinsen"]), chf(-e["schuldzinsen"]),
              chf(-e["zinsen_nachher"]) if gemischt else "–"])
    z.append([f"− Unterhalt pauschal ({e['pauschal']:g}{p} / {e['pauschal_bund']:g}{p})", chf(-e["unterhalt"]),
              chf(-e["unterhalt_bund"]), chf(-e["unterhalt_nachher"]) if gemischt else "–"])
    z.append(["<b>Netto versteuert</b>", f"<b>{chf(e['netto_heute'])}</b>", f"<b>{chf(e['netto_bund'])}</b>",
              f"<b>{chf(e['netto_nachher'])}</b>"])
    z.append([f"Steuereffekt ab {e['ab']} (Grenzsätze)", "", "",
              f'<b class="{"schlecht" if e["steuereffekt"] > 0 else "gut"}">{chf(e["steuereffekt"], True)}</b>'])
    html = tabelle(["Position", "Staat", "Bund", f"Staat ab {e['ab']}"], z)
    if bund_anders:
        html += ('<p class="leise">Bund: Eigenmietwert ' + (f"= Staat × {e['emw_bund_voll'] / e['emw_voll']:.2g}"
                 if e["emw_voll"] else "") + f", Pauschale {e['pauschal_bund']:g} %.</p>")
    html += (f'<p class="leise">Ab {e["ab"]} entfallen Eigenmietwert, Schuldzins- und Unterhaltsabzug für selbst '
             'bewohntes Eigentum (Volksabstimmung vom 28.9.2025). Positiv = mehr Steuern.'
             + (" Vermieteter Teil: Mieteinnahmen bleiben steuerbar und Unterhalt abziehbar; Schuldzinsen nur noch im "
                "Verhältnis der vermieteten Liegenschaft zum Gesamtvermögen (vereinfacht mit Marktwert und Konten)."
                if gemischt else "") + "</p>")
    verheiratet = k["haushalt"].get("zivilstand", "verheiratet") == "verheiratet"
    je_person = ""
    if not verheiratet and len(k["personen"]) > 1:
        zeilen = []
        for p in k["personen"]:
            s = wo.liegenschaft_steuer(k, p.get("name"))
            zeilen.append([escape(p.get("name") or ""), f"{s['anteil']:g}&nbsp;%", chf(s["eigenmietwert"]),
                           chf(s["eigenmietwert_bund"]), chf(s["mieteinnahmen"]), chf(s["schuldzinsen"]),
                           f'{chf(s["unterhalt"])} / {chf(s["unterhalt_bund"])}'])
        je_person = karte("Liegenschaft: Deklaration je Person", zu=True, kurz="Miteigentum", inhalt=tabelle(
            ["Person", "Anteil", "Eigenmietwert Staat", "Eigenmietwert Bund", "Mieteinnahmen", "Schuldzinsen",
             "Unterhalt pauschal Staat / Bund"], zeilen)
            + '<p class="leise">Jede Person deklariert ihren Eigentumsanteil (Einstellungen → Person → «Anteil an der '
              'Liegenschaft»); Schuldzinsen nach Anteil an der Hypothek – bei solidarischer Haftung nach effektiver Zahlung.</p>')
    return html, je_person


def wohnen(k: dict, db) -> str:
    if not k["wohnen"].get("aktiv"):
        return karte("Wohneigentum", '<p>Unter «Einstellungen» → Wohnen aktivieren und Kaufpreis, '
                     'Eigenmittel und Zins erfassen.</p>')
    t = wo.tragbarkeit(k, date.today().year)
    aktiven = sum(x["wert"] for x in vm.konten(db) if x["wert"] > 0 and x["art"] != "immobilie")
    e = wo.eigenmietwert_wegfall(k, aktiven)
    kz = k["kennzahlen"]
    kl = "schlecht" if t["quote"] > kz["tragbarkeit_max"] else "gut"
    kpis = "".join([
        kpi(f"{t['quote']:.1f} %", f"Tragbarkeit (max. {kz['tragbarkeit_max']:.0f} %)", kl,
            am.tragbarkeit_status(t["quote"], kz["tragbarkeit_max"])),
        kpi(f"{t['belehnung']:.0f} %", f"Belehnung (max. {kz['belehnung_max']} %)",
            "schlecht" if t["belehnung"] > kz["belehnung_max"] else "gut",
            am.schwelle(t["belehnung"], kz["zweite_hypothek_ab"], kz["belehnung_max"], hoeher_besser=False)),
        kpi(chf(t["effektiv_monat"]), "Effektive Kosten pro Monat"),
        kpi(chf(t["max_preis"]), "Maximal tragbarer Kaufpreis"),
    ])
    trag = tabelle(["Position", "CHF/Jahr"], [
        [f"Hypothek CHF {chf(t['hypothek'])} × {kz['tragbarkeit_zins']} % (kalkulatorisch)",
         chf(t["hypothek"] * kz["tragbarkeit_zins"] / 100)],
        ["Unterhalt und Nebenkosten", chf(t["unterhalt"])],
        [f"Amortisation 2. Hypothek CHF {chf(t['zweite'])} in {t['amort_jahre']} Jahren", chf(t["amortisation"])],
        ["<b>Kalkulatorische Kosten</b>", f"<b>{chf(t['kalk_kosten'])}</b>"],
        ["Bruttoeinkommen Haushalt", chf(t["einkommen"])],
    ]) + hinweisliste(t["pruefungen"])
    emw, je_person = liegenschaft_steuer_html(k, e)
    a = br.amortisation(k, db)
    amort = karte("Amortisation bis zur Fälligkeit", _amortisation_html(a), True, "Liquidität und 3a/3b bis zur Fälligkeit") \
        if a else ""
    return '<div class="raster">' + karte("Tragbarkeit", f'<div class="kpis">{kpis}</div>' + trag) + karte(
        "Liegenschaft in der Steuererklärung", emw, True, "Eigenmietwert, Abzüge") + "</div>" + je_person + amort \
        + amortisation_vergleich_karte(k, db) \
        + amortisation_strategie_karte(k, db) \
        + zinsrisiko_karte(k, db) \
        + liegenschaft_karten(k, db)


def erklaerung(inhalt: str, titel: str = "Erklärung") -> str:
    """Aufklappbares «i» mit einer Erklärung (ohne Herkunft der Werte)."""
    return (f'<details class="woher"><summary title="{escape(titel)}" aria-label="{escape(titel)}">i</summary>'
            f'<div>{inhalt}</div></details>')


AMORTISATION_VARIANTEN = {
    "keine": ("Die Hypothek bleibt bis zur Pensionierung gleich hoch. Das Geld, das sonst in die Amortisation ginge, "
              "bleibt auf dem Konto bzw. angelegt und bringt Zins. Vergleichsbasis für alle anderen Varianten."),
    "ziel": ("Bei der nächsten Fälligkeit der Festhypothek wird der Betrag amortisiert, den du unter Einstellungen → "
             "Wohnen als Ziel gesetzt hast. Danach bleibt die Hypothek gleich."),
    "max": ("Bei der nächsten Fälligkeit wird so viel amortisiert, wie die Liquidität erlaubt, ohne die Notreserve "
            "anzutasten (höchstens das Maximum unter Einstellungen → Wohnen). Spart am meisten Zins, bindet aber am "
            "meisten Geld im Haus."),
    "laufend": ("Bei der Fälligkeit ein erster Betrag, danach jedes Jahr die Hälfte des Sparens. Das geht nur mit einer "
                "flexiblen Tranche (SARON bzw. variable Hypothek) – Festhypotheken lassen sich nur bei Fälligkeit "
                "ohne Vorfälligkeitsentschädigung amortisieren."),
    "alter": ("Indirekte Amortisation: statt die Hypothek zu senken, wird in die verpfändete Säule 3a/3b einbezahlt; "
              "die Hypothek bleibt hoch, die Schuldzinsen bleiben (bis zum Wegfall des Eigenmietwerts) voll abziehbar "
              "und die 3a-Beiträge sparen zusätzlich Steuern. Bei der Pensionierung wird das verpfändete Guthaben zur "
              "Amortisation verwendet. Direkt amortisiert wird nur, was nötig ist, damit die Hypothek im Alter "
              "tragbar bleibt."),
}


def amortisation_vergleich_karte(k: dict, db) -> str:
    """Direkte Amortisation bei Fälligkeit in Schritten, mit wählbarem Hypothekarzins und Anlageertrag."""
    import amortisation as ams
    try:
        v = ams.vergleich(k, db)
    except Exception as e:  # noqa: BLE001
        import logging
        logging.getLogger("finanz").warning("Amortisationsvergleich: %s", e)
        return ""
    if not v:
        return ""
    jahr = v.faellig.year
    beste = max((z for z in v.zeilen if not z.ueber_person), key=lambda z: z.vorteil, default=None)
    zeilen = []
    for z in v.zeilen:
        marke = ""
        if beste is not None and z is beste and z.vorteil > 0 and not v.praktisch_gleich:
            marke = ' <span class="chip gut">vorne</span>'
        if z.ueber_person:
            marke += f' <span class="chip">über Liquidität {escape(z.ueber_person)}</span>'
        vorteil = "–" if z is v.zeilen[0] else (f'<span class="{"gut" if z.vorteil >= 0 else "schlecht"}">'
                                                f'{"+" if z.vorteil >= 0 else "−"}{chf(abs(z.vorteil))}</span>')
        zeilen.append([f"<span>{chf(z.direkt)}{marke}</span>", chf(z.total), chf(z.rest), chf(z.zinsen),
                       chf(z.steuerersparnis), chf(z.netto_zinsen),
                       f'<span class="{"schlecht" if z.liquiditaet < v.reserve else ""}">{chf(z.liquiditaet)}</span>',
                       chf(z.ertrag), chf(z.ertrag_netto), vorteil, f"{z.belehnung:.0f} %"])
    form = (f'<form method="post" action="wohnen/amortisationsvergleich" class="vergleich-form"><div class="felder">'
            f'<label>Hypothekarzins %<input name="zins" inputmode="decimal" value="{v.zins:g}"></label>'
            f'<label>Anlageertrag %<input name="ertrag" inputmode="decimal" value="{v.ertrag:g}"></label></div>'
            '<div class="zeile"><button>Aktualisieren</button></div></form>')
    spalten = erklaerung(
        '<ul class="hinweise">'
        f"<li><b>direkt amortisiert:</b> aus der Liquidität bei der Fälligkeit {v.faellig:%d.%m.%Y}"
        + (" – im Konkubinat je Person die Hälfte." if v.personen else ".") + "</li>"
        f"<li><b>total mit 3a/3b:</b> plus die verpfändete Vorsorge, die bei der Fälligkeit aufgelöst wird (CHF "
        f"{chf(v.indirekt)} nach der Steuer beim Bezug).</li>"
        f"<li><b>Zinsen pro Jahr:</b> Resthypothek × {v.zins:g} % im ersten vollen Jahr danach ({jahr + 1}).</li>"
        f"<li><b>Steuerersparnis Zinsabzug:</b> Zinsen × Grenzsteuersatz {v.grenz:.0f} % im Jahr {jahr + 1} (nach "
        "geplanten PK-Einkäufen dieses Jahres; im Konkubinat Mittel beider Personen) × abziehbarer Anteil "
        f"{v.abzug * 100:.0f} %" + (" (nach dem Wegfall des Eigenmietwerts nur der vermietete Teil)." if v.abzug < 1 else ".")
        + "</li>"
        f"<li><b>Restliquidität:</b> freie Konten heute plus Sparen bis zur Fälligkeit, minus geplante PK-Einkäufe, minus "
        f"direkte Amortisation; rot unter der Notreserve (CHF {chf(v.reserve)}).</li>"
        f"<li><b>Ertrag {v.ertrag:g} %:</b> wenn die Restliquidität angelegt wird; <b>nach Steuern</b> mit ⅓ des Ertrags "
        "als steuerbarer Zins bzw. Dividende (Kursgewinne steuerfrei).</li>"
        "<li><b>gegenüber 0 direkt:</b> Netto-Zinskosten minus Ertrag nach Steuern, verglichen mit «keine direkte "
        "Amortisation» – positiv heisst: diese Höhe lässt euch pro Jahr mehr.</li>"
        "<li><b>Belehnung:</b> Resthypothek in % des Werts; über 66.7 % verlangt die Bank eine Amortisation.</li></ul>",
        "Was bedeuten die Spalten?")
    personen = ""
    if v.personen:
        personen = "<h3>Pro Person bei Fälligkeit</h3>" + tabelle(
            ["Person", "Konten (freie Liquidität)", "verpfändete 3a/3b nach Steuern", "höchstens direkt (gleich viel)"],
            [[escape(n), chf(l), chf(i), chf(v.max_gleich / len(v.personen)) if v.max_gleich is not None else "–"]
             for n, l, i in v.personen], zahlen_ab=1) + (
            '<p class="leise">Konten: eigene freie Konten plus Anteil am Gemeinschaftskonto plus Sparen bis zur '
            'Fälligkeit (ohne Arten unter «nicht antasten»). 3a/3b: Zuordnung über den Namen des Vertrags.</p>')
    tab = tabelle(["direkt amortisiert", "total mit 3a/3b", "Resthypothek", "Zinsen pro Jahr", "Steuerersparnis Zinsabzug",
                   "Netto-Zinskosten", "Restliquidität", f"Ertrag {v.ertrag:g} %", "nach Steuern", "gegenüber 0 direkt",
                   "Belehnung"], zeilen, zahlen_ab=1, responsiv=False)
    return '<div id="amortisationstabelle">' + karte(
        f"Amortisation bei Fälligkeit {jahr}: Höhe im Vergleich",
        form + f'<div class="erklaer-zeile"><span class="leise">Was bedeuten die Spalten?</span> {spalten}</div>'
        + tab + personen + hinweisliste(v.hinweise)
        + f'<p class="leise">Hypothek heute CHF {chf(v.hypothek)}, Wert CHF {chf(v.wert)}, Liquidität bei Fälligkeit '
          f'CHF {chf(v.liquiditaet)}. Die Werte gelten für das erste volle Jahr nach der Fälligkeit; Zins und Ertrag '
          f'werden gespeichert (0 = Zins unter Wohnen bzw. konservative Rendite). Die verpfändete 3a/3b wird laut '
          f'<a href="einstellungen#b-wohnen">Einstellungen → Wohnen</a> bei der Fälligkeit aufgelöst.</p>') + "</div>"


def amortisation_strategie_karte(k: dict, db) -> str:
    """Amortisationsstrategie: Varianten bis zur Pensionierung im Vergleich."""
    import amortisation as ams
    try:
        s = ams.rechnen(k, db)
    except Exception as e:  # noqa: BLE001
        import logging
        logging.getLogger("finanz").warning("Amortisationsstrategie: %s", e)
        return ""
    if not s:
        return ""
    basis = s.varianten[0]
    grenze = float(k["kennzahlen"].get("tragbarkeit_max") or 33.3)
    zeilen = []
    for v in s.varianten:
        marken = []
        if v.schluessel == s.empfehlung:
            marken.append('<span class="chip gut">vorne bei sicherer Anlage</span>')
        if v.schluessel == s.empfehlung_anlage:
            marken.append('<span class="chip">vorne mit Wertschriften</span>')
        trag = licht(am.GRUEN if v.tragbarkeit_alter <= grenze else am.ROT) + f" {v.tragbarkeit_alter:.0f} %"
        liq = (f'<span class="{"schlecht" if v.min_liquiditaet < s.reserve else ""}">{chf(v.min_liquiditaet)}</span>')

        def diff(x):
            return "–" if v is basis else f'<span class="{"gut" if x >= 0 else "schlecht"}">{"+" if x >= 0 else "−"}{chf(abs(x))}</span>'
        i_text = (f"<p>{escape(AMORTISATION_VARIANTEN.get(v.schluessel, v.beschreibung))}</p>"
                  + (f'<p><b>Plan:</b> {", ".join(f"{j}: CHF {chf(b)}" for j, b in sorted(v.amortisation.items()) if b)}'
                     "</p>" if v.amortisation else "")
                  + (f'<ul class="hinweise">{"".join(f"<li>{escape(h)}</li>" for h in v.hinweise)}</ul>'
                     if v.hinweise else ""))
        zeilen.append([f"<span><b>{escape(v.name)}</b> {' '.join(marken)}<br><small class=\"leise\">{escape(v.beschreibung)}"
                       f"</small>{erklaerung(i_text, 'Was heisst diese Variante?')}</span>",
                       chf(v.total), chf(v.hypothek.get(s.pension, 0)), chf(v.zinsen_netto),
                       diff(v.netto - basis.netto), diff(v.netto_anlage - basis.netto_anlage), trag, liq])
    jahre = sorted(basis.hypothek)
    diagramm = dg.linie({v.name: [(j, v.hypothek[j]) for j in jahre if j in v.hypothek] for v in s.varianten},
                        "Hypothek bis zur Pensionierung")
    kalk = float(k["kennzahlen"].get("tragbarkeit_zins") or 5)
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(s.start_hypothek), f"Hypothek heute ({s.start_hypothek / s.wert * 100:.0f} % des Werts)" if s.wert else "Hypothek heute",
            woher_=woher(k, db, "Summe der Hypothek-Konten unter Vermögen; ohne solche Konten Kaufpreis − Eigenmittel. "
                                "Der Prozentwert bezieht sich auf den geschätzten Wert der Liegenschaft (sonst Kaufpreis). "
                                "Über 66.7 % verlangt die Bank eine Amortisation der 2. Hypothek innert 15 Jahren.",
                         ["wohnen.kaufpreis", "wohnen.eigenmittel", "wohnen.liegenschaft.marktwert"])),
        kpi(chf(s.max_hypothek_alter), f"tragbar nach der Pensionierung {s.pension}",
            "", am.GRUEN if s.start_hypothek <= s.max_hypothek_alter else am.GELB,
            woher_=woher(k, db, f"Höchste Hypothek, die die Bank im Alter noch als tragbar ansieht: kalkulatorischer Zins "
                                f"{kalk:g} % auf die Hypothek plus 1 % Nebenkosten auf den Wert dürfen höchstens {grenze:g} % "
                                f"des Einkommens im Alter ausmachen. Einkommen im Alter: Renten (AHV, PK) und Verzehr des "
                                f"Vermögens laut Pensionsplanung plus 80 % der Mieteinnahmen = CHF {chf(s.einkommen_alter)} "
                                f"pro Jahr.", ["kennzahlen.tragbarkeit_zins", "kennzahlen.tragbarkeit_max",
                                               "wohnen.mieteinnahmen_jahr"])),
        kpi(f"{s.zins * (1 - s.grenz / 100 * s.abzug_nachher):.2f} %", f"Hypothekarzins nach Steuern ab {s.abschaffung}",
            woher_=woher(k, db, f"Hypothekarzins {s.zins:g} % × (1 − Grenzsteuersatz {s.grenz:.0f} % × abziehbarer Anteil "
                                f"{s.abzug_nachher * 100:.0f} %). Bis {s.abschaffung - 1} sind die Schuldzinsen voll "
                                f"abziehbar ({s.zins * (1 - s.grenz / 100):.2f} % nach Steuern); mit dem Wegfall des "
                                f"Eigenmietwerts ab {s.abschaffung} nur noch der Anteil für den vermieteten Teil. Das ist "
                                "die sichere «Rendite» jedes amortisierten Frankens.",
                         ["wohnen.hypothek_zins", "wohnen.vermietet_anteil", "kennzahlen.eigenmietwert_abschaffung"])),
        kpi(f"{s.zins_sicher * (1 - s.grenz / 100):.2f} %", "sichere Anlage nach Steuern",
            woher_=woher(k, db, f"Zins für sicher angelegtes Geld (Festgeld, Kassenobligation, Geldmarkt) {s.zins_sicher:g} % "
                                f"× (1 − Grenzsteuersatz {s.grenz:.0f} %) – Zinsen sind Einkommen und voll steuerbar. Liegt "
                                "dieser Wert unter dem Hypothekarzins nach Steuern, lohnt Amortisieren gegenüber sicherem "
                                "Anlegen.", ["anlage.zins_sicher"])),
    ]) + "</div>"
    spalten = erklaerung(
        "<ul class=\"hinweise\">"
        "<li><b>amortisiert:</b> Summe der direkten Amortisationen bis zur Pensionierung.</li>"
        f"<li><b>Hypothek {s.pension}:</b> Hypothek bei der Pensionierung (bei «indirekt» nach Einsatz der verpfändeten "
        "3a/3b).</li>"
        "<li><b>Zinsen nach Steuern:</b> alle Hypothekarzinsen bis zur Pensionierung abzüglich der Steuerersparnis durch "
        "den Schuldzinsabzug.</li>"
        "<li><b>Vorteil (sicher angelegt):</b> Liquidität minus Hypothek bei der Pensionierung, verglichen mit «nicht "
        f"amortisieren»; nicht amortisiertes Geld bringt {s.zins_sicher:g} % (versteuert). Positiv = diese Variante "
        "lässt dir mehr Nettovermögen.</li>"
        f"<li><b>Vorteil (Wertschriften):</b> dasselbe, wenn das Geld stattdessen mit {s.rendite_anlage:g} % in "
        "Wertschriften liegt – erwartete Rendite, schwankt und ist nicht garantiert.</li>"
        f"<li><b>Tragbarkeit im Alter:</b> Wohnkosten (kalkulatorisch {kalk:g} % Zins + 1 % Nebenkosten) in % des "
        f"Einkommens im Alter; grün bis {grenze:g} %. Darüber kann die Bank bei der Verlängerung eine Amortisation "
        "verlangen.</li>"
        "<li><b>tiefste Liquidität:</b> niedrigster Kontostand bis zur Pensionierung; rot unter der Notreserve "
        f"(CHF {chf(s.reserve)}).</li>"
        "<li><b>vorne bei sicherer Anlage / mit Wertschriften:</b> Variante mit dem grössten Vorteil unter denen, die "
        "Notreserve und Tragbarkeit einhalten.</li></ul>", "Was bedeuten die Spalten?")
    kpis += f'<div class="erklaer-zeile"><span class="leise">Was bedeuten die Spalten?</span> {spalten}</div>'
    return '<div id="amortisationsstrategie">' + karte("Amortisationsstrategie", kpis + tabelle(
        ["Variante", "amortisiert", f"Hypothek {s.pension}", "Zinsen nach Steuern", "Vorteil (sicher angelegt)",
         "Vorteil (Wertschriften)", "Tragbarkeit im Alter", "tiefste Liquidität"], zeilen, zahlen_ab=1, responsiv=False)
        + diagramm + hinweisliste(s.hinweise) + (
        f'<p class="leise">Gerechnet von heute bis {s.pension} mit Zins {s.zins:g} %, Grenzsteuersatz {s.grenz:.0f} %, '
        f'Sparen CHF {chf(s.sparen_jahr)} pro Jahr, freie Liquidität heute CHF {chf(s.liquid)}, Notreserve CHF '
        f'{chf(s.reserve)}. Vorteil = Liquidität minus Hypothek bei der Pensionierung gegenüber «nicht amortisieren»: '
        f'nicht amortisiertes Geld bringt sicher {s.zins_sicher:g} % (versteuert) bzw. in Wertschriften '
        f'{s.rendite_anlage:g} % – mit Schwankungen und ohne Garantie. Amortisieren ist eine sichere Rendite in Höhe des '
        f'Hypothekarzinses nach Steuern; das Geld ist danach aber gebunden (eine Aufstockung braucht die Zustimmung der '
        f'Bank und eine neue Tragbarkeitsprüfung). Tragbarkeit im Alter: {k["kennzahlen"].get("tragbarkeit_zins", 5):g} % '
        f'kalkulatorischer Zins und 1 % Nebenkosten im Verhältnis zu Renten und 80 % der Mieteinnahmen, höchstens '
        f'{grenze:g} %. Ziel und Maximum bei Fälligkeit unter <a href="einstellungen#b-wohnen">Einstellungen → Wohnen</a>; '
        f'Annahmen unter <a href="annahmen">Annahmen</a>.</p>')) + "</div>"


def liegenschaft_karten(k: dict, db) -> str:
    import immobilie as im
    heute = date.today()
    p = im.planen(k, db, heute)
    if not p:
        return ""
    c = im.konfiguration(k)
    s_ = im.status(p, heute)
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(p.marktwert), f"Wert ({p.marktwert_quelle})"),
        kpi(f"{p.belehnung:.0f} %", "Belehnung auf den Wert", "schlecht" if p.belehnung > 66.7 else "gut",
            am.GELB if p.belehnung > 66.7 else am.GRUEN),
        kpi(chf(sum(f.kosten for f in p.faelligkeiten if f.jahr < heute.year + 10)), "Erneuerungen in 10 Jahren"),
        kpi(chf(p.empfohlen_monat), "Erneuerungsfonds pro Monat (empfohlen)", "", s_),
        kpi(chf(p.fonds_bestand), "Fonds heute"),
    ]) + "</div>"
    jahre = list(range(heute.year, heute.year + im.HORIZONT))
    diagramm = dg.saeulen([str(j)[2:] for j in jahre], {"Erneuerungen": [p.jahreskosten.get(j, 0) for j in jahre]},
                          linie_bei=p.empfohlen_monat * 12 or None, linie_text=f"Fonds {chf(p.empfohlen_monat * 12)}/Jahr")
    naechste = [f for f in p.faelligkeiten if f.jahr < heute.year + 15]
    zeilen = [[str(f.jahr) + (" (überfällig)" if f.ueberfaellig else ""), escape(f.name), chf(f.kosten),
               "ja" if f.jahr <= p.abzug_bis else "nein"] for f in naechste]
    plan_html = (diagramm + tabelle(["Jahr", "Bauteil", "Kosten", "Steuerlich abziehbar"], zeilen)
                 + hinweisliste(p.hinweise)
                 + f'<p class="leise">Empfehlung: das Höhere aus dem langfristigen Bedarf (CHF {chf(p.soll_monat_dauer)}/Monat, '
                   f'Kosten ÷ Lebensdauer) und dem Betrag, mit dem der Fonds über {im.HORIZONT} Jahre nie ins Minus fällt '
                   f'(CHF {chf(p.soll_monat_spitze)}/Monat). Kosten in heutigen Franken, Neuwert CHF {chf(p.neuwert)}.</p>')
    # Formular Grunddaten
    def feld(name, titel, wert, typ="text"):
        return f'<label>{escape(titel)}<input name="{name}" value="{escape(str(wert))}" type="{typ}"></label>'
    art_opts = "".join(f'<option value="{v}"{" selected" if str(c.get("art", "haus")) == v else ""}>{t}</option>'
                       for v, t in (("haus", "Haus"), ("wohnung", "Stockwerkeigentum")))
    grund = ('<form method="post" action="wohnen/liegenschaft"><div class="felder">'
             f'<label>Art<select name="art">{art_opts}</select></label>'
             + feld("baujahr", "Baujahr", int(im._zahl(c.get("baujahr"))) or "")
             + feld("marktwert", "Geschätzter Wert (0 = Kaufpreis)", int(im._zahl(c.get("marktwert"))))
             + feld("marktwert_datum", "Datum der Schätzung", c.get("marktwert_datum", ""), "date")
             + feld("wertentwicklung", "Wertentwicklung % pro Jahr", im._zahl(c.get("wertentwicklung"), 1.0))
             + feld("neuwert", "Gebäudeversicherungswert (Neuwert)", int(im._zahl(c.get("neuwert"))))
             + feld("fonds_bestand", "Erneuerungsfonds heute", int(im._zahl(c.get("fonds_bestand"))))
             + feld("fonds_sparen_monat", "Geplant pro Monat", int(im._zahl(c.get("fonds_sparen_monat"))))
             + '</div><div class="zeile"><button>Speichern</button>'
               '<button class="zweit" name="saldo" value="1">Speichern und Wert als Saldo der Immobilie übernehmen</button>'
               '</div></form>')
    teile = p.bauteile + [{"name": "", "letzte": "", "lebensdauer": "", "kosten": ""}]
    t_html = []
    for i, b in enumerate(teile):
        t_html.append('<fieldset class="kind"><div class="felder">'
                      f'<label>Bauteil<input name="b_name_{i}" value="{escape(str(b["name"]))}"></label>'
                      f'<label>Letzte Erneuerung (Jahr)<input name="b_letzte_{i}" inputmode="numeric" value="{escape(str(b["letzte"]))}"></label>'
                      f'<label>Lebensdauer (Jahre)<input name="b_lebensdauer_{i}" inputmode="numeric" value="{escape(str(b["lebensdauer"]))}"></label>'
                      f'<label>Kosten heute (CHF)<input name="b_kosten_{i}" inputmode="decimal" value="{escape(str(int(b["kosten"])) if b["kosten"] != "" else "")}"></label>'
                      '</div></fieldset>')
    bauteile = (f'<details><summary>Bauteile bearbeiten ({len(p.bauteile)})</summary>'
                f'<form method="post" action="wohnen/bauteile"><input type="hidden" name="anzahl" value="{len(teile)}">'
                + "".join(t_html) + '<p class="leise">Bauteil ohne Namen = entfernen. «Richtwerte» setzt die Liste zurück.</p>'
                '<div class="zeile"><button>Bauteile speichern</button><button class="zweit" name="richtwerte" value="1">'
                'Richtwerte verwenden</button></div></form></details>')
    return kpis + karte("Erneuerungen und Fonds", plan_html) + '<div class="raster">' + karte(
        "Liegenschaft: Wert und Fonds", grund) + karte("Bauteile", bauteile, True, f"{len(p.bauteile)} Bauteile") + "</div>"


# ---------------------------------------------------------------- Vermögen

def vermoegen(k: dict, db) -> str:
    ks = vm.konten(db)
    nv = vm.nettovermoegen(db)
    personen = [p["name"] for p in k["personen"]]
    import waehrung as wg
    kurse = wg.kurse(db)
    def zeile(x):
        w = x["waehrung"] or "CHF"
        saldo = chf(x["wert"]) + (f'<br><small class="leise">{w} {chf(abs(x["betrag"] or 0))} × {kurse.get(w, (1, ""))[0]:.4f}</small>'
                                  if w != "CHF" else "")
        name = (f'<a href="vermoegen/konto/{x["id"]}">{escape(x["name"])}</a>'
                + (f'<br><small class="leise">{escape(x["notiz"])}</small>' if x.get("notiz") else "")
                + (f'<br><small class="leise">Bezug {chf(float(x["bezug_limit"]))} pro '
                   f'{"Monat" if x.get("bezug_zeitraum") == "monat" else "Jahr"}'
                   + (f", sonst {int(x['kuendigung_monate'])} Mt. Kündigung" if x.get("kuendigung_monate") else "")
                   + "</small>" if float(x.get("bezug_limit") or 0) > 0 and x["art"] == "bank" else ""))
        stand = ("<span>" + escape(x["datum"] or "–")
                 + (f' <small class="leise">({x["anzahl"]})</small>' if x["anzahl"] > 1 else "") + "</span>")
        return [auswahl_zelle(f"k:{x['id']}"), name, vm.ARTEN.get(x["art"], x["art"]), escape(x["person"] or "gemeinsam"),
                stand, saldo, f'<a class="knopf zweit klein" href="vermoegen/konto/{x["id"]}">Verwalten</a>']
    offen = [x for x in ks if not x.get("aufgeloest")]
    zu = [x for x in ks if x.get("aufgeloest")]
    zeilen = [zeile(x) for x in offen]
    zeilen.append(["", "<b>Total</b>", "", "", "", f"<b>{chf(nv['total'])}</b>", ""])
    kopf = ["", "Konto", "Art", "Person", "Stand (Saldi)", "Saldo CHF", ""]
    liste = konten_form(tabelle(kopf, zeilen, zahlen_ab=5, filter=True)
                        + (f'<details><summary>Aufgelöste Konten ({len(zu)})</summary>'
                           + tabelle(kopf, [zeile(x) for x in zu], zahlen_ab=5) + "</details>" if zu else ""))
    liste += ('<p class="leise">Konto anklicken, um Name, Art, Person, Währung und Notiz zu ändern, einzelne Saldi zu '
              'korrigieren oder zu löschen, Konten zusammenzuführen oder als aufgelöst zu markieren.</p>')
    fremd = sorted({x["waehrung"] for x in ks if (x["waehrung"] or "CHF") != "CHF"})
    if fremd:
        liste += ('<p class="leise">Kurse (CHF pro Einheit): ' + ", ".join(
            f"{w} {kurse[w][0]:.4f} ({kurse[w][1]})" if w in kurse else f"{w} fehlt – 1:1 gerechnet" for w in fremd)
            + '. Eigene Kurse unter <code>waehrungen.kurse</code>, Tageskurs der EZB mit <code>waehrungen.automatisch: true</code>. '
              'Der Verlauf rechnet frühere Saldi mit dem heutigen Kurs.</p>')

    heute = date.today().isoformat()
    konto_opts = "".join(f'<option value="{escape(x["name"])}">' for x in ks)
    arten = "".join(f'<option value="{a}">{n}</option>' for a, n in vm.ARTEN.items())
    import kinder as ki
    pers = '<option value="">gemeinsam</option>' + "".join(f'<option>{escape(p)}</option>' for p in personen) + "".join(
        f'<option value="{escape(c["name"])}">{escape(c["name"])} (Kind)</option>' for c in ki.liste(k) if c.get("name"))
    erfassen = f"""<form method="post" action="vermoegen/saldo"><div class="felder">
<label>Konto<input name="konto" list="konten" required placeholder="z. B. Sparkonto ZKB"></label>
<datalist id="konten">{konto_opts}</datalist>
<label>Art (bei neuem Konto)<select name="art">{arten}</select></label>
<label>Person<select name="person">{pers}</select></label>
<label>Datum<input type="date" name="datum" value="{heute}" required></label>
<label>Saldo (in der Kontowährung)<input name="betrag" inputmode="decimal" required placeholder="12'500.00"></label>
<label>Währung (bei neuem Konto)<select name="waehrung">{"".join(f'<option value="{w}">{escape(__import__("waehrung").name(w))}</option>' for w in __import__("waehrung").WAEHRUNGEN)}</select></label>
</div><div class="zeile"><button>Saldo speichern</button></div></form>"""
    importieren = """<form method="post" action="vermoegen/import" enctype="multipart/form-data">
<p class="leise">CSV mit den Spalten <code>Datum;Konto;Saldo</code>, optional <code>Art;Person;Währung</code>.
Arten: bank, depot, krypto, immobilie, hypothek, kredit, sonstiges. Bestehende Saldi am gleichen Datum werden ersetzt.</p>
<div class="zeile"><input type="file" name="datei" accept=".csv,text/csv" required style="max-width:360px">
<button>Importieren</button><a class="knopf zweit" href="vorlage.csv">Vorlage herunterladen</a></div></form>"""
    bank = f"""<form method="post" action="vermoegen/bank" enctype="multipart/form-data">
<p class="leise">Kontoauszug aus dem E-Banking als CSV oder – genauer – im Bankformat <b>camt.053</b> (ISO 20022, XML oder
ZIP; Raiffeisen, UBS, ZKB, PostFinance, Kantonalbanken, Migros Bank, neon, Yuh u. a.). Die App erkennt Bank, IBAN und
Spalten und übernimmt den letzten Saldo jedes Monats. Fehlt im Auszug ein Saldo, den heutigen Kontostand als Endsaldo
angeben.</p>
<div class="felder"><label>Konto (leer = automatisch, z. B. «Raiffeisen …7890»)<input name="konto" list="konten"></label>
<label>Art<select name="art">{arten}</select></label><label>Person<select name="person">{pers}</select></label>
<label>Endsaldo (nur ohne Saldo-Spalte)<input name="endsaldo" inputmode="decimal"></label></div>
<div class="zeile"><input type="file" name="datei" accept=".csv,text/csv,.txt,.xml,.zip,application/xml,application/zip" multiple required style="max-width:360px">
<button>Auszug importieren</button></div></form>"""
    arten_zeilen = [[vm.ARTEN.get(a, a), chf(v)] for a, v in sorted(nv["nach_art"].items(), key=lambda x: -x[1])]
    return ('<div class="kpis">' + kpi(chf(nv["total"]), "Nettovermögen") + kpi(chf(nv["verfuegbar"]), "Frei verfügbar (ohne Immobilie, Hypothek, Vorsorge)") + (kpi(chf(nv["gebunden"]), "Gebundene Vorsorge (3a, 3b)") if nv["gebunden"] else "") + "</div>"
            + personen_karte(k, db, ks)
            + karte("Konten", liste)
            + '<div class="raster">' + karte("Saldo erfassen", erfassen, True, "von Hand")
            + karte("Bank-Import", bank, True, "Auszug hochladen")
            + karte("CSV importieren (eigene Liste)", importieren, True) + "</div>"
            + '<div class="raster">' + karte("Verlauf", dg.linie({"Nettovermögen": vm.verlauf(db)}))
            + karte("Nach Art", tabelle(["Art", "CHF"], arten_zeilen), True) + "</div>"
            + dreia_karte(k, db) + wertschriften_karte(k, db) + nachhaltigkeit_karte(k, db) + anlage_karte(k, db))


PERSONEN_TEILE = [("konten", "Konten", "var(--c1)", 1), ("wertschriften", "Wertschriften, Krypto", "var(--c2)", 1),
                  ("saeule3a", "Säule 3a", "var(--c3)", 1), ("vorsorge", "Vorsorge 3b", "var(--c3)", 0.6),
                  ("immobilie", "Immobilie", "var(--c4)", 1), ("fahrzeug", "Fahrzeug", "var(--c5)", 1),
                  ("kindersparen", "Kindersparen", "var(--c2)", 0.6),
                  ("sonstiges", "Sonstiges", "var(--leise)", 0.6), ("pk", "Pensionskasse (nicht im Nettovermögen)",
                                                                    "var(--c3)", 0.3)]
_TEIL_VON_ART = {"bank": "konten", "depot": "wertschriften", "krypto": "wertschriften", "saeule3a": "saeule3a",
                 "vorsorge": "vorsorge", "immobilie": "immobilie", "fahrzeug": "fahrzeug", "kindersparen": "kindersparen",
                 "sonstiges": "sonstiges"}


def personen_karte(k: dict, db, ks: list | None = None) -> str:
    """Vermögen pro Person (und gemeinsam) nach Art, Schulden abgezogen; Pensionskasse als Zusatz."""
    from versicherungen import gleiche_person
    ks = [x for x in (ks if ks is not None else vm.konten(db)) if not x.get("aufgeloest")]
    namen = [p["name"] for p in k["personen"]]
    import kinder as ki
    kinder_ = [c["name"] for c in ki.liste(k) if c.get("name")]
    gruppen: dict[str, dict[str, float]] = {n: {} for n in namen + [c for c in kinder_ if c not in namen]}
    gruppen["gemeinsam"] = {}
    schulden = {n: 0.0 for n in list(gruppen)}
    for x in ks:
        wem = next((n for n in gruppen if n != "gemeinsam" and x.get("person") and gleiche_person(n, x["person"])),
                   "gemeinsam")
        if x["art"] in vm.SCHULDEN:
            schulden[wem] += -x["wert"]
            continue
        teil = _TEIL_VON_ART.get(x["art"], "sonstiges")
        gruppen[wem][teil] = gruppen[wem].get(teil, 0.0) + max(0.0, x["wert"])
    for p in k["personen"]:
        pk_ = float((p.get("pk") or {}).get("altersguthaben") or 0)
        if pk_:
            gruppen[p["name"]]["pk"] = pk_
    zeilen = []
    for name, werte in gruppen.items():
        netto = sum(v for s, v in werte.items() if s != "pk") - schulden[name]
        text = f"<b>{chf(netto)}</b>" + (f' <small>nach Schulden {chf(-schulden[name])}</small>' if schulden[name] else "")
        if werte.get("pk"):
            text += f' <small>+ PK {chf(werte["pk"])}</small>'
        zeilen.append((name, werte, text))
    if not any(sum(w.values()) for _, w, _ in zeilen):
        return ""
    gem = sum(sum(v for s, v in w.items() if s != "pk") for n, w, _ in zeilen if n == "gemeinsam") - schulden["gemeinsam"]
    haelfte = ""
    if gem and len(namen) == 2:
        teile = []
        for n in namen:
            eigen = sum(v for s, v in gruppen[n].items() if s != "pk") - schulden[n]
            teile.append(f"{escape(n)} {chf(eigen + gem / 2)}")
        haelfte = (f'<p class="leise">Mit dem Gemeinsamen je zur Hälfte: {" · ".join(teile)}. Wem was rechtlich gehört '
                   '(Eigengut, Errungenschaft), zeigen <a href="lebensereignisse">Lebensereignisse</a> und '
                   '<a href="nachlass">Nachlass</a>.</p>')
    offen = [x["name"] for x in ks if not (x.get("person") or "").strip()
             and x["art"] not in vm.SCHULDEN | {"immobilie", "fahrzeug"}]
    if offen and len(namen) > 1:
        haelfte += (f'<p class="warn" style="font-size:14px">{len(offen)} {"Konto" if len(offen) == 1 else "Konten"} ohne Person '
                    f'({escape(", ".join(offen[:3]))}{" …" if len(offen) > 3 else ""}) '
                    f'{"zählt" if len(offen) == 1 else "zählen"} als gemeinsam. '
                    'Die Person setzt du in der Kontoliste unten unter «Verwalten».</p>')
    return karte("Vermögen pro Person", dg.gestapelt(zeilen, PERSONEN_TEILE) + haelfte
                 + '<p class="leise">Zuordnung über die Person des Kontos (unter «Konten» änderbar); Hypothek und Kredite '
                   'abgezogen. Die Pensionskasse (Altersguthaben laut Einstellungen) steht hell daneben – sie gehört der '
                   'Person, zählt aber nicht zum Nettovermögen.</p>')


def dreia_karte(k: dict, db) -> str:
    """Säule 3a: Konten je Person, Abgleich mit den Einstellungen und gestaffelter Bezug je Konto."""
    import dreia
    je = dreia.konten(k, db)
    ohne = dreia.ohne_konto(k, db)
    if not je and not ohne:
        return ""
    plan = {(b.person, b.konto): b.jahr for b in dreia.bezugsplan(k, db)}
    zeilen = []
    for p in k["personen"]:
        for x in sorted(je.get(p["name"]) or [], key=lambda x: -x["wert"]):
            zeilen.append([escape(p["name"]), escape(x["name"]), chf(x["wert"]),
                           (f'{date.fromisoformat(x["datum"]):%d.%m.%Y}' if x.get("datum") else ""), str(plan.get((p["name"], x["name"]), ""))])
    for x in je.get("") or []:
        zeilen.append(["<span class=\"warn\">ohne Person</span>", escape(x["name"]), chf(x["wert"]), "", ""])
    teile = []
    if zeilen:
        teile.append(tabelle(["Person", "Konto", "Guthaben", "Stand", "Bezug geplant"], zeilen, zahlen_ab=2))
        teile.append('<p class="leise">Das Guthaben und die Anzahl Konten gehen automatisch in die Einstellungen der Person '
                     '(Pensionslücke, Finanzplan, Kapitalbezugssteuer). Die 3a zählt zum Nettovermögen, aber nicht zum '
                     'freien Vermögen – bei der Pensionierung kommt sie über das 3a-Modell dazu. Bezug: ein Konto pro Jahr, '
                     'frühestens 5 Jahre vor dem Referenzalter, das grösste zuletzt.</p>')
    wenige = [p["name"] for p in k["personen"] if 0 < len(je.get(p["name"]) or []) < 3]
    if wenige:
        teile.append(f'<p class="leise">{escape(", ".join(wenige))}: weniger als drei 3a-Konten – für einen gestaffelten '
                     'Bezug (tiefere Kapitalbezugssteuer) neue Einzahlungen auf ein weiteres Konto lenken.</p>')
    if je.get(""):
        teile.append('<p class="warn">3a-Konten ohne Person zählen nirgends – unter «Konten» die Person setzen.</p>')
    if ohne:
        namen = ", ".join(escape(p["name"]) for p in ohne)
        teile.append(f'<form method="post" action="vermoegen/3a_anlegen"><p>{namen}: 3a-Guthaben nur in den Einstellungen. '
                     'Als Konto anlegen, damit Verlauf und gestaffelter Bezug je Konto möglich sind (Saldo von heute; '
                     'weitere Konten danach unter «Saldo erfassen» mit Art «Säule 3a»).</p>'
                     '<div class="zeile"><button>Als 3a-Konto anlegen</button></div></form>')
    return f'<div id="saeule3a">{karte("Säule 3a", "".join(teile))}</div>'


def konten_form(inhalt: str) -> str:
    return ('<form method="post" action="vermoegen/loeschen" data-status="Wird gelöscht …">' + inhalt
            + '<div class="zeile nicht-drucken"><label class="entfernen"><input type="checkbox" data-alle>alle auswählen'
              '</label><button class="zweit klein" onclick="return confirm(\'Ausgewählte Konten mit allen Saldi und '
              'Buchungen löschen?\')">Ausgewählte löschen</button></div></form>')


def konto(k: dict, db, kid: int) -> str:
    """Ein Konto verwalten: Stammdaten, Saldi bearbeiten/löschen, Verlauf, zusammenführen, auflösen, löschen."""
    import waehrung as wg
    x = vm.konto(db, kid)
    if not x:
        return '<p class="leer">Konto nicht gefunden.</p><p><a href="vermoegen">Zurück zum Vermögen</a></p>'
    ss = vm.saldi(db, kid)
    w = x["waehrung"] or "CHF"
    aktuell = ss[0]["betrag"] if ss else 0.0
    wert = vm._vorzeichen(x["art"], wg.in_chf(aktuell, w, db))
    a = f"vermoegen/konto/{kid}"
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(wert), "Saldo CHF" + (f" ({w} {chf(abs(aktuell))})" if w != "CHF" else "")),
        kpi(str(len(ss)), "Saldi", f"{ss[-1]['datum']} bis {ss[0]['datum']}" if ss else ""),
        kpi(str(x["buchungen"]), "Buchungen (Budget)"),
        kpi(f"aufgelöst {x['aufgeloest']}" if x["aufgeloest"] else "offen", "Status"),
    ]) + "</div>"
    import kinder as ki
    personen = [p["name"] for p in k["personen"]] + [c["name"] for c in ki.liste(k) if c.get("name")]
    arten = "".join(f'<option value="{s}"{" selected" if s == x["art"] else ""}>{n}</option>' for s, n in vm.ARTEN.items())
    pers = (f'<option value=""{"" if x["person"] else " selected"}>gemeinsam</option>'
            + "".join(f'<option{" selected" if p == x["person"] else ""}>{escape(p)}</option>' for p in personen))
    waehr = "".join(f'<option value="{o}"{" selected" if o == w else ""}>{escape(wg.name(o))}</option>'
                    for o in wg.WAEHRUNGEN + ([w] if w and w not in wg.WAEHRUNGEN else []))
    lim = float(x.get("bezug_limit") or 0)
    zr = x.get("bezug_zeitraum") or "jahr"
    bezug = (f'<details{" open" if lim else ""}><summary>Sparkonto: Bezugslimite und Kündigung</summary>'
             '<div class="felder">'
             f'<label>Bezug ohne Kündigung ({escape(w)}; 0 = ohne Limite)<input name="bezug_limit" inputmode="decimal" '
             f'value="{lim:g}"></label>'
             f'<label>pro<select name="bezug_zeitraum"><option value="jahr"{" selected" if zr == "jahr" else ""}>Kalenderjahr'
             f'</option><option value="monat"{" selected" if zr == "monat" else ""}>Monat</option></select></label>'
             f'<label>Kündigungsfrist für mehr (Monate)<input name="kuendigung_monate" inputmode="numeric" '
             f'value="{int(x.get("kuendigung_monate") or 0)}"></label>'
             f'<label>Rückzugskommission ohne Kündigung (%)<input name="rueckzug_prozent" inputmode="decimal" '
             f'value="{float(x.get("rueckzug_prozent") or 0):g}"></label></div>'
             '<p class="leise">Typisch für Sparkonten: z. B. CHF 25\'000 pro Kalenderjahr frei, darüber 3 Monate Kündigung '
             'oder 1–2 % Kommission. Die Notreserve und «Jetzt vom Konto» unter Sparen &amp; Anlegen rechnen damit.</p>'
             '</details>') if x["art"] == "bank" else ""
    stamm = f"""<form method="post" action="{a}/speichern"><div class="felder">
<label>Name<input name="name" value="{escape(x['name'])}" required></label>
<label>Art<select name="art">{arten}</select></label>
<label>Person<select name="person">{pers}</select></label>
<label>Währung<select name="waehrung">{waehr}</select></label>
<label class="breit">Notiz (z. B. IBAN-Ende, Zweck)<input name="notiz" value="{escape(x.get('notiz') or '')}"></label>
</div>{bezug}<div class="zeile"><button>Speichern</button></div></form>
<p class="leise">Beim Umbenennen wandern die Buchungen im Budget mit.</p>"""
    zeilen = [[auswahl_zelle(s["datum"]),
               f'<input type="date" name="d_{s["datum"]}" value="{s["datum"]}" aria-label="Datum">',
               f'<input name="b_{s["datum"]}" value="{s["betrag"]:.2f}" inputmode="decimal" aria-label="Betrag" '
               'style="max-width:10em;text-align:right">'] for s in ss]
    zeilen.append(["neu", f'<input type="date" name="neu_datum" value="{date.today().isoformat()}" aria-label="Datum neu">',
                   '<input name="neu_betrag" inputmode="decimal" placeholder="Saldo hinzufügen" aria-label="Betrag neu" '
                   'style="max-width:10em;text-align:right">'])
    saldi_form = (f'<form method="post" action="{a}/saldi">'
                  + tabelle(["", "Datum", f"Saldo ({w})"], zeilen, zahlen_ab=9)
                  + '<div class="zeile nicht-drucken"><label class="entfernen"><input type="checkbox" data-alle>alle '
                    'auswählen</label><button name="aktion" value="speichern">Änderungen speichern</button>'
                    '<button class="zweit klein" name="aktion" value="loeschen" onclick="return confirm(\'Ausgewählte '
                    'Saldi löschen?\')">Ausgewählte löschen</button></div></form>'
                  + '<p class="leise">Datum oder Betrag direkt in der Tabelle ändern und speichern. Schulden (Hypothek, '
                    'Kredit) als positiven Betrag erfassen.</p>')
    verlauf = (dg.linie({x["name"]: [(s["datum"], s["betrag"]) for s in reversed(ss)]}) if len(ss) > 1
               else '<p class="leer">Für einen Verlauf braucht es mindestens zwei Saldi.</p>')
    andere = [y for y in vm.konten(db) if y["id"] != kid]
    zusammen = (f"""<form method="post" action="{a}/zusammenfuehren" onsubmit="return confirm('Dieses Konto ins gewählte übernehmen und danach löschen?')"><div class="felder"><label>Saldi und Buchungen übernehmen in<select name="ziel">
{"".join(f'<option value="{y["id"]}">{escape(y["name"])}</option>' for y in andere)}</select></label></div>
<div class="zeile"><button class="zweit">Zusammenführen</button></div></form>
<p class="leise">Für doppelte Konten, z. B. von Hand erfasst und später per Bank-Import angelegt. Gibt es am selben Tag in
beiden Konten einen Saldo, gilt der des gewählten Kontos.</p>""" if andere else '<p class="leer">Keine anderen Konten.</p>')
    if x["aufgeloest"]:
        schliessen = (f'<form method="post" action="{a}/aufloesen"><input type="hidden" name="oeffnen" value="1">'
                      f'<p>Aufgelöst per {escape(x["aufgeloest"])} – Saldo 0, der Verlauf bleibt erhalten.</p>'
                      '<div class="zeile"><button class="zweit">Wieder öffnen</button></div></form>')
    else:
        schliessen = (f'<form method="post" action="{a}/aufloesen"><div class="felder"><label>Aufgelöst per'
                      f'<input type="date" name="datum" value="{date.today().isoformat()}" required></label></div>'
                      '<div class="zeile"><button class="zweit">Als aufgelöst markieren</button></div></form>'
                      '<p class="leise">Setzt den Saldo ab diesem Tag auf 0, behält den Verlauf und verschiebt das Konto '
                      'in «Aufgelöste Konten».</p>')
    loeschen = (f'<form method="post" action="vermoegen/loeschen" onsubmit="return confirm(\'Konto «{escape(x["name"])}» '
                f'mit {len(ss)} Saldi und {x["buchungen"]} Buchungen endgültig löschen?\')">'
                f'<input type="hidden" name="id" value="{kid}"><div class="zeile"><button class="zweit loeschen">Konto löschen'
                f'</button></div></form><p class="leise">Löscht {len(ss)} Saldi und {x["buchungen"]} Buchungen. Für ein '
                'geschlossenes Konto besser «aufgelöst» wählen – dann stimmt der Vermögensverlauf weiterhin.</p>')
    return (f'<p><a href="vermoegen">← Vermögen</a></p>' + kpis
            + '<div class="raster">' + karte("Konto", stamm) + karte("Verlauf", verlauf) + "</div>"
            + karte("Saldi", saldi_form)
            + '<div class="raster">' + karte("Zusammenführen", zusammen) + karte("Auflösen", schliessen)
            + karte("Löschen", loeschen) + "</div>")


# ---------------------------------------------------------------- Einstellungen

def _felder_person(i: int) -> list[tuple]:
    p = f"personen.{i}."
    return [
        (p + "name", "Vorname (Anzeige in der App)"), (p + "nachname", "Nachname (für Verfügungen und Schreiben)"),
        (p + "geburtsdatum", "Geburtsdatum (JJJJ-MM-TT)"),
        (p + "pensionierung_alter", "Pensionierungsalter"), (p + "lohn_brutto", "Bruttolohn/Jahr"),
        (p + "sparen_monat", "Sparpotenzial/Monat"), (p + "eigengut", "Eigengut (vor der Ehe, Erbschaften)"),
        (p + "ahv.beitragsjahre_bisher", "AHV-Beitragsjahre bisher"), (p + "ahv.fehlende_jahre", "AHV fehlende Jahre"),
        (p + "ahv.einkommen_durchschnitt", "Ø AHV-Einkommen (0 = Lohn)"),
        (p + "ahv.rente_monat_ausweis", "AHV-Altersrente/Monat laut Vorausberechnung (0 = schätzen)"),
        (p + "ahv.iv_rente_monat", "AHV-Invalidenrente/Monat laut Vorausberechnung (0 = schätzen)"),
        (p + "pk.altersguthaben", "PK-Altersguthaben"), (p + "pk.stand", "Stand Ausweis (JJJJ-MM-TT)"),
        (p + "pk.guthaben_heirat", "PK-Guthaben bei Heirat"),
        (p + "pk.sparbeitrag_jahr", "PK-Sparbeitrag/Jahr (0 = BVG-Minimum)"), (p + "pk.zins", "PK-Zins %"),
        (p + "pk.umwandlungssatz", "Umwandlungssatz %"), (p + "pk.einkauf_potenzial", "Einkaufspotenzial"),
        (p + "pk.kapitalbezug_anteil", "Kapitalbezug %"),
        (p + "pk.ausweis_alterskapital", "Alterskapital 65 laut Ausweis"), (p + "pk.ausweis_altersrente", "Altersrente laut Ausweis"),
        (p + "pk.kinderrente_ausweis", "Pensionierten-Kinderrente PK/Jahr pro Kind (0 = 20 % der Altersrente)"),
        (p + "risiko.iv_rente_pk", "IV-Rente PK/Jahr"), (p + "risiko.iv_kinderrente_pk", "IV-Kinderrente PK/Jahr"),
        (p + "risiko.iv_rente_extern", "IV-Rente extern/Jahr"), (p + "risiko.partnerrente_pk", "Partnerrente PK/Jahr"),
        (p + "risiko.waisenrente_pk", "Waisenrente PK/Jahr"), (p + "risiko.todesfallkapital_pk", "Todesfallkapital PK"),
        (p + "risiko.todesfallkapital_extern", "Todesfallkapital extern"),
        (p + "risiko.partner_bei_pk_gemeldet", "Partner bei PK gemeldet"),
        (p + "saeule3a.guthaben", "3a-Guthaben"), (p + "saeule3a.beitrag_jahr", "3a-Beitrag/Jahr"),
        (p + "saeule3a.rendite", "3a-Rendite %"), (p + "saeule3a.konten", "Anzahl 3a-Konten"),
        (p + "pensum", "Pensum % (zum Bruttolohn)"),
        (p + "eigentum_anteil", "Anteil an der Liegenschaft % (0 = Rest gleich verteilt)"),
        (p + "pk.versicherter_lohn", "Versicherter Lohn PK (0 = Bruttolohn)"),
        (p + "zuzug.datum", "Zuzug in die Schweiz (JJJJ-MM-TT, leer = immer hier)"), (p + "zuzug.land", "Herkunftsland"),
        (p + "zuzug.bewilligung", "Bewilligung (leer/CH, C, B, L)"),
        (p + "zuzug.pk_eintritt", "Eintritt Schweizer PK (leer = Zuzug)"),
        (p + "zuzug.pk_vorher_ch", "Früher schon in Schweizer PK"),
        (p + "zuzug.rente_ausland_jahr", "Rente Ausland/Jahr (heutige Kaufkraft)"),
        (p + "zuzug.rente_ausland_ab", "Rente Ausland ab Alter (0 = Pension)"),
        (p + "zuzug.rente_ausland_waehrung", "Währung Rente Ausland (CHF, EUR …)"),
        (p + "zuzug.nov_beantragt", "Ordentliche Veranlagung beantragt (Quellensteuer)"),
    ]


PERSON_ABSCHNITTE = {"ahv": "AHV", "pk": "Pensionskasse", "risiko": "Risiko (IV und Tod)", "saeule3a": "Säule 3a",
                     "zuzug": "Zuzug aus dem Ausland"}
PERSON_REIHE = ["Person und Lohn", "AHV", "Pensionskasse", "Säule 3a", "Risiko (IV und Tod)", "Zuzug aus dem Ausland"]

FELDER_HAUSHALT = [
    ("haushalt.name", "Name"), ("haushalt.zivilstand", "Zivilstand (verheiratet/ledig)"), ("haushalt.kanton", "Kanton"),
    ("krankenkasse.region", "Prämienregion Krankenkasse (leer = aus der Police)"),
    ("haushalt.bedarf_ruhestand", "Bedarf im Ruhestand/Jahr"), ("haushalt.entnahme_jahre", "Kapitalverzehr Jahre"),
    ("haushalt.entnahme_rendite", "Rendite im Ruhestand %"), ("annahmen.lohnentwicklung", "Reale Lohnentwicklung %"), ("annahmen.teuerung", "Teuerung %"),
]
FELDER_STEUERN = [
    ("steuern.steuerbar_bund", "Steuerbares Einkommen Bund"), ("steuern.steuerbar_kanton", "Steuerbares Einkommen Kanton"),
    ("steuern.staatssteuer", "Staatssteuer CHF (Veranlagung)"), ("steuern.gemeindesteuer", "Gemeindesteuer CHF (Veranlagung)"),
    ("steuern.gemeindesteuerfuss", "Gemeindesteuerfuss % der Staatssteuer"),
    ("steuern.steuer_kanton_gemeinde", "Staats- und Gemeindesteuer total (= Summe, wenn beide erfasst)"),
    ("steuern.grenzsteuersatz_kanton", "Grenzsteuersatz Kanton+Gemeinde %"),
    ("steuern.steuerbar_vermoegen", "Steuerbares Vermögen"), ("steuern.vermoegenssteuer", "Vermögenssteuer CHF (Veranlagung)"),
]
FELDER_WOHNEN = [
    ("wohnen.aktiv", "Wohneigentum rechnen"), ("wohnen.kaufpreis", "Kaufpreis bzw. Verkehrswert"), ("wohnen.eigenmittel", "Eigenmittel"),
    ("wohnen.davon_pk_vorbezug", "davon PK-Vorbezug"), ("wohnen.hypothek_zins", "Hypothekarzins %"),
    ("wohnen.eigenmietwert", "Eigenmietwert Staat, ganze Liegenschaft (vor Reduktion)"),
    ("wohnen.eigenmietwert_bund", "Eigenmietwert Bund (0 = Staat × Kantonsfaktor)"),
    ("wohnen.selbstnutzung_seit", "Selbstnutzung seit (JJJJ-MM-TT)"),
    ("wohnen.zimmer", "Zimmer selbst genutzt (ohne Nebenräume)"),
    ("wohnen.zimmer_ungenutzt", "davon dauernd nicht genutzt (Unternutzung)"),
    ("wohnen.vermietet_anteil", "Vermieteter Anteil % (Rest selbst bewohnt)"),
    ("wohnen.mieteinnahmen_jahr", "Mieteinnahmen/Jahr (brutto, ganze Liegenschaft)"),
    ("wohnen.unterhalt_pauschal", "Unterhalt+Nebenkosten % vom Preis"), ("wohnen.hypothek_faellig", "Hypothek fällig (JJJJ-MM-TT)"),
    ("wohnen.amortisation_ziel", "Ziel-Amortisation bei Fälligkeit"), ("wohnen.amortisation_max", "Maximale Amortisation"),
    ("wohnen.reserve", "Notreserve"),
    ("wohnen.verpfaendet_aufloesen", "Verpfändete 3a/3b auflösen: faelligkeit (bei Fälligkeit) oder pension"),
    ("wohnen.steuer_bezug_verpfaendet", "Steuer beim Bezug der verpfändeten 3a/3b"),
]


def pfad_lesen(k: dict, pfad: str):
    obj = k
    for teil in pfad.split("."):
        obj = obj[int(teil)] if isinstance(obj, list) else obj.get(teil)
        if obj is None:
            return None
    return obj


def pfad_setzen(k: dict, pfad: str, roh: str) -> None:
    teile = pfad.split(".")
    obj = k
    for teil in teile[:-1]:
        obj = obj[int(teil)] if isinstance(obj, list) else obj.setdefault(teil, {})
    alt = obj.get(teile[-1])
    roh = roh.strip()
    if alt is None:                              # neues Feld: Zahl, Text oder leer lassen
        if not roh:
            obj.pop(teile[-1], None)
            return
        try:
            x = vm.zahl(roh)
            obj[teile[-1]] = int(x) if x == int(x) and not re.search(r"[.,]\d", roh) else x
        except ValueError:
            obj[teile[-1]] = roh
        return
    if isinstance(alt, bool):
        wert = roh.lower() in ("1", "true", "ja", "on")
    elif isinstance(alt, int):
        wert = int(round(vm.zahl(roh))) if roh else 0
    elif isinstance(alt, float):
        wert = vm.zahl(roh) if roh else 0.0
    else:
        wert = roh
    obj[teile[-1]] = wert


FELDER_KI = [("ki.aktiv", "KI-Aufgabe von Home Assistant nutzen"), ("ki.entity", "KI-Entität (leer = Standard)")]
FELDER_SENSOREN = [("sensoren.aktiv", "Sensoren an Home Assistant liefern"), ("sensoren.praefix", "Präfix der Entitäten")]
FELDER_ERINNERUNG = [("erinnerungen.benachrichtigung", "Benachrichtigung (leer, «persistent» oder notify.…)"),
                     ("erinnerungen.steuererklaerung_frist", "Frist Steuererklärung (MM-TT, leer = Kanton)"),
                     ("erinnerungen.fristerstreckung", "Fristerstreckung bis (MM-TT)")]


def _gruppe_name(k: dict, pfad: str) -> str:
    m = re.match(r"personen\.(\d+)\.", pfad)
    if m and int(m.group(1)) < len(k["personen"]):
        return f'{k["personen"][int(m.group(1))].get("name") or "Person"}: '
    m = re.match(r"steuern\.personen\.(\d+)\.", pfad)
    if m:
        liste = (k.get("steuern") or {}).get("personen") or []
        j = int(m.group(1))
        return "Steuern: "
    return {"haushalt": "Haushalt: ", "annahmen": "Haushalt: ", "steuern": "Steuern: ", "wohnen": "Wohnen: "}.get(
        pfad.split(".")[0], "")


def konkubinat(k: dict) -> bool:
    return k["haushalt"].get("zivilstand", "verheiratet") != "verheiratet" and len(k["personen"]) > 1


def felder_steuern(k: dict) -> list[tuple]:
    """Verheiratet: Werte des Haushalts; Konkubinat: pro Person (eigene Steuererklärung)."""
    if not konkubinat(k):
        return FELDER_STEUERN
    pro_person = [p for p, _ in FELDER_STEUERN if p not in ("steuern.steuerbar_vermoegen", "steuern.vermoegenssteuer",
                                                            "steuern.gemeindesteuerfuss")]
    felder = [("steuern.gemeindesteuerfuss", "Gemeindesteuerfuss % der Staatssteuer (gleiche Gemeinde)")]
    for j, e in enumerate((k.get("steuern") or {}).get("personen") or []):
        n = str(e.get("person") or f"Person {j + 1}")
        felder += [(f"steuern.personen.{j}.{p.split('.', 1)[1]}", f"{n}: {t}") for p, t in FELDER_STEUERN if p in pro_person]
        felder += [(f"steuern.personen.{j}.steuerbar_vermoegen", f"{n}: Steuerbares Vermögen"),
                   (f"steuern.personen.{j}.vermoegenssteuer", f"{n}: Vermögenssteuer CHF (Veranlagung)")]
    return felder


def alle_felder(k: dict) -> list[tuple]:
    felder = FELDER_HAUSHALT + felder_steuern(k) + FELDER_WOHNEN + FELDER_KI + FELDER_ERINNERUNG + FELDER_SENSOREN
    for i in range(len(k["personen"])):
        felder += _felder_person(i)
    return felder


def _feld(k: dict, pfad: str, text: str) -> str:
    import pruefung
    wert = pfad_lesen(k, pfad)
    status, grund = pruefung.pruefen(k, pfad)
    titel = f'<span class="feld-titel">{licht(status, grund or am.TEXT.get(status, ""))}<span>{escape(text)}</span></span>'
    hinweis = f'<small class="feld-{status}">{escape(grund)}</small>' if grund and status in (am.ROT, am.GELB) else ""
    fid = "f-" + pfad.replace(".", "-")
    if isinstance(wert, bool):
        return (f'<label id="{fid}">{titel}<select name="{pfad}"><option value="ja"{" selected" if wert else ""}>ja</option>'
                f'<option value="nein"{"" if wert else " selected"}>nein</option></select>{hinweis}</label>')
    modus = ' inputmode="decimal"' if isinstance(wert, (int, float)) else ""
    return (f'<label id="{fid}">{titel}<input name="{pfad}" value="{escape(str(wert if wert is not None else ""))}"{modus}>'
            f'{hinweis}</label>')


def einstellungen(k: dict, db) -> str:
    def gruppe(titel, felder, anker):
        knopf = (f'<div class="zeile"><button name="bereich" value="{anker}">Speichern</button></div>')
        if anker.startswith("person"):                 # lange Personen-Karte: Abschnitte, nur der erste offen
            abschnitte: dict[str, list] = {}
            for p, t in felder:
                teil_ = p.split(".")[2] if p.count(".") >= 2 else ""
                abschnitte.setdefault(PERSON_ABSCHNITTE.get(teil_, "Person und Lohn"), []).append((p, t))
            inhalt = "".join(
                f'<details class="abschnitt"{" open" if i_ == 0 else ""}><summary>{escape(n_)}</summary>'
                f'<div class="felder">{"".join(_feld(k, p, t) for p, t in ff)}</div></details>'
                for i_, (n_, ff) in enumerate(sorted(abschnitte.items(), key=lambda x: PERSON_REIHE.index(x[0]))))
            return f'<div id="b-{anker}">' + karte(titel, inhalt + knopf) + "</div>"
        return (f'<div id="b-{anker}">' + karte(titel, '<div class="felder">' + "".join(_feld(k, p, t) for p, t in felder)
                                                + "</div>" + knopf) + "</div>")

    import pruefung
    zf = pruefung.zusammenfassung(k, alle_felder(k))
    kpis = '<div class="kpis">' + "".join([
        kpi(str(len(zf[am.GRUEN])), "Werte plausibel", "gut", am.GRUEN),
        kpi(str(len(zf[am.GELB])), "prüfen", "", am.GELB if zf[am.GELB] else am.GRUEN),
        kpi(str(len(zf[am.ROT])), "fehlen oder falsch", "schlecht" if zf[am.ROT] else "", am.ROT if zf[am.ROT] else am.GRUEN),
        kpi(str(len(zf[am.GRAU])), "optional bzw. leer"),
    ]) + "</div>"

    def liste_(status):
        return "".join(f'<li>{licht(status)}<a href="einstellungen#f-{p_.replace(".", "-")}">{escape(_gruppe_name(k, p_))}'
                       f'{escape(t)}</a> – {escape(g)}</li>' for p_, t, g in zf[status])
    offen = ""
    if zf[am.ROT] or zf[am.GELB]:
        offen = karte("Zu prüfen", f'<ul class="hinweise">{liste_(am.ROT)}{liste_(am.GELB)}</ul>'
                      '<p class="leise">Grün: plausibel · Gelb: wahrscheinlich falsch, veraltet oder fehlt (gerechnet wird '
                      'trotzdem) · Rot: wichtiger Wert fehlt oder ist unmöglich · Grau: optional bzw. Standard.</p>')
    zu_trennen = [p["name"] for p in k["personen"] if not p.get("nachname") and len(str(p.get("name") or "").split()) > 1
                  and not str(p.get("name")).split()[-1].isdigit()]
    trennen = ""
    if zu_trennen:
        vorschau = ", ".join(f"«{escape(n)}» → {escape(konfig.namen_trennen(n)[0])} · {escape(konfig.namen_trennen(n)[1])}"
                             for n in zu_trennen)
        trennen = karte("Vor- und Nachname", (
            '<p>In der App reicht der Vorname; Verfügungen, Verträge und Schreiben brauchen den vollen Namen. Die App kann '
            f'die Namen aufteilen: {vorschau}. Konten, Verträge, Dokumente, Verfügungen und Checklisten werden dabei '
            'nachgeführt.</p><form method="post" action="einstellungen/namen_trennen" class="zeile">'
            '<button>Namen aufteilen</button></form><p class="leise">Doppelte Nachnamen ohne Bindestrich danach unter der '
            'Person korrigieren.</p>'))
    teile = [gruppe("Haushalt", FELDER_HAUSHALT, "haushalt")]
    for i, p in enumerate(k["personen"]):
        teile.append(gruppe(p.get("name") or f"Person {i + 1}", _felder_person(i), f"person{i}"))
    teile += [gruppe("Steuern (aus der letzten Veranlagung)" + (" – pro Person, Konkubinat" if konkubinat(k) else ""),
                     felder_steuern(k), "steuern"),
              gruppe("Wohnen", FELDER_WOHNEN, "wohnen"),
              gruppe("KI (optional, z. B. für Dokumente und Berater)", FELDER_KI, "ki"),
              gruppe("Erinnerungen", FELDER_ERINNERUNG, "erinnerungen")]
    # Leiste unten, sobald etwas geändert ist; Warnung beim Verlassen ohne Speichern
    leiste = ('<div class="speicherleiste" id="speicherleiste" hidden><span>Ungespeicherte Änderungen</span>'
              '<button>Speichern</button></div>')
    skript = """<script>(function(){var f=document.getElementById('einstellungen-form');if(!f)return;
var l=document.getElementById('speicherleiste'),geaendert=false;
function an(){if(!geaendert){geaendert=true;l.hidden=false}}
f.addEventListener('input',an);f.addEventListener('change',an);
f.addEventListener('submit',function(){geaendert=false});
addEventListener('beforeunload',function(e){if(geaendert){e.preventDefault();e.returnValue=''}})})();</script>"""
    # «Namen aufteilen» hat ein eigenes Formular – darf nicht im grossen Formular stecken
    formular = (kpis + trennen + offen + '<form method="post" action="einstellungen" id="einstellungen-form">' + "".join(teile)
                + leiste + "</form>" + skript)
    weiter = ('<p class="leise">Sensoren, Import-Ordner, Dokumente neu sichten, YAML und Sicherung: Reiter '
              '<a href="daten">Daten &amp; Import</a>.</p>')
    return formular + weiter


def _sichern_html() -> str:
    return """<form method="post" action="einstellungen/import" enctype="multipart/form-data">
<div class="zeile"><a class="knopf zweit" href="export">finanz.yaml herunterladen</a>
<input type="file" name="datei" accept=".yaml,.yml" required style="max-width:300px"><button>YAML importieren</button></div>
<p class="leise">Die vorherige Fassung wird als finanz.yaml.bak gesichert. Alle Daten liegen im
Konfigurationsordner der App und sind im Home-Assistant-Backup enthalten.</p></form>"""


def _importordner_html() -> str:
    return f"""<form method="post" action="einstellungen/importordner">
<p>Persönliche Daten gehören nicht ins GitHub-Repository. Kopiere sie stattdessen (z. B. mit Samba, dem File editor oder
Studio Code Server) in den Ordner <code>/addon_configs/…_finanz/import/</code> – in der App ist das <code>/config/import/</code>.
Die App liest den Ordner beim Start und mit diesem Knopf ein und verschiebt erledigte Dateien nach <code>import/erledigt/</code>.</p>
<ul class="hinweise"><li><code>finanz.yaml</code> – ersetzt die ganze Konfiguration (vorherige Fassung wird gesichert)</li>
<li><code>vermoegen*.csv</code> – Konten und Saldi · <code>bank*.csv</code>, <code>konto*.csv</code> – Kontoauszüge aus dem
E-Banking (auch camt.053 als <code>bank*.xml</code>, <code>camt*.zip</code>) · <code>versicherungen*.csv</code> – Versicherungsliste</li>
<li><code>versicherung*.pdf</code> oder <code>police*.pdf</code> – Verträge · <code>steuer*.pdf</code> oder
<code>veranlagung*.pdf</code> – Steuerdokumente · <code>steuerauszug*.xml</code> oder <code>.pdf</code> – E-Steuerauszug der Bank · übrige <code>*.pdf</code> – Vorsorgedokumente</li></ul>
<div class="zeile"><button>Import-Ordner jetzt einlesen</button></div></form>"""


def daten(k: dict, db) -> str:
    """Reiter «Daten & Import» der Einstellungen: Sensoren, Import-Ordner, Dokumente neu sichten, YAML, Sichern."""
    import konfig as _k  # noqa: F401
    text = escape(yaml.safe_dump(k, allow_unicode=True, sort_keys=False))
    sensoren_felder = ('<form method="post" action="einstellungen" id="b-sensoren">'
                       + karte("Sensoren in Home Assistant", '<div class="felder">'
                               + "".join(_feld(k, p, t) for p, t in FELDER_SENSOREN) + "</div>"
                               '<div class="zeile"><button name="bereich" value="sensoren">Speichern</button></div>')
                       + "</form>")
    experte = f"""<details><summary>Alles als YAML bearbeiten (Kinder, PK-Einkäufe, Kennzahlen, Personen hinzufügen/entfernen)</summary>
<form method="post" action="einstellungen/yaml"><textarea name="yaml" spellcheck="false" aria-label="Konfiguration als YAML">{text}</textarea>
<div class="zeile"><button>YAML speichern</button></div></form></details>"""
    return (sensoren_felder + sensoren_karte(k) + sichtung_karte(db) + karte("Import-Ordner", _importordner_html())
            + karte("Experte", experte) + karte("Sichern und übertragen", _sichern_html()))


# ---------------------------------------------------------------- Versicherungen



def versicherungen(k: dict, db) -> str:
    heute = date.today()
    vertraege = vi.alle(db)
    pr = vi.praemien(vertraege)
    termine = vi.kuendigungstermine(vertraege, heute)
    naechster = termine[0] if termine else None
    kpis = "".join([
        kpi(str(len(vertraege)), "Verträge"),
        kpi(chf(pr["total"]), f"Prämien pro Jahr · {chf(pr['monat'])}/Monat"),
        kpi(naechster.kuendigen_bis.strftime("%d.%m.%Y") if naechster else "–",
            "Nächste Kündigungsfrist" + (f" ({escape(naechster.vertrag['versicherer'] or vi.SPARTEN[naechster.vertrag['sparte']])})" if naechster else ""),
            "warn" if naechster and (naechster.kuendigen_bis - heute).days <= 30 else "",
            am.termin_status((naechster.kuendigen_bis - heute).days) if naechster else ""),
    ])
    hochladen = """<form method="post" action="versicherungen/hochladen" enctype="multipart/form-data">
<p class="leise">Policen, Offerten oder Prämienrechnungen als PDF hochladen (mehrere möglich). Die App liest Versicherer,
Sparte, Prämie, Daten, Fristen und Summen aus; alles lässt sich danach korrigieren. Gescannte PDFs ohne Text bitte von Hand ergänzen.</p>
<div class="zeile"><input type="file" name="datei" accept=".pdf,.txt,application/pdf" multiple required style="max-width:360px">
<button>Hochladen und analysieren</button></div></form>"""
    liste_import = """<form method="post" action="versicherungen/liste" enctype="multipart/form-data">
<p class="leise">Policen ohne PDF als CSV: <code>Versicherung;Anbieter;Betrag</code>, optional <code>Person;Police;Beginn;Ablauf;Summe;Notiz</code>.
Die Sparte wird aus der Bezeichnung erkannt (z. B. «Hausrat», «Tod Person 1», «Invaliden Person 2»).</p>
<div class="zeile"><input type="file" name="datei" accept=".csv,text/csv" required style="max-width:360px"><button>Importieren</button></div></form>"""
    if not vertraege:
        return f'<div class="kpis">{kpis}</div>' + '<div class="raster">' + karte("Verträge hochladen", hochladen) + karte(
            "Liste importieren", liste_import) + "</div>" + karte("Deckungscheck", _deckung(k, [])) + krankenkasse_karte(k, db) + kassenvergleich_karte(k, db) + risiko_karte(k, [])
    zeilen = []
    for v in vertraege:
        t = vi.naechster_termin(v, heute)
        if v["datei"]:
            ts, tt = text_status(v["text"])
            original = f'<a href="versicherungen/{v["id"]}/datei" title="{escape(v["dateiname"])}">PDF öffnen</a>'
        else:
            ts, tt, original = am.GRAU, "kein Dokument (aus Liste erfasst)", '<span class="leise">kein PDF</span>'
        original = f'<span class="text-original">{licht(ts, tt)} {original}</span>'
        zeilen.append([
            auswahl_zelle(f"v:{v['id']}"),
            f'<a href="versicherungen/{v["id"]}">{escape(v["versicherer"] or v["dateiname"])}</a>',
            escape(vi.SPARTEN.get(v["sparte"], v["sparte"])), escape(v["person"] or "–"),
            (licht(am.termin_status((t.kuendigen_bis - heute).days)) + t.kuendigen_bis.strftime("%d.%m.%Y")) if t else "–",
            chf(v["praemie_jahr"]),
            original,
            loesch_knopf(f"v:{v['id']}", f"Vertrag {v['versicherer'] or v['dateiname']} löschen?"),
        ])
    zeilen.append(["", "<b>Total</b>", "", "", "", f"<b>{chf(pr['total'])}</b>", "", ""])
    liste = loesch_form(tabelle(["", "Versicherer", "Sparte", "Person", "Kündigen bis", "Prämie/Jahr", "Text · Original", ""],
                                zeilen, zahlen_ab=5, filter=True), "versicherungen", "v",
                        "Alle Verträge löschen? Verträge und Dateien werden endgültig entfernt.")
    liste += sichtung_knopf("versicherungen")
    ohne_text = [v for v in vertraege if v["datei"] and text_status(v["text"])[0] == am.ROT]
    if ohne_text:
        liste += (f'<p class="leise">{licht(am.ROT, "kein Text")} Bei {len(ohne_text)} Vertrag/Verträgen wurde kein Text '
                  'gefunden (gescanntes PDF) – Werte dort von Hand prüfen oder ein PDF mit Texterkennung hochladen.</p>')
    termin_zeilen = [[licht(am.termin_status((t.kuendigen_bis - heute).days), f"noch {(t.kuendigen_bis - heute).days} Tage")
                      + t.kuendigen_bis.strftime("%d.%m.%Y"), t.wirksam_auf.strftime("%d.%m.%Y"),
                      escape(t.vertrag["versicherer"] or t.vertrag["dateiname"]), escape(t.grund)] for t in termine[:8]]
    termin_html = tabelle(["Kündigen bis", "wirksam auf", "Vertrag", "Grundlage"], termin_zeilen, zahlen_ab=9) + (
        '<p class="leise">Ohne Datum im Vertrag wird keine Frist berechnet. Massgebend sind Police und AVB; '
        'die Kündigung muss vor Fristende beim Versicherer eintreffen.</p>')
    sparten = (dg.balken_liste([(vi.SPARTEN.get(s, s), w) for s, w in pr["nach_sparte"].items()])
               if pr["total"] else '<p class="leer">Noch keine Prämien.</p>')
    # Reihenfolge: Liste → direkt darunter hinzufügen → Fristen und Prämien → Analysen
    return (f'<div class="kpis">{kpis}</div>' + karte("Verträge", liste)
            + '<div class="raster">' + karte("Verträge hochladen", hochladen, True, "Policen als PDF")
            + karte("Liste importieren", liste_import, True) + "</div>"
            + '<div class="raster">' + karte("Kündigungstermine", termin_html) + karte("Prämien nach Sparte", sparten, True)
            + "</div>"
            + karte("Deckungscheck", _deckung(k, vertraege))
            + krankenkasse_karte(k, db) + kassenvergleich_karte(k, db) + risiko_karte(k, vertraege))


def _deckung(k: dict, vertraege: list[dict]) -> str:
    zeilen = []
    for status, thema, text in vi.deckungscheck(k, vertraege):
        zeilen.append(f'<li class="deckung">{licht(am.deckung_status(status))}<b>{escape(thema)}:</b> {escape(text)}</li>')
    return f'<ul class="hinweise ohne">{"".join(zeilen)}</ul>'


def versicherung(k: dict, db, vid: int) -> str:
    v = vi.einer(db, vid)
    if not v:
        raise ValueError("Vertrag nicht gefunden.")
    personen = _personen_optionen(k, v["person"])
    sparten = "".join(f'<option value="{s}"{" selected" if s == v["sparte"] else ""}>{escape(n)}</option>'
                      for s, n in vi.SPARTEN.items())

    def feld(name, text, typ="text"):
        wert = v[name]
        if typ == "date" or name in ("versicherer", "police", "notiz"):
            pass
        elif isinstance(wert, float):
            wert = f"{wert:.2f}".rstrip("0").rstrip(".")
        return f'<label>{escape(text)}<input name="{name}" type="{typ}" value="{escape(str(wert))}"></label>'

    # Leistungen bei Invalidität / Erwerbsunfähigkeit – offen bei passenden Sparten oder wenn schon Werte da sind
    iv_werte = any(v.get(f) for f in vi.IV_FELDER)
    ursache = "".join(f'<option{" selected" if o == (v.get("iv_ursache") or "") else ""}>{escape(o)}</option>'
                      for o in vi.IV_URSACHEN)
    befreiung = (f'<label>Prämienbefreiung bei Invalidität<select name="iv_beitragsbefreiung">'
                 f'<option value="0"{"" if v.get("iv_beitragsbefreiung") else " selected"}>nein / unbekannt</option>'
                 f'<option value="1"{" selected" if v.get("iv_beitragsbefreiung") else ""}>ja</option></select></label>')

    def iv_feld(name, text, hilfe=""):
        w = v.get(name) or ""
        if isinstance(w, float):
            w = f"{w:.2f}".rstrip("0").rstrip(".")
        return (f'<label>{escape(text)}<input name="{name}" inputmode="decimal" value="{escape(str(w or ""))}"'
                f'{f" placeholder=\"{escape(hilfe)}\"" if hilfe else ""}></label>')
    iv_teil = (f'<details class="iv-teil"{" open" if iv_werte or v["sparte"] in vi.IV_SPARTEN else ""}>'
               '<summary>Leistungen bei Invalidität bzw. Erwerbsunfähigkeit</summary><div class="felder">'
               + iv_feld("iv_rente_jahr", "Rente pro Jahr CHF", "z. B. 24000 (monatlich × 12)")
               + iv_feld("iv_kapital", "Invaliditätskapital CHF (einmalig)")
               + iv_feld("iv_wartefrist_monate", "Wartefrist (Monate)", "z. B. 24 (720 Tage)")
               + iv_feld("iv_bis_alter", "Rente bis Alter", "z. B. 65")
               + f'<label>Ursache<select name="iv_ursache">{ursache}</select></label>'
               + iv_feld("iv_grad_min", "Leistung ab Invaliditätsgrad %", "z. B. 25")
               + befreiung + '</div><p class="leise">Die Rente fliesst in «Risiko Invalidität und Tod» ein (Spalte '
               '«Extern»), sofern in den Einstellungen kein eigener Wert steht. Leere Felder füllt das Neu-Sichten aus dem '
               'Vertragstext.</p></details>')
    unfall = (f'<label>Unfall eingeschlossen<select name="unfall_eingeschlossen">'
              f'<option value="0"{"" if v["unfall_eingeschlossen"] else " selected"}>nein</option>'
              f'<option value="1"{" selected" if v["unfall_eingeschlossen"] else ""}>ja</option></select></label>')
    formular = f"""<form method="post" action="versicherungen/{vid}"><div class="felder">
<label>Sparte<select name="sparte">{sparten}</select></label>
{feld("versicherer", "Versicherer")}{feld("police", "Police-Nr.")}
<label>Person<select name="person">{personen}</select></label>
{feld("praemie_jahr", "Prämie pro Jahr CHF")}{feld("beginn", "Beginn", "date")}{feld("ablauf", "Ablauf", "date")}
{feld("kuendigungsfrist_monate", "Kündigungsfrist (Monate)")}{feld("franchise", "Franchise CHF")}
{feld("selbstbehalt", "Selbstbehalt CHF")}{feld("summe", "Versicherungssumme CHF")}{unfall}
</div>{iv_teil}<label style="margin-top:10px">Notiz<input name="notiz" value="{escape(v["notiz"])}"></label>
<div class="zeile"><button>Speichern</button><a class="knopf zweit" href="versicherungen/{vid}/datei">Original öffnen</a></div></form>"""
    t = vi.naechster_termin(v, date.today())
    termin = (f'<p>Nächste Kündigung: bis <b>{t.kuendigen_bis.strftime("%d.%m.%Y")}</b>, wirksam auf '
              f'{t.wirksam_auf.strftime("%d.%m.%Y")} – {escape(t.grund)}</p>') if t else \
        '<p class="leise">Für eine Kündigungsfrist Beginn oder Ablauf erfassen.</p>'
    quelle = {"muster": "automatisch erkannt – bitte prüfen", "ohne Text": "kein Text im PDF (gescannt?) – Werte von Hand erfassen",
              "ki": "per KI ausgelesen – bitte prüfen", "hand": "von Hand bearbeitet"}.get(v["quelle"], v["quelle"])
    ki = ""
    if k.get("ki", {}).get("aktiv"):
        ki = (f'<form method="post" action="versicherungen/{vid}/ki"><div class="zeile"><button class="zweit">'
              'Mit KI auslesen</button><span class="leise">Sendet den Vertragstext an die in Home Assistant '
              'konfigurierte KI-Aufgabe.</span></div></form>')
    text = escape(v["text"][:20000]) or "Kein Text gefunden."
    loeschen = (f'<form method="post" action="versicherungen/{vid}/loeschen" onsubmit="return confirm(\'Vertrag und Datei löschen?\')">'
                '<button class="zweit">Vertrag löschen</button></form>')
    return (karte(f"{v['versicherer'] or v['dateiname']} · {vi.SPARTEN.get(v['sparte'], v['sparte'])}",
                  f'<p class="leise">{escape(v["dateiname"])} · {escape(quelle)}</p>' + termin + formular + ki)
            + text_karte(v["text"], bool(k.get("ki", {}).get("aktiv")))
            + '<p><a href="versicherungen">← alle Verträge</a></p>' + loeschen)


def _personen_optionen(k: dict, aktuell: str) -> str:
    namen = vi._personen_namen(k)
    if aktuell and not any(vi.gleiche_person(n, aktuell) for n in namen):
        namen = [aktuell] + namen
    opts = ['<option value="">Haushalt</option>']
    for n in namen:
        sel = " selected" if aktuell and vi.gleiche_person(n, aktuell) else ""
        opts.append(f'<option{sel}>{escape(n)}</option>')
    return "".join(opts)


# ---------------------------------------------------------------- Ausgelesener Text

def text_status(text: str | None) -> tuple[str, str]:
    """Ampel für den aus der Datei gelesenen Text: rot ohne Text (gescannt), gelb bei sehr wenig Text."""
    n = len((text or "").strip())
    if n == 0:
        return am.ROT, "kein Text gefunden"
    if n < 200:
        return am.GELB, f"nur {n} Zeichen Text"
    return am.GRUEN, f"{n:,} Zeichen Text".replace(",", "'")


def text_karte(text: str | None, ki_aktiv: bool) -> str:
    s_, t = text_status(text)
    hinweis = ""
    if s_ != am.GRUEN:
        hinweis = ('<p class="hinweis-text">' + licht(s_, t) + " "
                   + ("Kein Text in der Datei gefunden – " if s_ == am.ROT else "Sehr wenig Text gefunden – ")
                   + "vermutlich ein gescanntes Bild. Werte oben von Hand eintragen, "
                   + ("mit KI auslesen lassen " if ki_aktiv else "")
                   + "oder die Datei mit Texterkennung (OCR, z. B. «Als PDF mit Text sichern» im Scanner) neu hochladen.</p>")
    inhalt = escape((text or "")[:20000]) or "Kein Text gefunden."
    return (f'<section class="karte"><h2>{licht(s_, t)} Ausgelesener Text</h2>{hinweis}'
            f'<details><summary>anzeigen ({escape(t)})</summary><pre class="text">{inhalt}</pre></details></section>')


# ---------------------------------------------------------------- Vorsorgedokumente

def vorsorge_dokumente_karte(k: dict, db) -> str:
    doks = dk.alle(db)
    zeilen = [[auswahl_zelle(f"d:{d['id']}"),
               f'{licht(*text_status(d.get("text")))} <a href="vorsorge/dokument/{d["id"]}">{escape(d["dateiname"])}</a>',
               escape(dk.TYPEN.get(d["typ"], d["typ"])),
               escape(d["person"] or "–"), escape(d["stichtag"] or "–"), str(len(d["werte"])),
               licht(am.GRUEN, "übernommen") if d["uebernommen"] else licht(am.GELB, "noch nicht übernommen"),
               loesch_knopf(f"d:{d['id']}", f"{d['dateiname']} löschen?")] for d in doks]
    liste = (loesch_form(tabelle(["", "Dokument", "Art", "Person", "Stichtag", "Werte", "übernommen", ""], zeilen,
                                 zahlen_ab=5, filter=True),
                         "vorsorge", "d", "Alle Vorsorgedokumente löschen? Dokumente und Dateien werden endgültig entfernt.")
             + sichtung_knopf("vorsorge")) if doks else ""
    form = """<form method="post" action="vorsorge/hochladen" enctype="multipart/form-data">
<p class="leise">Vorsorgeausweis der Pensionskasse, 3a-Auszug oder IK-Auszug/Rentenvorausberechnung als PDF. Die App erkennt
Altersguthaben, Einkaufspotenzial, Prognose mit 65, Invaliden- und Todesfallleistungen bzw. Saldo und Beitragsjahre;
die Werte lassen sich prüfen und einer Person übernehmen.</p>
<div class="zeile"><input type="file" name="datei" accept=".pdf,.txt,application/pdf" multiple required style="max-width:360px">
<button>Hochladen und analysieren</button></div></form>"""
    return karte("Vorsorgedokumente", liste + form)


def vorsorge_dokument(k: dict, db, did: int) -> str:
    d = dk.einer(db, did)
    if not d:
        raise ValueError("Dokument nicht gefunden.")
    typen = "".join(f'<option value="{t}"{" selected" if t == d["typ"] else ""}>{escape(n)}</option>' for t, n in dk.TYPEN.items())
    namen = [p["name"] for p in k["personen"]]
    pers = '<option value="">– Person wählen –</option>' + "".join(
        f'<option{" selected" if vi.gleiche_person(n, d["person"]) else ""}>{escape(n)}</option>' for n in namen)
    relevante = [s for s in dk.ZIELE if s in d["werte"]] + [s for s in dk.ZIELE if s not in d["werte"]]
    zeilen = []
    for s in relevante:
        if d["typ"] in dk.WERTE_JE_TYP and s not in dk.WERTE_JE_TYP[d["typ"]]:
            continue
        beschr, ziel = dk.ZIELE[s]
        wert = d["werte"].get(s)
        aktuell = ""
        person = next((p for p in k["personen"] if vi.gleiche_person(p["name"], d["person"])), None)
        if person and ziel and ziel != "vermoegen":
            alt = pfad_lesen(person, ziel)
            aktuell = chf(alt) if isinstance(alt, (int, float)) and not isinstance(alt, bool) else ""
        haken = (f'<input type="checkbox" name="nimm_{s}" value="1" checked style="width:auto">'
                 if wert is not None and ziel else "")
        zeilen.append([haken, escape(beschr),
                       f'<input name="wert_{s}" value="{"" if wert is None else f"{wert:g}"}" inputmode="decimal" style="max-width:140px;min-width:104px">',
                       aktuell])
    quelle = {"muster": "automatisch erkannt – bitte mit dem Dokument vergleichen", "ki": "per KI ausgelesen – bitte prüfen",
              "hand": "von Hand bearbeitet", "ohne Text": "kein Text im PDF (gescannt?) – Werte von Hand eintragen"}.get(d["quelle"], d["quelle"])
    tab = tabelle(["", "Wert", "Erkannt", "Heute in den Einstellungen"], zeilen, zahlen_ab=9)
    konto_3b = ""
    if d["typ"] == "saeule3b":
        pname = next((p["name"] for p in k["personen"] if vi.gleiche_person(p["name"], d["person"])), d["person"] or "")
        vorschlag = dk.konto_3b_vorschlag(d, pname)
        bestehend = [x["name"] for x in vm.konten(db) if x["art"] == "vorsorge"]
        opts = "".join(f'<option value="{escape(n)}">' for n in bestehend)
        konto_3b = (f'<label>Konto unter «Vermögen» (Art Vorsorge 3b)<input name="konto_3b" list="konten3b" '
                    f'value="{escape(vorschlag)}"><datalist id="konten3b">{opts}</datalist></label>')
    elif d["typ"] == "saeule3a":
        import dreia
        pname = next((p["name"] for p in k["personen"] if vi.gleiche_person(p["name"], d["person"])), d["person"] or "")
        bestehend = [x["name"] for x in vm.konten(db) if x["art"] == "saeule3a"]
        opts = "".join(f'<option value="{escape(n)}">' for n in bestehend)
        konto_3b = (f'<label>3a-Konto unter «Vermögen» (leer = nur Einstellungen)<input name="konto_3a" list="konten3a" '
                    f'value="{escape(dreia.konto_vorschlag(d, pname))}"><datalist id="konten3a">{opts}</datalist></label>')
    form = f"""<form method="post" action="vorsorge/dokument/{did}"><div class="felder">
<label>Art<select name="typ">{typen}</select></label><label>Person<select name="person">{pers}</select></label>{konto_3b}</div>
{tab}<div class="zeile"><button formaction="vorsorge/dokument/{did}/uebernehmen">Ausgewählte Werte übernehmen</button>
<button class="zweit">Nur speichern</button><a class="knopf zweit" href="vorsorge/dokument/{did}/datei">Original öffnen</a></div></form>"""
    ki = ""
    if k.get("ki", {}).get("aktiv"):
        ki = (f'<form method="post" action="vorsorge/dokument/{did}/ki"><div class="zeile"><button class="zweit">Mit KI auslesen'
              '</button><span class="leise">Sendet den Text an die KI-Aufgabe von Home Assistant.</span></div></form>')
    analyse = _dokument_analyse(k, d)
    loeschen = (f'<form method="post" action="vorsorge/dokument/{did}/loeschen" onsubmit="return confirm(\'Dokument löschen?\')">'
                '<button class="zweit">Dokument löschen</button></form>')
    return (karte(f"{dk.TYPEN.get(d['typ'], d['typ'])}" + (f" · {d['anbieter']}" if d["anbieter"] else ""),
                  f'<p class="leise">{escape(d["dateiname"])} · Stichtag {escape(d["stichtag"] or "unbekannt")} · {escape(quelle)}</p>'
                  + form + ki)
            + (karte("Einschätzung", hinweisliste(analyse)) if analyse else "")
            + text_karte(d["text"], bool(k.get("ki", {}).get("aktiv")))
            + '<p><a href="vorsorge">← Vorsorge</a></p>' + loeschen)


def _dokument_analyse(k: dict, d: dict) -> list[str]:
    w, h = d["werte"], []
    person = next((p for p in k["personen"] if vi.gleiche_person(p["name"], d["person"])), None)
    if d["typ"] == "pk_ausweis":
        if w.get("einkauf_potenzial") and person:
            e = st.ersparnis_abzug(k, min(w["einkauf_potenzial"], 50000), person["name"])
            h.append(f"Ein PK-Einkauf von CHF {chf(min(w['einkauf_potenzial'], 50000))} spart rund CHF {chf(e['total'])} Steuern "
                     f"({e['total'] / min(w['einkauf_potenzial'], 50000) * 100:.0f} %). Danach 3 Jahre kein Kapitalbezug/WEF-Vorbezug.")
        if w.get("ausweis_altersrente") and w.get("ausweis_alterskapital"):
            uws = w["ausweis_altersrente"] / w["ausweis_alterskapital"] * 100
            h.append(f"Umwandlungssatz laut Prognose {uws:.2f} %"
                     + (" – unter dem BVG-Mindestsatz von 6,8 %, typisch für umhüllende Kassen." if uws < 6.8 else "."))
        if w.get("iv_rente_pk") and person and person.get("lohn_brutto"):
            h.append(f"Invalidenrente PK = {w['iv_rente_pk'] / float(person['lohn_brutto']) * 100:.0f} % des Lohns; "
                     "zusammen mit der IV-Rente der AHV ergibt sich die Absicherung (siehe «Versicherungen» → Risiko).")
        if w.get("partnerrente_pk") and k["haushalt"].get("zivilstand") != "verheiratet":
            h.append("Partnerrente: Bei Konkubinat nur, wenn die Lebenspartnerschaft der Kasse gemeldet ist.")
    elif d["typ"] == "ik_auszug" and w.get("beitragsjahre") and person:
        alter = date.today().year - vs.geburtsjahr(person)
        soll = max(0, min(44, alter - 20))
        if w["beitragsjahre"] < soll:
            h.append(f"{int(soll - w['beitragsjahre'])} mögliche Beitragslücke(n) – Lücken der letzten 5 Jahre lassen sich nachzahlen.")
    elif d["typ"] == "saeule3b":
        h.append("Säule 3b: Das Guthaben bzw. der Rückkaufswert ist als Vermögen zu versteuern (Steuerbescheinigung per 31.12.). "
                 "Prämien zählen meist nur zum allgemeinen Versicherungsabzug, der oft schon durch die Krankenkasse ausgeschöpft ist.")
        if k["haushalt"].get("zivilstand") != "verheiratet":
            h.append("Begünstigung: Bei 3b-Policen ist der Lebenspartner frei als Begünstigter einsetzbar – im Konkubinat "
                     "prüfen, ob er namentlich eingetragen ist (Nachlass-Checkliste).")
        if w.get("todesfall_3b"):
            h.append("Die Todesfallleistung ersetzt beim Übernehmen das «Todesfallkapital Policen» der Person – bei mehreren "
                     "Policen die Summe von Hand eintragen.")
    elif d["typ"] == "saeule3a" and w.get("beitrag_3a", 0) > k["kennzahlen"]["saeule3a_max"]:
        h.append("Einzahlungen über dem 3a-Maximum – Überschuss zurückfordern, er ist nicht abzugsfähig.")
    return h


# ---------------------------------------------------------------- Risiko (Invalidität, Tod)

def risiko_karte(k: dict, vertraege: list[dict] | None = None) -> str:
    ahv = vs.ahv(k, date.today().year)
    rs = vi.risiko(k, ahv, vertraege)
    zeilen = []
    for r in rs:
        zeilen.append([licht(am.iv_status(r.iv_quote) if r.lohn else am.GRAU) + escape(r.name), chf(r.iv_ahv + r.iv_kinder_ahv), chf(r.iv_pk + r.iv_kinder_pk), chf(r.iv_extern),
                       f'<b class="{"gut" if r.iv_quote >= 70 else "warn"}">{chf(r.iv_total)}</b>', f"{r.iv_quote:.0f} %"])
    iv = tabelle(["Invalidität", "IV (AHV)", "PK", "Extern", "Total/Jahr", "vom Lohn"], zeilen)
    zeilen = [[licht(am.tod_status(r.tod_kapital, r.tod_bedarf_kapital)) + escape(r.name), chf(r.tod_renten),
               chf(r.tod_kapital), chf(r.tod_bedarf_kapital)] for r in rs]
    tod = tabelle(["Tod von …", "Renten Hinterbliebene/Jahr", "Todesfallkapital", "Richtwert Kapital"], zeilen)
    hinweise = [x for r in rs for x in r.hinweise]
    return karte("Risiko Invalidität und Tod", iv + tod + hinweisliste(sorted(set(hinweise), key=hinweise.index))
                 + '<p class="leise">IV-Rente ≈ Altersrente der AHV ohne 13. Rente (bzw. «AHV-Invalidenrente/Monat laut '
                   'Vorausberechnung» aus den Einstellungen), Kinderrenten 40 %. PK-Leistungen aus den '
                   'Einstellungen bzw. dem Vorsorgeausweis; «Extern» aus den Einstellungen oder – wenn dort 0 – aus den '
                   'Invaliditätsrenten der hochgeladenen Policen (laufend, der Person zugeordnet).</p>')


# ---------------------------------------------------------------- Anlageberater

def berater(k: dict, db) -> str:
    profile = br.profile(k)
    situation = escape((k.get("berater") or {}).get("situation") or "")
    sit = f"""<form method="post" action="berater/situation"><label>Unsere Situation und Ziele (bleibt im Home Assistant)
<textarea name="situation" style="min-height:220px;font-family:inherit;font-size:14px">{situation}</textarea></label>
<div class="zeile"><button class="zweit">Speichern</button></div></form>"""
    opts = "".join(f'<option value="{escape(p["id"])}">{escape(p["name"])}</option>' for p in profile)
    ki_aktiv = k.get("ki", {}).get("aktiv")
    fragen = f"""<form method="post" action="berater/fragen"><div class="felder">
<label>Berater<select name="profil">{opts}</select></label></div>
<label style="margin-top:10px">Frage (optional)<textarea name="frage" style="min-height:90px;font-family:inherit;font-size:14px"
placeholder="z. B. Wie erreichen wir bis zur Fälligkeit eine Amortisation von 600'000–800'000? Lohnt sich ein PK-Einkauf?"></textarea></label>
<div class="zeile"><button>{"Beratung anfragen" if ki_aktiv else "Auftrag erstellen"}</button>
<span class="leise">{"Geht an die KI-Aufgabe von Home Assistant." if ki_aktiv else "KI unter Einstellungen → YAML (ki.aktiv) einschalten oder den Auftrag kopieren."}</span></div></form>"""
    a = br.amortisation(k, db)
    amort = _amortisation_html(a) if a else '<p class="leise">Für das Szenario unter Wohnen die Fälligkeit der Hypothek erfassen.</p>'
    liste = br.alle(db)
    zeilen = [[f'<a href="berater/{b["id"]}">{escape(b["datum"][:16].replace("T", " "))}</a>', escape(b["profil"]),
               escape((b["frage"] or "Gesamtbeurteilung")[:80]), licht(am.GRUEN, "beantwortet") + "beantwortet" if b["antwort"] else licht(am.GELB, "offen") + "offen"] for b in liste]
    verlauf = tabelle(["Datum", "Berater", "Frage", "Antwort"], zeilen, zahlen_ab=9) if liste else '<p class="leise">Noch keine Beratungen.</p>'
    return ('<div class="raster">' + karte("Situation", sit) + karte("Berater fragen", fragen) + "</div>"
            + karte("Bisherige Beratungen", verlauf)
            + '<details class="karte"><summary>Amortisations-Szenario (geht als Fakt an die Berater; bearbeiten unter '
              '<a href="wohnen">Wohnen</a>)</summary>' + amort + "</details>"
            + '<p class="leise">Die Berater sind KI-Profile, keine zugelassenen Anlageberater. Ergebnisse kritisch prüfen.</p>')


def _amortisation_html(a) -> str:
    z = [["Liquide Mittel heute (ohne nicht anzutastende Arten)", chf(a.liquiditaet_heute)],
         [f"Sparen bis {a.faellig.strftime('%m.%Y')} ({a.monate} Monate)", chf(a.sparen)]]
    z += [[f"Verpfändet: {escape(n)}", chf(w)] for n, w in a.zeilen]
    z += [["− Steuer beim Bezug der verpfändeten Vorsorge", chf(-a.steuer_bezug)],
          ["− Geplante PK-Einkäufe (nach Steuerersparnis)", chf(-a.einkaeufe)],
          ["− Notreserve", chf(-a.reserve)],
          ["<b>Verfügbar bei Fälligkeit</b>", f"<b>{chf(a.verfuegbar)}</b>"],
          [licht(am.amortisation_status(a.verfuegbar, a.ziel)) + f"Ziel {chf(a.ziel)} – {chf(a.maximal)}", f'<b class="{"gut" if a.verfuegbar >= a.ziel else "schlecht"}">'
                                                    f'{chf(a.moeglich)} möglich</b>'],
          ["Hypothek danach", chf(a.hypothek_danach)]]
    return tabelle(["Position", "CHF"], z) + hinweisliste(a.hinweise)


def beratung(k: dict, db, bid: int) -> str:
    b = br.eine(db, bid)
    if not b:
        raise ValueError("Beratung nicht gefunden.")
    antwort = (f'<div class="antwort">{_absatz(b["antwort"])}</div>' if b["antwort"] else
               '<p class="leise">Noch keine Antwort. Auftrag unten kopieren, in deinen KI-Assistenten einfügen und die Antwort hier speichern.</p>')
    einfuegen = f"""<form method="post" action="berater/{bid}/antwort"><label>Antwort einfügen bzw. bearbeiten
<textarea name="antwort" style="min-height:{160 if b['antwort'] else 260}px;font-family:inherit;font-size:14px">{escape(b['antwort'])}</textarea></label>
<div class="zeile"><button class="zweit">Antwort speichern</button></div></form>"""
    auftrag = f"""<details{"" if b["antwort"] else " open"}><summary>Auftrag anzeigen</summary>
<textarea readonly id="auftrag" style="min-height:300px">{escape(b['auftrag'])}</textarea>
<div class="zeile"><button type="button" class="zweit" data-kopieren="auftrag">Kopieren</button></div></details>"""
    loeschen = (f'<form method="post" action="berater/{bid}/loeschen" onsubmit="return confirm(\'Beratung löschen?\')">'
                '<button class="zweit">Löschen</button></form>')
    return (karte(f"{b['profil']} · {b['datum'][:16].replace('T', ' ')}",
                  (f'<p><b>Frage:</b> {escape(b["frage"])}</p>' if b["frage"] else "") + antwort)
            + karte("Auftrag und Antwort", auftrag + einfuegen) + '<p><a href="berater">← Anlageberater</a></p>' + loeschen)


def _absatz(text: str) -> str:
    """Sehr einfache Darstellung von Markdown: Überschriften, Listen, fett, Absätze."""
    import re as _re
    html, liste = [], False
    for zeile in text.splitlines():
        z = escape(zeile.rstrip())
        z = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", z)
        if liste and z.startswith("  ") and z.strip() and not _re.match(r"^\s*([-*•]|\d+\.)\s+", z):
            html[-1] = html[-1][:-5] + " " + z.strip() + "</li>"      # Fortsetzung des Listenpunkts
            continue
        if _re.match(r"^\s*([-*•]|\d+\.)\s+", z):
            if not liste:
                html.append("<ul>")
                liste = True
            html.append("<li>" + _re.sub(r"^\s*([-*•]|\d+\.)\s+", "", z) + "</li>")
            continue
        if liste:
            html.append("</ul>")
            liste = False
        if _re.match(r"^#{1,6}\s", z):
            html.append("<h3>" + _re.sub(r"^#{1,6}\s", "", z) + "</h3>")
        elif z.strip():
            html.append(f"<p>{z}</p>")
    if liste:
        html.append("</ul>")
    return "".join(html)


# ---------------------------------------------------------------- Status, Protokoll, Änderungen

def statuszeile(k: dict, db) -> str:
    import konfig
    import meta
    chips = []
    letzter = db.execute("SELECT MAX(datum) FROM saldi").fetchone()[0]
    if letzter:
        alter = (date.today() - date.fromisoformat(letzter)).days
        chips.append(("gut" if alter <= 45 else "warn", f"Saldi vom {date.fromisoformat(letzter).strftime('%d.%m.%Y')}"))
    else:
        chips.append(("warn", "Noch keine Saldi"))
    if not vi.alle(db):
        chips.append(("warn", "Noch keine Verträge"))
    todo = konfig.konfig_pfad().read_text(encoding="utf-8").count("TODO") if konfig.konfig_pfad().exists() else 0
    if todo:
        chips.append(("warn", f"{todo} offene TODO in der Konfiguration"))
    imp = konfig.datenordner() / "import"
    wartend = [p for p in imp.iterdir() if p.is_file()] if imp.exists() else []
    if wartend:
        chips.append(("warn", f"{len(wartend)} Datei(en) im Import-Ordner"))
    n = _warnungen_heute()
    if n:
        chips.append(("warn", f"{n} Warnung{'' if n == 1 else 'en'} heute"))
    ziele = {"Saldi": "vermoegen#t-erfassen", "Noch keine Saldi": "vermoegen#t-erfassen",
             "Noch keine Verträge": "versicherungen#t-import", "offene TODO": "einstellungen", "Import-Ordner": "daten",
             "Warnung": "protokoll"}
    def ziel(t):
        return next((z for w, z in ziele.items() if w in t), "")
    html = "".join((f'<a class="chip {c}" href="{ziel(t)}">{escape(t)}</a>' if ziel(t) and c == "warn"
                    else f'<span class="chip {c}">{escape(t)}</span>') for c, t in chips)
    return f'<div class="status-zeile">{html}</div>'


def protokoll(k: dict, db, stufe: str = "INFO") -> str:
    import konfig
    import meta
    eintraege = meta.protokoll(konfig.datenordner() / "finanz.log", stufe)
    auswahl = "".join(f'<option{" selected" if s == stufe else ""}>{s}</option>' for s in meta.STUFEN[:4])
    filter_ = f"""<form method="get" action="protokoll" data-status="Protokoll wird geladen …"><div class="zeile">
<label style="flex:0 1 200px">Ab Stufe<select name="stufe" onchange="this.form.submit()">{auswahl}</select></label>
<a class="knopf zweit" href="protokoll.log">Protokoll herunterladen</a></div></form>"""
    if not eintraege:
        return karte("Protokoll", filter_ + '<p class="leise">Keine Einträge.</p>')
    zeilen = "".join(f'<tr class="{s}"><td>{escape(z[5:16])}</td><td>{escape(s)}</td><td>{escape(t)}</td></tr>'
                     for z, s, t in eintraege)
    return karte("Protokoll", filter_ + f'<div class="tab"><table class="log"><thead><tr><th>Zeit</th><th>Stufe</th>'
                 f'<th>Meldung</th></tr></thead><tbody>{zeilen}</tbody></table></div>'
                 f'<p class="leise">Neueste zuerst, höchstens 400 Einträge. Die Stufe für neue Einträge lässt sich in der App-Konfiguration '
                 '(log_level) einstellen.</p>')


def aenderungen(k: dict, db) -> str:
    import meta
    text = meta.changelog()
    text = "\n".join(z for z in text.splitlines() if not z.startswith("# "))
    # die letzten fünf Versionen offen, ältere zugeklappt
    teile = [t for t in ("\n" + text).split("\n## ") if t.strip()]
    neu, alt = teile[:5], teile[5:]
    html = "".join(f'<div class="antwort">{_absatz("## " + t)}</div>' for t in neu)
    if alt:
        html += (f'<details class="aeltere"><summary>Ältere Versionen ({len(alt)})</summary>'
                 + "".join(f'<div class="antwort">{_absatz("## " + t)}</div>' for t in alt) + "</details>")
    return karte(f"Version {meta.version()}", html)


# ---------------------------------------------------------------- Steuerdokumente

VERGLEICH_FELDER = ["steuerbar_kanton", "steuerbar_bund", "steuer_kanton_gemeinde", "bundessteuer", "steuerbares_vermoegen",
                    "vermoegenssteuer",
                    "lohn_netto", "abzug_3a", "abzug_pk_einkauf", "schuldzinsen", "unterhalt_liegenschaft", "eigenmietwert",
                    "mietertrag"]


def steuerauszug_karte(k: dict, db) -> str:
    import esteuerauszug as es
    pers = "".join(f'<option>{escape(p["name"])}</option>' for p in k.get("personen") or [])
    form = f"""<form method="post" action="steuern/steuerauszug" enctype="multipart/form-data" class="nicht-drucken">
<p class="leise">Der <b>E-Steuerauszug</b> der Bank (Standard eCH-0196) enthält Konten, Wertschriften, Schulden, Erträge und
Verrechnungssteuer per 31.12. Am vollständigsten ist die XML-Datei (manche Banken bieten sie im E-Banking an oder hängen sie
ans PDF); vom PDF allein liest die App die Totale. Konten und Depots kommen mit dem Saldo per 31.12. ins Vermögen –
unter demselben Namen wie beim Kontoauszug-Import, z. B. «Raiffeisen …1234».</p>
<div class="felder"><label>Person<select name="person"><option value="">gemeinsam</option>{pers}</select></label></div>
<div class="zeile"><input type="file" name="datei" accept=".xml,.pdf,application/xml,application/pdf" multiple required
style="max-width:360px"><button>Steuerauszug einlesen</button></div></form>"""
    auszuege = es.alle(db)
    if not auszuege:
        return f'<div id="steuerauszug"></div>' + karte("E-Steuerauszug der Bank", form)
    zeilen = [[escape(a["institut"] or "Bank"), str(a["jahr"] or "?"), chf(a["steuerwert"]), chf(a["ertrag_a"]),
               chf(a["ertrag_b"]), chf(a["vst"]), chf(a["schulden"]), chf(a["schuldzinsen"]),
               ("XML" if a["quelle"] == "xml" else "PDF-Text") + (f' · {len(a["posten"])} Posten' if a["posten"] else ""),
               f'<form method="post" action="steuern/steuerauszug/{a["id"]}/loeschen">'
               '<button class="zweit klein loeschen">Entfernen</button></form>'] for a in auszuege]
    tab = tabelle(["Bank", "Jahr", "Steuerwert", "Ertrag mit VST (A)", "Ertrag ohne VST (B)", "VST-Anspruch", "Schulden",
                   "Schuldzinsen", "Quelle", ""], zeilen, zahlen_ab=2, responsiv=True)
    return '<div id="steuerauszug"></div>' + karte("E-Steuerauszug der Bank", tab + form)


def steuerdokumente_karten(k: dict, db) -> str:
    doks = sd.alle(db)
    form = """<form method="post" action="steuern/hochladen" enctype="multipart/form-data">
<p class="leise">Steuererklärungen, Veranlagungsverfügungen oder Steuerrechnungen als PDF (mehrere Jahre möglich). Die App
erkennt Steuerperiode, steuerbares Einkommen Kanton/Bund, Steuerbeträge, Abzüge und Liegenschaftswerte, vergleicht die Jahre
und übernimmt die Werte auf Wunsch in die Steuer-Einstellungen.</p>
<div class="zeile"><input type="file" name="datei" accept=".pdf,.txt,application/pdf" multiple required style="max-width:360px">
<button>Hochladen und analysieren</button></div></form>"""
    if not doks:
        return karte("Steuerdokumente", form)
    zeilen = [[auswahl_zelle(f"s:{d['id']}"),
               f'{licht(*text_status(d.get("text")))} <a href="steuern/dokument/{d["id"]}">{d["jahr"] or "?"} · '
               f'{escape(d["person"] or "Haushalt")}</a>',
               escape(sd.TYPEN.get(d["typ"], d["typ"])), chf(d["werte"].get("steuerbar_kanton", 0)),
               chf(d["werte"].get("steuer_kanton_gemeinde", 0) + d["werte"].get("bundessteuer", 0)),
               licht(am.GRUEN, "übernommen") if d["uebernommen"] else licht(am.GELB, "noch nicht übernommen"),
               loesch_knopf(f"s:{d['id']}", f"{d['dateiname']} löschen?")] for d in doks]
    liste = loesch_form(tabelle(["", "Jahr · Person", "Art", "Steuerbar Kanton", "Steuern", "übernommen", ""], zeilen,
                                zahlen_ab=3), "steuern", "s",
                        "Alle Steuerdokumente löschen? Dokumente und Dateien werden endgültig entfernt.")
    liste += sichtung_knopf("steuern")
    html = karte("Steuerdokumente", liste + form)
    # Mehrjahresvergleich pro Person
    for person, jahre in sd.vergleich(doks).items():
        js = sorted(jahre)
        felder = [f for f in VERGLEICH_FELDER if any(f in jahre[j] for j in js)]
        if not felder:
            continue
        z = []
        for f in felder:
            werte = [jahre[j].get(f) for j in js]
            delta = ""
            if len(js) >= 2 and werte[-1] is not None and werte[-2] is not None:
                delta = chf(werte[-1] - werte[-2], True)
            z.append([escape(sd.FELDER[f][0])] + [chf(w) if w is not None else "–" for w in werte] + [delta])
        grenz = sd.grenzsteuersatz(jahre)
        zusatz = (f'<p>Geschätzter Grenzsteuersatz Kanton + Gemeinde aus den Veranlagungen: <b>{grenz:.1f} %</b>'
                  ' – im Dokument übernehmen.</p>') if grenz else ""
        html += karte(f"Vergleich {person}", tabelle(["Kennzahl"] + [str(j) for j in js] + ["Δ Vorjahr"], z) + zusatz
                      + '<p class="leise">Pro Jahr zählt die Veranlagung, sonst die Steuererklärung.</p>')
    abgl = sd.abgleich(doks)
    if abgl:
        html += karte("Erklärung und Veranlagung", hinweisliste(abgl))
    return html


def steuer_dokument(k: dict, db, did: int) -> str:
    d = sd.einer(db, did)
    if not d:
        raise ValueError("Dokument nicht gefunden.")
    typen = "".join(f'<option value="{t}"{" selected" if t == d["typ"] else ""}>{escape(n)}</option>' for t, n in sd.TYPEN.items())
    namen = [p["name"] for p in k["personen"]]
    # gemeinsame Erklärung (verheiratet) bzw. nur eine Person: ohne erkannte Person die erste vorwählen
    gemeinsam = len(namen) == 1 or k["haushalt"].get("zivilstand", "verheiratet") == "verheiratet"
    vorwahl = d["person"] if any(vi.gleiche_person(n, d["person"]) for n in namen) else (namen[0] if gemeinsam and namen else "")
    pers = '<option value="">– Person wählen –</option>' + "".join(
        f'<option{" selected" if vi.gleiche_person(n, vorwahl) else ""}>{escape(n)}</option>' for n in namen)
    person = next((p for p in k["personen"] if vi.gleiche_person(p["name"], vorwahl)), None)
    einheit = st.einheit_von(k, person["name"] if person else None).st if person else {}
    gleiche = [x for x in sd.alle(db) if vi.gleiche_person(x["person"] or "Haushalt", d["person"] or "Haushalt")]
    grenz = sd.grenzsteuersatz({j: w for j, w in sd.vergleich(gleiche).get(d["person"] or "Haushalt", {}).items()})
    zeilen = []
    for s, (beschr, _) in sd.FELDER.items():
        wert = d["werte"].get(s)
        if wert is None and s not in ("steuerbar_kanton", "steuerbar_bund", "steuer_kanton_gemeinde", "bundessteuer"):
            continue
        ziel = sd.ZIELE.get(s, "")
        aktuell = ""
        if ziel.startswith("steuer:"):
            aktuell = chf(einheit.get(ziel.split(":")[1], 0)) if einheit else ""
        elif ziel.startswith("wohnen:"):
            aktuell = chf(k["wohnen"].get(ziel.split(":")[1], 0))
        elif ziel.startswith("person:") and person:
            aktuell = chf(pfad_lesen(person, ziel.split(":")[1]) or 0)
        haken = (f'<input type="checkbox" name="nimm_{s}" value="1" checked style="width:auto">' if wert is not None and ziel else "")
        zeilen.append([haken, escape(beschr),
                       f'<input name="wert_{s}" value="{"" if wert is None else f"{wert:g}"}" inputmode="decimal" style="max-width:140px;min-width:104px">',
                       aktuell])
    if grenz:
        zeilen.append([f'<input type="checkbox" name="nimm_grenzsteuersatz" value="1" checked style="width:auto">',
                       "Grenzsteuersatz Kanton + Gemeinde % (aus mehreren Jahren)", f"{grenz:.1f}",
                       f'{einheit.get("grenzsteuersatz_kanton", "")} %' if einheit else ""])
    quelle = {"muster": "automatisch erkannt – bitte mit dem Dokument vergleichen", "ki": "per KI ausgelesen – bitte prüfen",
              "hand": "von Hand bearbeitet", "ohne Text": "kein Text im PDF (gescannt?) – Werte von Hand eintragen"}.get(d["quelle"], d["quelle"])
    form = f"""<form method="post" action="steuern/dokument/{did}"><div class="felder">
<label>Art<select name="typ">{typen}</select></label><label>Steuerperiode<input name="jahr" value="{d['jahr'] or ''}" inputmode="numeric"></label>
<label>Person<select name="person">{pers}</select></label></div>
{tabelle(["", "Wert", "Erkannt", "Heute in den Einstellungen"], zeilen, zahlen_ab=9)}
<input type="hidden" name="grenz" value="{grenz or ''}">
<div class="zeile"><button formaction="steuern/dokument/{did}/uebernehmen">Ausgewählte Werte übernehmen</button>
<button class="zweit">Nur speichern</button><a class="knopf zweit" href="steuern/dokument/{did}/datei">Original öffnen</a></div></form>"""
    ki = ""
    if k.get("ki", {}).get("aktiv"):
        ki = (f'<form method="post" action="steuern/dokument/{did}/ki"><div class="zeile"><button class="zweit">Mit KI auslesen'
              '</button><span class="leise">Sendet den Text an die KI-Aufgabe von Home Assistant.</span></div></form>')
    tipps = sd.hinweise(k, d) + [h for h in sd.abgleich(gleiche) if str(d["jahr"]) in h]
    loeschen = (f'<form method="post" action="steuern/dokument/{did}/loeschen" onsubmit="return confirm(\'Dokument löschen?\')">'
                '<button class="zweit">Dokument löschen</button></form>')
    return (karte(f"{sd.TYPEN.get(d['typ'], d['typ'])} {d['jahr'] or ''}",
                  f'<p class="leise">{escape(d["dateiname"])} · {escape(quelle)}</p>' + form + ki)
            + (karte("Einschätzung", hinweisliste(tipps)) if tipps else "")
            + text_karte(d["text"], bool(k.get("ki", {}).get("aktiv")))
            + '<p><a href="steuern">← Steuern</a></p>' + loeschen)



def ampel_karte(k: dict, db) -> str:
    ampeln = am.bewerten(k, db)
    reihen = sorted(ampeln, key=lambda a: -am.RANG[a.status])
    kacheln = "".join(
        f'<a class="ampel-kachel {a.status}" href="{a.seite}">{licht(a.status)}<div><b>{escape(a.bereich)}</b>'
        f'<span>{escape(a.text)}</span></div></a>' for a in reihen)
    zaehler = {s: sum(1 for a in ampeln if a.status == s) for s in (am.ROT, am.GELB, am.GRUEN)}
    legende = (f'<div class="ampel-legende"><span>{licht(am.ROT)}{zaehler[am.ROT]} handeln</span>'
               f'<span>{licht(am.GELB)}{zaehler[am.GELB]} prüfen</span><span>{licht(am.GRUEN)}{zaehler[am.GRUEN]} in Ordnung</span></div>')
    return f'<div class="ampeln">{kacheln}</div>' + legende


# ---------------------------------------------------------------- Szenarien

def szenarien(k: dict, db, q: dict | None = None) -> str:
    q = q or {}
    return (pk_varianten_karte(k, db) + einkauf_karte(k, db, q) + teilzeit_karte(k, q) + fruehpension_karte(k, db) + hypothek_karte(k, db, q)
            + heirat_karte(k, db))


def teilzeit_karte(k: dict, q: dict) -> str:
    import teilzeit as tz
    heute = date.today()
    namen = [p["name"] for p in k["personen"]]

    def wert(name, standard):
        return (q.get(name) or [str(standard)])[0]

    person = wert("tz_person", namen[-1])
    if person not in namen:
        person = namen[-1]
    p = next(x for x in k["personen"] if x["name"] == person)
    alt = vm.zahl(str(p.get("pensum", 100) or 100))
    neu = vm.zahl(wert("tz_pensum", max(0, alt - 20)) or "0")
    von = int(vm.zahl(wert("tz_von", heute.year + 1)))
    import kinder as ki
    jung = [ki.geburtsjahr(c) for c in ki.liste(k) if ki.geburtsjahr(c)]
    bis_std = (max(jung) + 12) if jung else von + 4
    bis = int(vm.zahl(wert("tz_bis", bis_std)))
    bet_txt = wert("tz_betreuung", "")
    betreuung = vm.zahl(bet_txt) if bet_txt.strip() else None
    opts = "".join(f'<option{" selected" if n == person else ""}>{escape(n)}</option>' for n in namen)
    form = f"""<form method="get" action="szenarien#teilzeit" data-status="Teilzeit wird gerechnet …"><div class="felder">
<label>Person<select name="tz_person">{opts}</select></label>
<label>Neues Pensum % (heute {alt:g} %)<input name="tz_pensum" value="{neu:g}" inputmode="decimal"></label>
<label>Ab Jahr<input name="tz_von" value="{von}" inputmode="numeric"></label>
<label>Bis Jahr<input name="tz_bis" value="{bis}" inputmode="numeric"></label>
<label>Weniger Betreuungskosten/Jahr (leer = anteilig Kinder-Seite)<input name="tz_betreuung" value="{escape(bet_txt)}" inputmode="decimal"></label>
</div><div class="zeile"><button>Rechnen</button></div></form>"""
    if neu >= alt or bis < von:
        return '<div id="teilzeit"></div>' + karte("Teilzeit und Kinderbetreuung", form + '<p class="leer">Tieferes Pensum und gültigen Zeitraum wählen.</p>')
    e = tz.rechnen(k, person, neu, von, bis, betreuung)
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(e.saldo_total / max(1, len(e.jahre)), True), "pro Jahr im Portemonnaie", "gut" if e.saldo_total >= 0 else "schlecht"),
        kpi(chf(e.pro_tag), "bringt ein Arbeitstag netto (nach Steuern und Kita)"),
        kpi(chf(-e.ahv_rente_weniger, True), "AHV-Rente pro Jahr (Haushalt)", "schlecht" if e.ahv_rente_weniger > 0 else ""),
        kpi(chf(-e.pk_kapital_weniger, True), f"PK-Kapital bei Pensionierung (Rente {chf(-e.pk_rente_weniger, True)}/Jahr)",
            "schlecht" if e.pk_kapital_weniger > 0 else ""),
        kpi(chf(-e.ruhestand_total, True), f"im Ruhestand über {k['haushalt'].get('entnahme_jahre', 25)} Jahre", "schlecht"),
    ]) + "</div>"
    # gleiche aufeinanderfolgende Jahre zusammenfassen
    gruppen = []
    for j in e.jahre:
        if gruppen and (gruppen[-1][-1].netto, gruppen[-1][-1].steuern, gruppen[-1][-1].betreuung) == (j.netto, j.steuern, j.betreuung):
            gruppen[-1].append(j)
        else:
            gruppen.append([j])
    zeilen = []
    for g in gruppen:
        j = g[0]
        jahre_txt = str(j.jahr) if len(g) == 1 else f"{g[0].jahr}–{g[-1].jahr} (je Jahr)"
        zeilen.append([jahre_txt, chf(-j.netto, True), chf(j.steuern, True), chf(j.betreuung, True),
                       f'<b class="{"gut" if j.saldo >= 0 else "schlecht"}">{chf(j.saldo, True)}</b>'])
    zeilen.append(["<b>Total</b>", f"<b>{chf(-e.netto_total, True)}</b>", f"<b>{chf(e.steuern_total, True)}</b>",
                   f"<b>{chf(e.betreuung_total, True)}</b>", f"<b>{chf(e.saldo_total, True)}</b>"])
    tab = tabelle(["Jahr", "Nettolohn", "Steuern", "Betreuung", "Saldo"], zeilen)
    return '<div id="teilzeit"></div>' + karte(f"Teilzeit und Kinderbetreuung – {person} {e.pensum_alt:g} % → {e.pensum_neu:g} %",
                 form + kpis + tab + hinweisliste(e.hinweise)
                 + '<p class="leise">Heutige Franken, gleiches Einkommen jedes Jahr. Nettolohn nach Sozialabzügen '
                   f'({k["kennzahlen"].get("sozialabzug", 6.4)} %) und PK-Arbeitnehmeranteil; Steuern mit wegfallendem '
                   'Betreuungsabzug; AHV über das tiefere Durchschnittseinkommen; PK über fehlende Sparbeiträge mit Zins. '
                   'Pensum und Bruttolohn unter Einstellungen bei der Person.</p>')


def einkauf_karte(k: dict, db, q: dict) -> str:
    heute = date.today()
    namen = [p["name"] for p in k["personen"]]

    def wert(name, standard):
        return (q.get(name) or [str(standard)])[0]

    person = wert("person", namen[0])
    if person not in namen:
        person = namen[0]
    p = next(x for x in k["personen"] if x["name"] == person)
    budget = vm.zahl(wert("budget", "0") or "0")
    von = int(wert("von", heute.year))
    bis = int(wert("bis", min(vs.pensionsjahr(p) - 1, heute.year + 9)))
    schwelle = vm.zahl(wert("schwelle", "20") or "0")
    schritt = max(1000.0, vm.zahl(wert("schritt", "5000") or "5000"))
    opts = "".join(f'<option{" selected" if n == person else ""}>{escape(n)}</option>' for n in namen)
    form = f"""<form method="get" action="szenarien" data-status="Einkäufe werden optimiert …"><div class="felder">
<label>Person<select name="person">{opts}</select></label>
<label>Budget insgesamt (0 = ganzes Potenzial)<input name="budget" value="{budget:g}" inputmode="decimal"></label>
<label>Ab Jahr<input name="von" value="{von}" inputmode="numeric"></label>
<label>Bis Jahr<input name="bis" value="{bis}" inputmode="numeric"></label>
<label>Mindest-Ersparnis pro Franken %<input name="schwelle" value="{schwelle:g}" inputmode="decimal"></label>
<label>Schrittweite CHF<input name="schritt" value="{schritt:g}" inputmode="decimal"></label>
</div><div class="zeile"><button>Optimieren</button></div></form>"""
    plan = sz.einkauf_optimieren(k, person, budget, von, bis, schwelle, schritt, heute)
    geplant = _einkauf_geplant_html(k)
    if not plan.plan:
        return '<div id="einkauf">' + karte("PK-Einkauf optimieren", geplant + form + hinweisliste(
            plan.hinweise or ["Kein Einkauf sinnvoll oder kein Potenzial."])) + "</div>"
    eingekauft = sum(plan.plan.values())
    kpis = "".join([
        kpi(chf(eingekauft), f"Einkauf von {chf(plan.potenzial)} Potenzial"),
        kpi(chf(plan.total_ersparnis), f"Steuerersparnis ({plan.total_ersparnis / eingekauft * 100:.0f} %)", "gut"),
        kpi(chf(plan.total_ersparnis - plan.einjahr_ersparnis, True), "mehr als alles in einem Jahr", "",
            am.GRUEN if plan.total_ersparnis > plan.einjahr_ersparnis else am.GRAU),
        kpi(chf(plan.netto), "Netto-Vorteil inkl. Zins bis 65, nach Kapitalbezugssteuer"),
    ])
    zeilen = [[str(j), chf(b), f"{chf(plan.ersparnis[j])} ({plan.ersparnis[j] / b * 100:.0f} %)",
               licht(am.schwelle(plan.grenz_letzter[j], 30, 20)) + f"{plan.grenz_letzter[j]:.0f} %"]
              for j, b in sorted(plan.plan.items())]
    zeilen.append(["<b>Total</b>", f"<b>{chf(eingekauft)}</b>",
                   f"<b>{chf(plan.total_ersparnis)}</b> ({plan.total_ersparnis / eingekauft * 100:.0f} %)", ""])
    tab = tabelle(["Jahr", "Einkauf", "Ersparnis", "letzter Franken"], zeilen)
    kurve = dg.linie({"Ersparnis pro zusätzlichem Franken (%)":
                      [(int(round(b / 1000)), round(s, 1)) for b, s in plan.kurve]}, "Grenz-Ersparnis")
    kurve += '<p class="leise">Waagrecht: Einkauf in einem Jahr in Tausend Franken.</p>'
    uebernehmen = f"""<form method="post" action="szenarien/einkauf">
{"".join(f'<input type="hidden" name="{n}" value="{escape(str(v))}">' for n, v in
         (("person", person), ("budget", budget), ("von", von), ("bis", bis), ("schwelle", schwelle), ("schritt", schritt)))}
<div class="zeile"><button>Plan als geplante Einkäufe übernehmen</button>
<button class="zweit" formaction="szenarien/einkauf_simulation">Als Simulation speichern</button></div>
<p class="leise">«Übernehmen» ergänzt die geplanten Einkäufe von {escape(person)} (wirkt auf PK-Prognose, Steuern,
Amortisation, Liquidität und Berater). «Als Simulation» lässt die Einstellungen unverändert und stellt den Plan unter
<a href="simulationen">Simulationen</a> neben die heutige Planung.</p></form>"""
    gesperrt = (f'<p class="leise">Gesperrt (3 Jahre vor Kapitalbezug): {", ".join(map(str, plan.gesperrt))}</p>'
                if plan.gesperrt else "")
    erklaerung = ('<p class="leise">Die App verteilt den Einkauf in Schritten jeweils auf das Jahr mit der höchsten Ersparnis '
                  'für den nächsten Franken (gleiches Einkommen jedes Jahr angenommen). Optimal ist, solange der letzte Franken '
                  'mehr Steuern spart als der spätere Bezug kostet – typisch 20–30 %. Die Kurve zeigt, wie stark die Ersparnis '
                  'pro Franken sinkt, wenn in einem einzigen Jahr mehr eingekauft wird.</p>')
    return '<div id="einkauf">' + karte("PK-Einkauf optimieren", geplant + form + f'<div class="kpis">{kpis}</div>' + tab
                                        + gesperrt + kurve + hinweisliste(plan.hinweise) + uebernehmen + erklaerung) + "</div>"


def _einkauf_geplant_html(k: dict) -> str:
    """Bereits geplante PK-Einkäufe mit Entfernen pro Eintrag bzw. für alle."""
    teile = []
    for p in k["personen"]:
        liste = p["pk"].get("einkauf_geplant") or []
        if not liste:
            continue

        def knopf(nr, text, frage):
            return (f'<form method="post" action="szenarien/einkauf_loeschen" class="inline" onsubmit="return confirm('
                    f'\'{frage}\')"><input type="hidden" name="person" value="{escape(p["name"])}"><input type="hidden" '
                    f'name="nr" value="{nr}"><button class="zweit klein">{text}</button></form>')
        zeilen = [[str(e.get("jahr")), chf(float(e.get("betrag") or 0)), knopf(i, "Entfernen", f"Einkauf {e.get('jahr')} entfernen?")]
                  for i, e in enumerate(liste)]
        zeilen.append(["<b>Total</b>", f"<b>{chf(sum(float(e.get('betrag') or 0) for e in liste))}</b>",
                       knopf("alle", "Alle entfernen", f"Alle geplanten Einkäufe von {p['name']} entfernen?")])
        teile.append(f"<h3>Geplant: {escape(p['name'])}</h3>" + tabelle(["Jahr", "Einkauf", ""], zeilen, zahlen_ab=1))
    return ("".join(teile) + '<p class="leise">Diese Einkäufe stehen in den Einstellungen und wirken bereits auf die '
            'Planung. Varianten ohne Risiko probierst du unter <a href="simulationen">Simulationen</a> aus.</p>'
            if teile else "")


def heirat_karte(k: dict, db) -> str:
    h = sz.heirat_vergleich(k, db)
    titel = "Verheiratet oder Konkubinat"
    if not h.moeglich:
        return karte(titel, f'<p>{escape(h.grund)}</p>')
    jahre = h.jahre_ruhestand
    zeilen = [
        [licht(am.GRUEN if h.steuer_diff <= 0 else am.GELB) + "Einkommenssteuern heute (pro Jahr)",
         chf(h.steuer_konkubinat), chf(h.steuer_verheiratet), chf(h.steuer_diff, True)],
        [licht(am.GRUEN if h.ahv_diff >= 0 else am.GELB) + "AHV-Renten im Ruhestand (pro Jahr)",
         chf(h.ahv_konkubinat), chf(h.ahv_verheiratet), chf(h.ahv_diff, True)],
        [licht(am.GRUEN if h.kapital_diff <= 0 else am.GELB) + "Steuer auf Kapitalbezügen (einmalig)",
         chf(h.kapital_konkubinat), chf(h.kapital_verheiratet), chf(h.kapital_diff, True)],
    ]
    for name, rk, rv in h.hinterbliebene:
        zeilen.append([licht(am.GRUEN if rv >= rk else am.GELB) + f"Renten für Hinterbliebene beim Tod von {escape(name)} (pro Jahr)",
                       chf(rk), chf(rv), chf(rv - rk, True)])
    tab = tabelle(["", "Konkubinat", "Verheiratet", "Unterschied"], zeilen, karten=True)
    ib = h.ib_jahr
    b0, b1 = h.bilanz_ohne_ib, h.bilanz_mit_ib
    def satz(b):
        return f'<b class="{"gut" if b >= 0 else "schlecht"}">{"bringt" if b >= 0 else "kostet"} rund CHF {chf(abs(b))}</b>'
    fazit = karte_inhalt = (
        '<h2>Bilanz über den ganzen Zeitraum</h2>'
        + tabelle(["Annahme", "Steuern heute", "Kapitalbezug", "AHV", "Heirat"], [
            [f"Gemeinsame Besteuerung bleibt", f"{h.jahre_bis_pension} Jahre", chf(-h.kapital_diff, True),
             chf(h.ahv_diff * h.jahre_ruhestand, True), satz(b0)],
            [licht(am.GRUEN) + f"Individualbesteuerung ab {ib}", f"{h.jahre_ehetarif} Jahre (bis {ib})",
             chf(-h.kapital_diff_ib, True), chf(h.ahv_diff * h.jahre_ruhestand, True), satz(b1)],
        ], zahlen_ab=1)
        + f'<p class="leise">Steuern bis zur Pensionierung, AHV über {h.jahre_ruhestand} Ruhestandsjahre, Kapitalbezug einmalig; '
          'ohne Teuerung, Zins und den Wert der Absicherung im Todesfall. Mit Individualbesteuerung ist der Steuerunterschied '
          f'ab {ib} null (Einheitstarif für alle); übrig bleibt vor allem die AHV-Plafonierung. Jahr unter '
          '<code>kennzahlen.individualbesteuerung_ab</code> anpassen, sobald der Bundesrat den Termin festlegt.</p>')
    d = h.verheiratet_details
    annahmen = (f'<p class="leise">Verheiratet geschätzt: Bund auf CHF {chf(d["bund_einkommen"])} (Summe beider, '
                f'Verheiratetenabzug, Zweiverdienerabzug {chf(d["zweiverdiener"])}, Elterntarif), Kanton auf '
                f'CHF {chf(d["kanton_einkommen"])} mit Splitting-Divisor {d["divisor"]:g} auf dem Mittel eurer beiden Steuerkurven '
                '(steuern.ehe_splitting_divisor). Kantonale Regeln prüfen; Hinterbliebene: AHV-Witwen-/Witwerrente und '
                'PK-Ehegattenrente gegenüber nur Waisenrenten bzw. gemeldeter Lebenspartnerrente.</p>')
    return karte(titel, tab + fazit + hinweisliste(h.qualitativ) + annahmen)


def hypothek_karte(k: dict, db, q: dict) -> str:
    import copy as _copy

    import hypothek as hy
    titel = "Hypothekar-Strategie"
    if not k["wohnen"].get("aktiv"):
        return karte(titel, '<p class="leise">Unter Einstellungen → Wohnen Wohneigentum aktivieren.</p>')
    k2 = _copy.deepcopy(k)
    eigen = k2["wohnen"].setdefault("strategie", {}) or {}
    k2["wohnen"]["strategie"] = eigen
    cfg0 = hy.konfiguration(k, db)
    felder = [("betrag", "Hypothek ab Start (0 = nach Amortisation)", cfg0.get("betrag") or 0),
              ("horizont_jahre", "Horizont Jahre", cfg0["horizont_jahre"]),
              ("saron", "SARON heute %", cfg0["saron"]), ("marge_saron", "Marge SARON %", cfg0["marge_saron"]),
              ("fest5", "Festsatz 5 J. %", cfg0["fest"][5]), ("fest10", "Festsatz 10 J. %", cfg0["fest"][10]),
              ("stress", "SARON im Stressszenario %", cfg0["szenarien"]["stress"]["ziel"])]
    werte = {}
    for name, _, standard in felder:
        roh = (q.get("h_" + name) or [""])[0]
        werte[name] = vm.zahl(roh) if roh.strip() else float(standard)
    eigen.update({"betrag": werte["betrag"], "horizont_jahre": int(werte["horizont_jahre"]), "saron": werte["saron"],
                  "marge_saron": werte["marge_saron"],
                  "fest": {**cfg0["fest"], 5: werte["fest5"], 10: werte["fest10"]},
                  "szenarien": {**cfg0["szenarien"], "stress": {**cfg0["szenarien"]["stress"], "ziel": werte["stress"]}}})
    s = hy.vergleichen(k2, db)
    if not s:
        return karte(titel, '<p class="leise">Keine Hypothek erfasst.</p>')
    erhalten = "".join(f'<input type="hidden" name="{n}" value="{escape(v[0])}">' for n, v in q.items() if not n.startswith("h_"))
    form = (f'<form method="get" action="szenarien" data-status="Strategien werden verglichen …">{erhalten}<div class="felder">'
            + "".join(f'<label>{escape(t)}<input name="h_{n}" value="{werte[n]:g}" inputmode="decimal"></label>' for n, t, _ in felder)
            + '</div><div class="zeile"><button>Neu rechnen</button></div></form>')
    stress = "stress" if "stress" in s.pfade else list(s.pfade)[-1]
    rang = sorted(e.kosten[stress] for e in s.ergebnisse)

    def ampel_von(e):
        i = rang.index(e.kosten[stress])
        return am.GRUEN if i < len(rang) / 3 else am.GELB if i < 2 * len(rang) / 3 else am.ROT

    szen = list(s.pfade)
    zeilen = []
    for e in sorted(s.ergebnisse, key=lambda e: e.kosten[stress]):
        name = escape(e.name) + (" ★" if e.name == s.empfehlung else "")
        zeilen.append([licht(ampel_von(e)) + name] + [chf(e.kosten[n]) for n in szen]
                      + [chf(e.max_jahr[stress]), f"{e.zinsbindung:g} J."])
    tab = tabelle(["Strategie"] + [f"Kosten {n}" for n in szen] + ["max. Jahr (Stress)", "Zinsbindung"], zeilen)
    kpis = "".join([
        kpi(chf(s.betrag), f"Hypothek ab {s.start.strftime('%m.%Y')}"),
        kpi(escape(s.empfehlung), "Am sichersten (tiefste Kosten im Stress)", "", am.GRUEN),
        kpi(f"{s.horizont} Jahre", "Betrachtungshorizont"),
    ])
    pfade = dg.linie({f"SARON {n}": [(s.start.year + t, round(v, 2)) for t, v in enumerate(p)] for n, p in s.pfade.items()},
                     "SARON-Szenarien")
    return '<div id="hypothek"></div>' + karte(titel, f'<div class="kpis">{kpis}</div>' + tab
                 + '<p class="leise">Ampel: Rang der Kosten im Stressszenario (grün = robusteste Drittel). Kosten = Zinsen über den '
                   'Horizont ohne Amortisation. Zinsen aus den Marktdaten der SNB bzw. deinen Offerten (siehe unten); die Felder '
                   'unter der Grafik rechnen einmalig mit anderen Werten.</p>'
                 + pfade + hinweisliste(s.hinweise) + form + marktzinsen_teil(k, db, cfg0))


def marktzinsen_teil(k: dict, db, cfg: dict) -> str:
    """Marktzinsen (SNB), eigene Offerten und Links zu Vergleichsdiensten."""
    import marktzinsen as mz
    akt = mz.aktuell(db)
    her = cfg.get("herkunft") or {}
    teile = ["<h2>Marktzinsen und Offerten</h2>"]
    if akt:
        k_ = []
        if "saron" in akt:
            z, d = akt["saron"]
            k_.append(kpi(f"{z:.2f} %", f"SARON {d[8:10]}.{d[5:7]}.{d[:4]} (SNB-Datenportal, mit Verzögerung)"))
        for lz in (2, 5, 10):
            if f"fest{lz}" in akt:
                z, d = akt[f"fest{lz}"]
                t = mz.trend(db, f"fest{lz}")
                k_.append(kpi(f"{z:.2f} %", f"Fest {lz} J. (Mittel {d[5:7]}.{d[:4]})"
                              + (f", {t:+.2f} in 3 Monaten" if t else "")))
        sh = akt.get("saron5") or akt.get("saron3")
        if sh:
            k_.append(kpi(f"{sh[0]:.2f} %", f"SARON-Hypothek (Mittel {sh[1][5:7]}.{sh[1][:4]}, inkl. Marge)"))
        teile.append('<div class="kpis">' + "".join(k_) + "</div>")
        serien = {n: mz.verlauf(db, p) for n, p in (("SARON", "saron"), ("Fest 5 J.", "fest5"), ("Fest 10 J.", "fest10"))}
        teile.append(dg.linie({n: v for n, v in serien.items() if v}, "Zinsen der letzten 24 Monate"))
        quellen = ", ".join(f"{lz} J.: {escape(w)}" for lz, w in
                            ((p[4:], her[p]) for p in sorted(her, key=lambda x: (len(x), x)) if p.startswith("fest")))
        teile.append(f'<p class="leise">Die Strategie rechnet mit: SARON {cfg["saron"]:.2f} % ({escape(her.get("saron", "Standard"))}), '
                     f'Marge {cfg["marge_saron"]:.2f} % ({escape(her.get("marge", "Standard"))}); Festsätze – {quellen or "Standard"}. '
                     'Monatsmittel der publizierten Zinsen aller Banken (SNB) – die eigene Bank kann abweichen; Werte unter '
                     'Einstellungen (<code>wohnen.strategie</code>) gehen vor.</p>')
    else:
        teile.append('<p class="leise">Noch keine Marktzinsen. Die App holt SARON und die Richtzinsen der Banken (SNB) '
                     'einmal am Tag automatisch, solange Wohneigentum aktiv ist – oder jetzt:</p>')
    teile.append('<form method="post" action="szenarien/marktzinsen" class="zeile nicht-drucken">'
                 '<button class="zweit">Marktzinsen jetzt holen</button></form>')
    off = mz.offerten(k)
    if off:
        teile.append(tabelle(["Bank", "Produkt", "Zins", "Datum", ""], [
            [escape(o.get("bank") or ""), escape(PRODUKTE_HYPO.get(o.get("produkt"), o.get("produkt") or "")),
             f'{o["zins"]:.2f} %', escape(str(o.get("datum"))),
             f'<form method="post" action="szenarien/offerte_loeschen"><input type="hidden" name="i" value="{i}">'
             '<button class="zweit klein loeschen">Entfernen</button></form>'] for i, o in enumerate(off)], zahlen_ab=2))
    links = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in mz.VERGLEICH)
    opts = "".join(f'<option value="{p}">{escape(t)}</option>' for p, t in PRODUKTE_HYPO.items())
    teile.append(f'<details class="nicht-drucken"><summary>Offerte erfassen</summary><p class="leise">Aktuelle Zinsen '
                 f'einzelner Banken findest du z. B. bei {links} oder bei deiner Bank. Eine Offerte der letzten 90 Tage geht '
                 'dem Marktmittel vor, wenn sie günstiger ist.</p>'
                 '<form method="post" action="szenarien/offerte"><div class="felder">'
                 '<label>Bank<input name="bank" required></label>'
                 f'<label>Produkt<select name="produkt">{opts}</select></label>'
                 '<label>Zins %<input name="zins" inputmode="decimal" required></label>'
                 f'<label>Datum<input name="datum" type="date" value="{date.today().isoformat()}"></label></div>'
                 '<div class="zeile"><button>Offerte speichern</button></div></form></details>')
    return "".join(teile)


PRODUKTE_HYPO = {"saron": "SARON-Hypothek (Zins inkl. Marge)", **{f"fest{j}": f"Festhypothek {j} Jahre"
                                                                  for j in (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15)}}



def erinnerungen_karte(k: dict, db) -> str:
    import erinnerungen as er
    heute = date.today()
    liste = er.alle(k, db, heute)
    if not liste:
        return ""
    zeilen = []
    for e in liste[:10]:
        t = e.tage(heute)
        wann = "überfällig" if t < 0 else "heute" if t == 0 else f"in {t} Tagen"
        link = f' <a href="{e.seite}">öffnen</a>' if e.seite else ""
        zeilen.append(
            f'<li class="erinnerung">{licht(er.status(e, heute), wann)}<div><b>{escape(e.titel)}</b>'
            f'<span class="leise"> · bis {e.faellig:%d.%m.%Y} ({wann})</span><br>{kurztext(e.text)}{link}</div>'
            f'<form method="post" action="erinnerungen/erledigt" data-status="Wird gespeichert …">'
            f'<input type="hidden" name="schluessel" value="{escape(e.schluessel)}"><button class="zweit klein">erledigt</button></form></li>')
    ziel = (k.get("erinnerungen") or {}).get("benachrichtigung")
    fuss = (f'<p class="leise">Benachrichtigung über Home Assistant: {escape(ziel)}.</p>' if ziel else
            '<p class="leise">Benachrichtigungen aufs Handy unter Einstellungen → Erinnerungen einschalten.</p>')
    return karte(f"Anstehend ({len(liste)})", f'<ul class="hinweise ohne">{"".join(zeilen)}</ul>' + fuss)



def fristen_karte(k: dict) -> str:
    import erinnerungen as er
    import kantone
    f = kantone.steuererklaerung(k)
    j = date.today().year
    def tt(mmtt):
        return f"{mmtt[3:]}.{mmtt[:2]}." if mmtt else "–"
    frist = er._datum(j, *(int(x) for x in f.gewaehlt.split("-")))
    tage = (frist - date.today()).days
    if tage < -7:
        frist = er._datum(j + 1, *(int(x) for x in f.gewaehlt.split("-")))
        tage = (frist - date.today()).days
    status = am.ROT if tage <= 14 else am.GELB if tage <= 60 else am.GRUEN
    zeilen = [
        ["Wohnkanton", escape(f"{f.name} ({f.kanton})" if f.kanton else "nicht erfasst")],
        ["Ordentliche Frist", tt(f.frist) + (" (eigene Angabe)" if f.quelle == "eigen" else "")],
        ["Erstreckung möglich bis", tt(f.erstreckung)],
        [licht(status) + "Nächste Frist", f"{frist:%d.%m.%Y}" + (" (erstreckt)" if f.quelle == "erstreckt" else "")
         + f" · in {tage} Tagen" if tage >= 0 else f"{frist:%d.%m.%Y} · abgelaufen"],
    ]
    hinweise = [h for h in [f.hinweis, "Datum auf der zugestellten Steuererklärung prüfen." if f.pruefen else ""] if h]
    return karte(f"Frist Steuererklärung {j - 1 if frist.year == j else j}", tabelle(["", ""], zeilen, zahlen_ab=9)
                 + (hinweisliste(hinweise) if hinweise else "")
                 + '<p class="leise">Eigene Frist oder gewährte Erstreckung unter Einstellungen → Erinnerungen eintragen.</p>')



# ---------------------------------------------------------------- Krankenkasse

def kassenvergleich_karte(k: dict, db) -> str:
    """Alle Kassen im Vergleich mit den offenen Prämiendaten des BAG."""
    import kkpraemien as kp
    vertraege = vi.alle(db)
    kanton = str(k["haushalt"].get("kanton") or "").upper()
    laden = ('<form method="post" action="versicherungen/praemien_laden" class="zeile nicht-drucken">'
             f'<button>Prämien {date.today().year + 1 if date.today().month >= 10 else date.today().year} vom BAG laden'
             '</button></form>'
             '<details class="nicht-drucken"><summary>Ohne Internet: Datei hochladen</summary>'
             f'<p class="leise">Prämien_CH.csv von <a href="{kp.QUELLE}" target="_blank" rel="noopener">opendata.swiss</a> '
             'herunterladen und hier hochladen (oder als <code>praemien*.csv</code> in den Import-Ordner legen).</p>'
             '<form method="post" action="versicherungen/praemien_laden" enctype="multipart/form-data" class="zeile">'
             '<input type="file" name="datei" accept=".csv,text/csv" required><button class="zweit">Einlesen</button>'
             '</form></details>')
    if not kanton:
        return karte("Alle Kassen im Vergleich", '<p class="leise">Zuerst den Wohnkanton unter Einstellungen eintragen.</p>')
    v = kp.vergleich(k, db, vertraege)
    if not v["jahr"]:
        return karte("Alle Kassen im Vergleich", (
            '<p>Vergleicht die Grundversicherung aller Kassen mit den offiziellen Prämien des BAG – für deinen Kanton, '
            'deine Prämienregion und Altersklasse, über alle Modelle und Franchisen, mit deinen erwarteten '
            'Gesundheitskosten. Die Datei (rund 25 MB) wird einmal geladen; behalten werden nur die Prämien deines '
            'Kantons.</p>' + laden))
    teile = [f'<p class="leise">Prämien {v["jahr"]} · Kanton {escape(kanton)}'
             + (f' · Region {v["region"]}' if v.get("region") is not None else "") + ' · Quelle BAG (priminfo). '
             'Gesamtkosten = Prämie + Franchise und Selbstbehalt bei den erwarteten Gesundheitskosten.</p>']
    if v.get("region") is None:
        teile.append(f'<p>{licht(am.GELB, "Region fehlt")} Dein Kanton hat mehrere Prämienregionen '
                     f'({", ".join(str(r) for r in v.get("regionen") or [])}). Region unter Einstellungen '
                     '(<code>krankenkasse.region</code>) eintragen – sie steht auf der Police.</p>')
    for e in v["personen"]:
        p = e["person"]
        if not e["angebote"]:
            continue
        beste = e["angebote"][0]
        zeilen = []
        sb = e.get("selbstbehalt_max", 700)
        for a in e["angebote"][:5]:
            zeilen.append([f'{escape(a.kasse)}<br><small class="leise">{escape(a.bezeichnung or a.tarif)} · '
                           f'{escape(a.modell)}</small>', f"{a.franchise:,}".replace(",", "'"),
                           f"{a.praemie_monat:.2f}", chf(a.kosten_jahr), chf(a.praemie_monat * 12 + a.franchise + sb)])
        kopf = escape(p.name) + {"KIN": " · Kinderprämie", "JUG": " · junge Erwachsene (19–25)", "ERW": ""}[e["alter"]]
        zus = []
        if e.get("zu_hoch"):
            zus.append(f"Prämie prüfen: Erfasst sind {p.praemie_monat:.2f} pro Monat – die "
                       f"Grundversicherung mit Franchise {p.franchise} kostet laut BAG "
                       + (f"bei {escape(p.versicherer)} " if p.versicherer else "")
                       + f"höchstens {e['bezug_monat']:.2f}. Vermutlich sind Zusatzversicherungen oder mehrere Personen "
                       "eingerechnet – bei der Police nur die Prämie der Grundversicherung (KVG) eintragen. Der Vergleich "
                       "rechnet unten mit dem BAG-Wert.")
        heute = e.get("heute_kvg") or e["heute"]
        if heute:
            diff = heute - beste.kosten_jahr
            zus.append(f"heute {chf(heute)} pro Jahr ({escape(p.versicherer or 'Police')}, Franchise "
                       f"{p.franchise}{', Grundversicherung laut BAG' if e.get('heute_kvg') else ''}) → günstigstes Angebot "
                       f"{chf(beste.kosten_jahr)}: " + (f"{chf(diff)} günstiger" if diff > 50 else "kaum Unterschied"))
        if not p.kosten_jahr and beste.franchise > p.franchise:
            zus.append(f"Gerechnet ohne Arzt- und Medikamentenkosten. Mit Franchise {beste.franchise} zahlst du im "
                       f"schlechtesten Fall bis CHF {chf(beste.franchise - p.franchise)} mehr Franchise "
                       "selbst als heute – erwartete Kosten unter Einstellungen bei der Krankenkasse eintragen "
                       "(kosten_jahr), dann rechnet der Vergleich damit. Spalte «Höchstens» = Prämie + "
                       "volle Franchise + maximaler Selbstbehalt.")
        if e["gleich"]:
            g = e["gleich"]
            spar = (heute - g.kosten_jahr) if heute else 0
            zus.append(f"gleiches Modell und gleiche Franchise am günstigsten: {escape(g.kasse)} «{escape(g.bezeichnung)}» "
                       f"{g.praemie_monat:.2f} pro Monat" + (f" – {chf(spar)} pro Jahr günstiger, ohne Modell oder Franchise "
                                                            "zu ändern" if spar > 50 else ""))
        if e.get("eigene"):
            g = e["eigene"]
            zus.append(f"günstigste Variante bei der eigenen Kasse: «{escape(g.bezeichnung)}», Franchise {g.franchise}, "
                       f"{chf(g.kosten_jahr)} pro Jahr")
        teile.append(f"<h2>{kopf}</h2>" + (hinweisliste(zus) if zus else "")
                     + tabelle(["Kasse", "Franchise", "Prämie/Mt.", "Total/Jahr", "Höchstens"], zeilen, zahlen_ab=1,
                               responsiv=False))
    teile.append('<p class="leise">Wechsel der Grundversicherung bis 30. November (eingeschrieben, Eingang zählt). Die '
                 'Grundversicherung muss jede Kasse aufnehmen; Zusatzversicherungen erst kündigen, wenn die neue Kasse '
                 'sie zugesagt hat. Hausarzt-, HMO- und Telmed-Modelle binden an die erste Anlaufstelle.</p>')
    return karte("Alle Kassen im Vergleich", "".join(teile) + laden, True, "Grundversicherung aller Kassen (BAG)")


def krankenkasse_karte(k: dict, db) -> str:
    import krankenkasse as kk
    vertraege = vi.alle(db)
    personen = kk.personen(k, vertraege)
    ergebnisse = {e.person.name: e for e in kk.haushalt(k, vertraege)}
    zeilen = []
    for i, p in enumerate(personen):
        liste = kk.FRANCHISEN_KINDER if p.kind else kk.FRANCHISEN_ERWACHSENE
        fr = "".join(f'<option{" selected" if f == p.franchise else ""}>{f}</option>' for f in liste)
        mo = "".join(f'<option value="{m}"{" selected" if m == p.modell else ""}>{escape(t)}</option>' for m, t in kk.MODELLE.items())
        un = (f'<option value="ja"{" selected" if p.unfall else ""}>ja</option>'
              f'<option value="nein"{"" if p.unfall else " selected"}>nein</option>')
        zeilen.append([
            f'<input type="hidden" name="name_{i}" value="{escape(p.name)}"><b>{escape(p.name)}</b>' + (" (Kind)" if p.kind else ""),
            f'<input name="praemie_{i}" value="{p.praemie_monat:g}" inputmode="decimal" style="min-width:90px" '
            f'aria-label="Prämie pro Monat {escape(p.name)}">',
            f'<select name="franchise_{i}" aria-label="Franchise {escape(p.name)}">{fr}</select>',
            f'<input name="kosten_{i}" value="{p.kosten_jahr:g}" inputmode="decimal" style="min-width:90px" '
            f'aria-label="Gesundheitskosten pro Jahr {escape(p.name)}">',
            f'<select name="modell_{i}" aria-label="Modell {escape(p.name)}">{mo}</select>',
            f'<select name="unfall_{i}" aria-label="Unfall {escape(p.name)}">{un}</select>'])
    policen = [p for p in personen if p.versicherer or p.zusatz_monat]
    policen_html = ""
    if policen:
        pz = [[f"<b>{escape(p.name)}</b>" + (" (Kind)" if p.kind else ""), escape(p.versicherer or "–"),
               escape(kk.MODELLE.get(p.modell, p.modell)), chf(p.franchise), "ja" if p.unfall else "nein",
               chf(p.praemie_monat), chf(p.zusatz_monat) if p.zusatz_monat else "–",
               escape(p.anlaufstelle or "–"), escape(p.zusatz or "–")] for p in policen]
        total = sum(p.praemie_monat + p.zusatz_monat for p in policen)
        pz.append(["<b>Total</b>", "", "", "", "", chf(sum(p.praemie_monat for p in policen)),
                   chf(sum(p.zusatz_monat for p in policen)), f"<b>{chf(total)}/Monat · {chf(total * 12)}/Jahr</b>", ""])
        policen_html = ("<h2>Policen</h2>" + tabelle(["Person", "Kasse", "Modell", "Franchise", "Unfall", "Grund/Monat",
                                                      "Zusatz/Monat", "Erste Anlaufstelle", "Zusatzversicherungen"], pz)
                        + hinweisliste(kk.haushalt_hinweise(k, vertraege)))
    form = (f'<form method="post" action="versicherungen/krankenkasse" data-status="Franchisen werden berechnet …">'
            + tabelle(["Person", "Prämie/Monat 2027", "Franchise", "Gesundheitskosten/Jahr", "Modell", "Unfall"], zeilen, zahlen_ab=9)
            + '<div class="zeile"><button>Speichern und rechnen</button></div></form>')
    if not ergebnisse:
        return karte("Krankenkasse: Franchise und Modell", policen_html + '<p class="leise">Prämie pro Monat und erwartete Gesundheitskosten '
                     '(Arzt, Medikamente, Therapien – was die Grundversicherung bezahlt) eintragen.</p>' + form)
    total_heute = sum(e.kosten.get(e.person.franchise, 0) for e in ergebnisse.values())
    total_best = sum(e.kosten[e.beste] for e in ergebnisse.values())
    kpis = "".join([
        kpi(chf(total_heute), "Kosten pro Jahr heute (Prämie + Kostenbeteiligung)"),
        kpi(chf(total_best), "mit optimaler Franchise", "gut" if total_best < total_heute else ""),
        kpi(chf(total_heute - total_best), "Ersparnis pro Jahr", "", am.GELB if total_heute - total_best >= 200 else am.GRUEN),
    ])
    # Übersicht: eine Zeile pro Person
    uebersicht_z = []
    for e in ergebnisse.values():
        f0, fb = e.person.franchise, e.beste
        heute_t = e.kosten.get(f0, e.kosten[fb])
        be = e.break_even[0][2] if e.break_even else None
        uebersicht_z.append([
            escape(e.person.name),
            chf(e.person.kosten_jahr) if e.person.kosten_jahr else '<span class="leise">nicht erfasst</span>',
            f"{f0} · {chf(heute_t)}",
            (f'<span>{licht(am.GRUEN if fb == f0 else am.GELB, "")}{fb} · <b>{chf(e.kosten[fb])}</b>'
             + (f'<br><small class="gut">spart {chf(heute_t - e.kosten[fb])}</small>' if heute_t - e.kosten[fb] >= 1 else "")
             + "</span>"),
            f"ab {chf(be)}" if be is not None else "–"])
    vergleich = tabelle(["Person", "Gesundheitskosten/Jahr", "Heute: Franchise · Total", "Optimal: Franchise · Total",
                         f"Tiefste Franchise lohnt"], uebersicht_z, zahlen_ab=1)
    vergleich += ('<p class="leise">Total = Prämie + Kostenbeteiligung (Franchise und 10 % Selbstbehalt) bei den erwarteten '
                  'Gesundheitskosten. «Tiefste Franchise lohnt ab»: Kosten pro Jahr, ab denen die tiefste Franchise günstiger '
                  'ist als die höchste.</p>')
    # Details pro Person: eine Matrix Franchise × Gesundheitskosten, je Spalte die günstigste markiert
    teile = []
    for e in ergebnisse.values():
        stufen = [0, 1000, 2000, 5000, 10000]
        eigene = round(e.person.kosten_jahr or 0)
        if eigene and eigene not in stufen:
            stufen = sorted(stufen + [eigene])
        kopf = ["Franchise"] + [("erwartet " if s == eigene and eigene else "") + (chf(s) if s else "keine Kosten")
                                for s in stufen]
        z = []
        for f in e.franchisen:
            zelle = [f"{f}" + (" <small>(heute)</small>" if f == e.person.franchise else "")]
            for s in stufen:
                wert = e.tabelle[s][f] if s in e.tabelle else round(e.praemien[f] + kk.kostenbeteiligung(s, f, e.person.kind))
                bester = min(e.franchisen, key=lambda ff: (e.tabelle[s][ff] if s in e.tabelle else
                                                             e.praemien[ff] + kk.kostenbeteiligung(s, ff, e.person.kind), -ff))
                zelle.append(f'<b class="gut">{chf(wert)}</b>' if f == bester else chf(wert))
            z.append(zelle)
        teile.append(f'<details><summary>{escape(e.person.name)}: Total pro Jahr nach Franchise und Gesundheitskosten'
                     f'</summary>' + tabelle(kopf, z, zahlen_ab=1, responsiv=False)
                     + '<p class="leise">Grün = günstigste Franchise bei diesen Kosten.</p></details>')
    # «lohnt sich erst ab» steht schon in der Vergleichstabelle
    hinweise = [h for e in ergebnisse.values() for h in e.hinweise if "Die tiefste Franchise lohnt sich erst ab" not in h]
    geschaetzt = any(e.geschaetzt for e in ergebnisse.values())
    fuss = ('<p class="leise">Prämien anderer Franchisen geschätzt mit dem gesetzlichen Höchstrabatt (70 % des Risikounterschieds, '
            'höchstens 50 % der Prämie). Genaue Prämien und Kassenvergleich: priminfo.admin.ch; eigene Offerten unter '
            '<code>krankenkasse.personen[].angebote</code> (Franchise: Prämie/Monat) eintragen. Wechsel oder Franchise-Änderung '
            'bis 30. November eingeschrieben, Erhöhung der Franchise auch bei der eigenen Kasse.</p>' if geschaetzt else "")
    return karte("Krankenkasse: Franchise und Modell", f'<div class="kpis">{kpis}</div>' + policen_html
                 + "<h2>Franchisen-Vergleich</h2>" + vergleich + "".join(teile)
                 + "<h2>Empfehlungen</h2>" + hinweisliste(hinweise)
                 + fuss + "<details><summary>Angaben bearbeiten</summary>" + form + "</details>")



# ---------------------------------------------------------------- Frühpensionierung

def fruehpension_karte(k: dict, db) -> str:
    import fruehpension as fp
    frei = vm.nettovermoegen(db)["frei"]
    varianten = fp.vergleich(k, frei)
    frueh = fp.fruehestes_ohne_luecke(varianten)
    v65 = varianten[-1]
    kpis = "".join([
        kpi(str(frueh) if frueh is not None else "–", "Frühestes Alter ohne Pensionslücke", "",
            am.GRUEN if frueh is not None and frueh <= 62 else am.GELB if frueh is not None else am.ROT),
        kpi(chf(v65.einkommen), "Einkommen pro Jahr bei Pension mit 65"),
        kpi(chf(v65.bedarf), "Bedarf im Ruhestand pro Jahr"),
    ])
    zeilen = []
    for v in varianten:
        zeilen.append([licht(am.luecke_status(v.luecke, v.bedarf)) + f"<b>{v.alter}</b> ({v.jahr})",
                       f"{v.ahv_ab}", chf(v.ueberbrueckung), chf(v.ahv), chf(v.pk_rente), chf(v.kapital_rest), chf(v.verzehr),
                       f"<b>{chf(v.einkommen)}</b>", chf(-v.luecke) if v.luecke else "–"])
    tab = tabelle(["Rücktritt mit", "AHV ab", "Überbrückung", "AHV/Jahr", "PK-Rente/Jahr", "Kapital danach",
                   "Kapitalverzehr/Jahr", "Einkommen/Jahr", "Lücke"], zeilen)
    diagramm = dg.saeulen([str(v.alter) for v in varianten],
                          {"AHV": [v.ahv for v in varianten], "Pensionskasse": [v.pk_rente for v in varianten],
                           "Kapitalverzehr": [v.verzehr for v in varianten]},
                          linie_bei=v65.bedarf, linie_text=f"Bedarf {chf(v65.bedarf)}")
    hinweise = sorted({h for v in varianten for h in v.hinweise})
    erklaerung = ('<p class="leise">Alle Personen gehen im gleichen Alter in Pension. Pensionskasse: Guthaben bis zum Rücktritt '
                  '(Prognose der Kasse anteilig gekürzt), Umwandlungssatz pro Jahr vor 65 um '
                  f'{float((k.get("fruehpension") or {}).get("pk_kuerzung_uws", 0.2)):g} Prozentpunkte tiefer. AHV frühestens mit 63 '
                  '(−6,8 % pro Jahr); bis 65 Beiträge als Nichterwerbstätige (geschätzt). Überbrückung bis zur AHV = Bedarf minus PK-Renten, '
                  'aus dem Kapital. Das Sparen endet mit dem Rücktritt; das restliche Kapital wird bis zum gleichen Lebensende verzehrt. '
                  'Für die genaue Kürzung den Vorsorgeausweis bzw. die Kasse fragen.</p>')
    return karte("Frühpensionierung", f'<div class="kpis">{kpis}</div>' + diagramm + tab
                 + (hinweisliste(hinweise) if hinweise else "") + erklaerung)



# ---------------------------------------------------------------- Anlage-Check

def finanzplan(k: dict, db) -> str:
    import finanzplan as fp
    try:
        p = fp.rechnen(k, vm.nettovermoegen(db)["frei"])
    except Exception as e:  # noqa: BLE001
        import logging
        logging.getLogger("finanz").exception("Finanzplan")
        return karte("Finanzplan", f'<p class="leer">Finanzplan nicht berechenbar: {escape(str(e))}</p>')
    ampel = am.GRUEN if p.erfolg >= 90 else am.GELB if p.erfolg >= 70 else am.ROT
    kpis = ('<div class="kpis">'
            + kpi(f"{p.erfolg:.0f} %", f"Verläufe, in denen das Geld bis {p.end_alter} reicht", "", ampel)
            + kpi(chf(p.bedarf), "Bedarf im Ruhestand pro Jahr")
            + (kpi(chf(p.bedarf_sicher), "mit 90 % Sicherheit tragbar") if p.bedarf_sicher is not None else "")
            + kpi(chf(p.jahre[[z.jahr for z in p.jahre].index(p.pension_jahr)].vermoegen)
                  if p.pension_jahr in [z.jahr for z in p.jahre] else "–", f"Vermögen bei Pensionierung {p.pension_jahr}")
            + "</div>")
    serien = {"mittlere Rendite": [(z.jahr, max(0, z.vermoegen)) for z in p.jahre]}
    if p.perzentile:
        serien = {"gute Jahre (90 %)": p.perzentile[90], "Median": p.perzentile[50],
                  "schlechte Jahre (10 %)": p.perzentile[10], **serien}
    zeilen = [[str(z.jahr), escape(z.alter), z.phase, chf(z.einkommen), chf(z.sparen, True),
               chf(z.kapital) if z.kapital else "", chf(z.vermoegen)] for z in p.jahre]
    tab = ("<details><summary>Jahr für Jahr</summary>"
           + tabelle(["Jahr", "Alter", "Phase", "Lohn bzw. Renten", "Sparen / Entnahme", "Kapital PK/3a", "Vermögen Ende Jahr"],
                     zeilen, zahlen_ab=3, responsiv=True, filter=True) + "</details>")
    annahmen = (f'<p class="leise">Heutige Franken. Reale Rendite {p.rendite_real:g} % pro Jahr (Risikoprofil unter '
                f'Vermögen → Anlage-Check, minus Teuerung), Schwankung {p.sigma:g} %; {fp.PFADE} simulierte Verläufe. '
                'Bis zur Pensionierung wächst das freie Vermögen mit dem Sparpotenzial; PK und 3a kommen bei der '
                'Pensionierung nach Kapitalbezugssteuer dazu. Danach deckt das Vermögen, was AHV, PK-Renten (ohne '
                'Teuerungsausgleich), Renten aus dem Ausland und Kinderrenten am Bedarf nicht decken; der Bedarf versteht '
                'sich inkl. Steuern. Endalter unter <code>finanzplan.bis_alter</code> (Standard 95). Keine Prognose – '
                'eine Bandbreite, wie sich Entscheide auswirken.</p>')
    return (kpis + karte("Vermögen über die Jahre", dg.linie(serien) + hinweisliste(p.hinweise))
            + ziele_karte(k, p) + karte("Plan", tab + annahmen))


def ziele_karte(k: dict, p) -> str:
    """Lebensziele mit Preis und Termin – im Finanzplan als Ausgabe im jeweiligen Jahr."""
    zeilen = []
    roh = list(k.get("ziele") or [])
    for z in p.ziele:
        i = next((n for n, r in enumerate(roh) if str(r.get("name")) == z["name"] and int(r.get("jahr") or 0) == z["jahr"]), -1)
        zeilen.append([escape(z["name"]) + (' <small class="leise">(muss)</small>' if z["art"] == "muss" else ""),
                       str(z["jahr"]), chf(z["betrag"]), chf(z["sparrate"]),
                       licht(am.GRUEN) + " aus dem Vermögen gedeckt" if z["gedeckt"] else licht(am.GELB) + " dafür sparen",
                       '<a href="fahrzeuge">unter Fahrzeuge</a>' if z.get("fahrzeug") else
                       f'<form method="post" action="finanzplan/ziel_loeschen"><input type="hidden" name="i" value="{i}">'
                       '<button class="zweit klein loeschen">Entfernen</button></form>'])
    tab = (tabelle(["Ziel", "Jahr", "Betrag", "Sparrate/Monat", "Deckung", ""], zeilen, zahlen_ab=1, responsiv=True) if zeilen
           else '<p class="leise">Noch keine Ziele. Was ist dir wichtig – eine grosse Reise, die Ausbildung der Kinder, '
                'ein Auto, früher aufhören? Mit Preis und Jahr rechnet der Finanzplan sie mit ein.</p>')
    vergleich = ""
    if p.erfolg_ohne_ziele is not None:
        vergleich = (f'<p>Mit den Zielen reicht das Geld in {p.erfolg:.0f} % der Verläufe, ohne sie in '
                     f'{p.erfolg_ohne_ziele:.0f} %.</p>')
    form = ('<details class="nicht-drucken"' + ("" if zeilen else " open") + '><summary>Ziel erfassen</summary>'
            '<form method="post" action="finanzplan/ziel"><div class="felder">'
            '<label>Was<input name="name" required placeholder="z. B. Weltreise"></label>'
            '<label>Betrag (heutige Franken)<input name="betrag" inputmode="decimal" required></label>'
            f'<label>Jahr<input name="jahr" inputmode="numeric" required value="{date.today().year + 3}"></label>'
            '<label>Wichtigkeit<select name="art"><option value="wunsch">Wunsch</option>'
            '<option value="muss">Muss</option></select></label></div>'
            '<div class="zeile"><button>Ziel speichern</button></div></form></details>')
    return karte("Lebensziele", vergleich + tab + form + '<p class="leise">Sparrate = Betrag geteilt durch die Monate bis '
                 'zum Ziel, ohne Zins. «Aus dem Vermögen gedeckt» heisst: Das freie Vermögen im mittleren Verlauf ist im '
                 'Zieljahr grösser als der Betrag.</p>')


def lebensereignisse(k: dict, db, q: dict | None = None) -> str:
    import lebensereignisse as le
    teile = ['<p class="leise">Was passiert, wenn …? Näherungen für die Planung mit deinen Daten – keine Rechts- oder '
             'Sozialversicherungsauskunft. Bei einem echten Fall RAV, Arbeitslosenkasse bzw. Fachstelle beiziehen.</p>']
    # Stellenverlust
    for p in k["personen"]:
        if not float(p.get("lohn_brutto") or 0):
            continue
        s = le.stellenverlust(k, db, p["name"])
        ampel = am.GRUEN if s.reicht_monate is None or s.reicht_monate >= 12 else am.GELB if s.reicht_monate >= 6 else am.ROT
        kpis = ('<div class="kpis">'
                + kpi(f"{s.satz} %", f"Taggeld CHF {s.taggeld:,.0f} brutto".replace(",", "'"))
                + kpi(chf(s.alv_monat), "Arbeitslosenentschädigung netto/Monat")
                + kpi(f"{s.taggelder}", f"Taggelder ≈ {s.bezug_monate:g} Monate")
                + kpi(chf(s.luecke_alv, True) if s.luecke_alv > 0 else "keine", "Lücke pro Monat während des Bezugs")
                + kpi("reicht" if s.reicht_monate is None else f"{s.reicht_monate:g} Mt.", "so lange deckt die Reserve",
                      "", ampel)
                + "</div>")
        detail = tabelle(["", "pro Monat"], [
            ["Ausgaben des Haushalts (" + escape(s.ausgaben_quelle) + ")", chf(s.ausgaben)],
            ["Lohn der anderen Person(en), netto", chf(s.andere_einkommen)],
            ["Arbeitslosenentschädigung, netto", chf(s.alv_monat)],
            ["Saldo während des Bezugs", chf(-s.luecke_alv, True)],
            ["Saldo danach (ohne neue Stelle)", chf(-s.luecke_danach, True)],
            ["Reserve auf Bankkonten (gesamt)", chf(s.reserve)]], zahlen_ab=1)
        teile.append(karte(f"Stellenverlust: {escape(p['name'])}", kpis + hinweisliste(s.hinweise) + detail))
    # Trennung
    t = le.trennung(k, db)
    if t:
        zeilen = [[escape(a.person), chf(a.vermoegen), chf(a.eigengut), chf(a.anspruch), chf(a.ausgleich, True),
                   chf(a.pk_heute), chf(a.pk_ausgleich, True)] for a in t.anteile]
        budget = [[escape(a.person), chf(a.netto_monat), chf(a.kosten_allein), chf(a.netto_monat - a.kosten_allein, True)]
                  for a in t.anteile]
        teile.append(karte("Trennung" + (" bzw. Scheidung" if t.verheiratet else " (Konkubinat)"), (
            hinweisliste(t.hinweise)
            + tabelle(["Person", "Vermögen heute", "Eigengut", "Anspruch", "Ausgleich", "PK heute", "PK-Teilung"],
                      zeilen, zahlen_ab=1, responsiv=True)
            + "<h2>Zwei Haushalte</h2>"
            + tabelle(["Person", "Nettolohn/Monat", "typische Kosten allein (BFS)", "frei"], budget, zahlen_ab=1,
                      responsiv=True)
            + '<p class="leise">Vermögen heute: eigene Konten und 3a, gemeinsame Konten und Liegenschaft je nach Anteil. '
              + ("Errungenschaftsbeteiligung: Eigengut bleibt, die Errungenschaft beider wird hälftig geteilt; PK: "
                 "Hälfte der Differenz der während der Ehe angesparten Guthaben. " if t.verheiratet else "")
              + 'Typische Kosten allein: Konsum, Versicherungen, Krankenkasse und Steuern eines Einpersonenhaushalts '
                '(BFS 2020–2021). Unterhalt, Gerichts- und Anwaltskosten sind nicht gerechnet.</p>')))
    # Geld im Paar
    gem = None
    try:
        gem = float(((q or {}).get("gemeinsam") or [""])[0]) if (q or {}).get("gemeinsam") else None
    except ValueError:
        gem = None
    a = le.aufteilung(k, db, gem)
    if a:
        namen = list(a.netto)
        zeilen = [["Nettolohn (geschätzt)", *[chf(a.netto[n]) for n in namen], ""]]
        for v in a.varianten:
            zeilen.append([escape(v.name), *[(f"zahlt {chf(v.beitraege[n])}" if v.beitraege[n] >= 0 else
                                              f"erhält {chf(-v.beitraege[n])}") + f" · frei {chf(v.frei[n])}"
                                             for n in namen], ""])
        zeilen.append(["Rente im Alter (AHV + PK, grob)", *[chf(a.renten[n]) + "/Jahr" for n in namen], ""])
        form = (f'<form method="get" action="lebensereignisse" class="zeile nicht-drucken"><label>Gemeinsame Kosten pro Monat '
                f'<input name="gemeinsam" inputmode="decimal" value="{a.gemeinsam}" style="width:7em"></label>'
                '<button class="zweit">Neu rechnen</button></form>')
        teile.append(karte("Geld im Paar: Kosten fair aufteilen", (
            f'<p>Gemeinsame Kosten <b>{chf(a.gemeinsam)}</b> pro Monat ({escape(a.quelle)}).</p>'
            + tabelle(["", *[escape(n) for n in namen], ""], zeilen, zahlen_ab=1, responsiv=True)
            + hinweisliste(a.hinweise) + form
            + '<p class="leise">Nettolohn ≈ 87 % des Bruttolohns. «Gleich viel frei»: Beide behalten nach den gemeinsamen '
              'Kosten gleich viel für sich. Dauerhaft unter «gemeinsame_ausgaben_monat» in den Einstellungen.</p>')))
    return "".join(teile)


def wertschriften_karte(k: dict, db) -> str:
    import wertschriften as ws
    importieren = ('<details class="nicht-drucken"><summary>Positionen importieren</summary>'
                   '<p class="leise">Am einfachsten kommen die Positionen mit dem E-Steuerauszug der Bank (XML) unter '
                   '«Steuern». Sonst eine eigene Liste (z. B. Export des Depots) mit Kopfzeile '
                   '<code>Datum;Depot;ISIN;Name;Kategorie;Währung;Menge;Kurs;Wert CHF</code> – Kategorie z. B. SHARE, FUND, '
                   'BOND. Import-Ordner: <code>depot*.csv</code>.</p>'
                   '<form method="post" action="vermoegen/wertschriften" enctype="multipart/form-data" class="zeile">'
                   '<input type="file" name="datei" accept=".csv,text/csv" required><button class="zweit">Importieren</button>'
                   '</form></details>')
    u = ws.uebersicht(k, db)
    if not u:
        return '<div id="wertschriften"></div>' + karte("Wertschriften", '<p class="leise">Noch keine Positionen. Mit Positionen zeigt die App Anlageklassen, '
                     'Regionen, Währungen, Rendite und laufende Kosten – und der Anlage-Check rechnet mit der echten '
                     'Aktienquote.</p>' + importieren)
    kpis = ('<div class="kpis">' + kpi(chf(u.wert), f"Wert per {u.stichtag[8:10]}.{u.stichtag[5:7]}.{u.stichtag[:4]}")
            + kpi(f"{sum(v for kl, v in u.klassen.items() if kl in ws.AKTIENARTIG) / u.wert * 100:.0f} %" if u.wert else "–",
                  "Aktienquote")
            + kpi(f"{sum(v for w, v in u.waehrungen.items() if w != 'CHF') / u.wert * 100:.0f} %" if u.wert else "–",
                  "Fremdwährungen")
            + kpi("?" if u.ohne_ter and not u.kosten else chf(u.kosten) + ("+" if u.ohne_ter else ""),
                  "laufende Kosten pro Jahr (TER)")
            + (kpi(f"{u.rendite:+.1f} %", "Rendite seit Vorjahr (unveränderte Positionen)") if u.rendite is not None else "")
            + "</div>")
    aufteilung = ('<div class="raster">' + "".join(
        f"<div><h2>{titel}</h2>{dg.balken_liste(list(d.items()))}</div>"
        for titel, d in (("Anlageklasse", u.klassen), ("Region", u.regionen), ("Währung", u.waehrungen))) + "</div>")
    zeilen = []
    for p in u.positionen:
        ter = (f'<input name="ter_{escape(p.isin)}" value="{"" if p.ter is None else f"{p.ter:g}"}" inputmode="decimal" '
               'style="width:5em" placeholder="%">') if p.fonds and p.isin else ("–" if not p.fonds else "")
        zeilen.append([escape(p.name) + (f'<br><small class="leise">{escape(p.isin)} · {escape(p.depot)}</small>'
                                         if p.isin else f'<br><small class="leise">{escape(p.depot)}</small>'),
                       escape(p.klasse) + (" (Fonds)" if p.fonds else ""), escape(p.region), escape(p.waehrung),
                       f"{p.menge:g}", chf(p.wert), f"{p.anteil:.1f} %",
                       "" if p.rendite is None else f"{p.rendite:+.1f} %", ter])
    tab = ('<form method="post" action="vermoegen/wertschriften/ter">'
           + tabelle(["Titel", "Klasse", "Region", "Währung", "Menge", "Wert", "Anteil", "Rendite", "TER %"], zeilen,
                     zahlen_ab=4, responsiv=True, filter=True)
           + '<div class="zeile nicht-drucken"><button class="zweit">Kosten (TER) speichern</button></div></form>')
    h = ws.hinweise(u)
    return '<div id="wertschriften"></div>' + karte("Wertschriften", kpis + aufteilung + (hinweisliste(h) if h else "") + tab
                 + '<p class="leise">Rendite = Wertänderung plus Erträge gegenüber dem Vorjahr, nur für Positionen mit gleicher '
                 'Stückzahl. Anlageklasse und Region bei Fonds aus dem Namen geschätzt. Keine Kurse in Echtzeit – Stand ist '
                 'der Stichtag des Imports.</p>' + importieren)


def anlage_karte(k: dict, db) -> str:
    import anlage as an
    c = an.pruefen(k, db)
    cfg = an.konfiguration(k)
    if not c.finanz_total:
        return karte("Anlage-Check", '<p class="leise">Saldi erfassen oder Kontoauszüge importieren.</p>')
    nicht_angelegt = max(0, c.anlegbar - c.depot)
    kpis = "".join([
        kpi(chf(c.finanz_total), "Finanzvermögen (Konten, Depot, Krypto)"),
        kpi(f"{c.cash_anteil:.0f} %", "auf Konten", "", am.GELB if nicht_angelegt > 20000 else am.GRUEN),
        kpi(f"{c.aktien_ist:.0f} %", f"in Aktien/Krypto (Ziel langfristiger Topf {c.aktien_soll:.0f} %)"),
        kpi(chf(c.opportunitaet), "möglicher Mehrertrag pro Jahr", "", am.GELB if c.opportunitaet > 2000 else am.GRUEN),
    ])
    zeilen = [[escape(t.name), chf(t.betrag), escape(t.horizont), escape(t.empfehlung)] for t in c.toepfe]
    zeilen.append(["<b>Total</b>", f"<b>{chf(sum(t.betrag for t in c.toepfe))}</b>", "", ""])
    tab = tabelle(["Topf", "Betrag", "Horizont", "Umsetzung"], zeilen, zahlen_ab=1)
    kurz = sum(t.betrag for t in c.toepfe if t.horizont not in ("offen", "über 10 Jahre"))
    uebrig = sum(t.betrag for t in c.toepfe if t.horizont == "offen" and not t.name.startswith("Krypto"))
    toepfe = dg.saeulen(["Soll", "Ist"],
                        {"Reserve und zweckgebunden": [kurz, 0], "Langfristig angelegt": [c.toepfe[-1].betrag, c.depot],
                         "Konten": [0, c.liquide], "Krypto": [c.krypto, c.krypto], "Übriges": [uebrig, uebrig]})
    risiko = "".join(f'<option value="{r}"{" selected" if r == cfg["risiko"] else ""}>{r} ({cfg["aktienquote"][r]} % Aktien, '
                     f'{cfg["rendite"][r]:g} % Rendite)</option>' for r in ("tief", "mittel", "hoch"))
    form = f"""<form method="post" action="vermoegen/anlage"><div class="felder">
<label>Risikoprofil langfristiger Topf<select name="risiko">{risiko}</select></label>
<label>Zins Konto %<input name="zins_konto" value="{cfg['zins_konto']:g}" inputmode="decimal"></label>
<label>Zins sichere Anlage %<input name="zins_sicher" value="{cfg['zins_sicher']:g}" inputmode="decimal"></label></div>
<div class="zeile"><button class="zweit">Speichern</button></div></form>"""
    fuss = ('<p class="leise">Vorsorge 3b (verpfändet), Immobilie und Hypothek zählen nicht zum Finanzvermögen. Renditen sind '
            'langfristige Annahmen, keine Prognosen; keine Produktempfehlung. Das Risikoprofil hängt von Horizont, '
            'Verlusttoleranz und Einkommenssicherheit ab.</p>')
    return karte("Anlage-Check", f'<div class="kpis">{kpis}</div>' + tab + toepfe + hinweisliste(c.hinweise) + form + fuss)



def sparplan(k: dict, db) -> str:
    """Sparen und Anlegen: Reihenfolge, Sparplan pro Monat, Soll-Ist und Produktarten."""
    import sparplan as sp
    p = sp.rechnen(k, db)
    farbe = {sp.ERLEDIGT: am.GRUEN, sp.TEILWEISE: am.GELB, sp.OFFEN: am.GELB, sp.ENTFAELLT: ""}
    erster = next((s for s in p.schritte if s.status in (sp.OFFEN, sp.TEILWEISE)), None)
    drei = next((s for s in p.schritte if s.nr == 3), None)
    lang = next(s for s in p.schritte if s.nr == 6)
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(p.sparpotenzial), "Sparpotenzial pro Monat"),
        kpi(f"{erster.nr}. {escape(erster.titel)}" if erster else "alles erledigt", "nächster Schritt"),
        kpi(chf(lang.monat), "pro Monat langfristig anlegen"),
        *([kpi(chf(drei.einmalig), "3a dieses Jahr noch offen", "", am.GELB)] if drei and drei.einmalig > 50 else []),
    ]) + "</div>"
    zeilen = []
    for s in p.schritte:
        punkt = licht(farbe[s.status], s.status) if farbe[s.status] else '<span class="leise">–</span>'
        titel = f'{punkt} <b>{s.nr}. {escape(s.titel)}</b>' + (f' <a href="{s.seite}">→</a>' if s.seite else "")
        text = escape(s.text) + (f'<br><span class="leise">{escape(s.nutzen)}</span>' if s.nutzen else "")
        if s.status == sp.ENTFAELLT:
            titel, text = f'<span class="leise">{titel}</span>', f'<span class="leise">{text}</span>'
        zeilen.append([titel, f"<div>{text}</div>", chf(s.jetzt) if s.jetzt else "", chf(s.monat) if s.monat else ""])
    reihenfolge = (tabelle(["Schritt", "Stand", "Jetzt vom Konto", "Sparplan/Monat"], zeilen, zahlen_ab=2)
                   + (f'<p class="leise">«Jetzt vom Konto»: CHF {chf(p.ueberschuss)} liegen über Notreserve und '
                      'zweckgebundenem Geld auf Konten – in derselben Reihenfolge eingesetzt.</p>' if p.ueberschuss else "")
                   + '<p class="leise">Die Reihenfolge ist eine übliche Faustregel: zuerst Sicherheit, dann die steuerlich '
                   'günstigen Gefässe, dann das Anlegen. Sie ersetzt keine Beratung.</p>')
    verteilung = [(f"{s.nr}. {s.titel}", s.monat) for s in p.schritte if s.monat]
    plan_text = (dg.balken_liste(verteilung) if verteilung else
                 '<p class="leise">Kein Sparpotenzial erfasst.</p>')
    plan_text += ('<p class="leise">Verteilt das Sparpotenzial in der Reihenfolge oben: Lücken in Reserve und Schulden über '
                  '12 Monate, 3a mit dem Maximum pro erwerbstätige Person, Amortisation bis zur Fälligkeit, Lebensziele bis '
                  'zum Zieljahr, der Rest langfristig. Am einfachsten als Daueraufträge kurz nach dem Lohn.</p>')
    teile = [kpis, karte("Reihenfolge für den nächsten Franken", reihenfolge), karte("Sparplan pro Monat", plan_text)]
    if p.klassen:
        z = [[escape(x.name), chf(x.ist), chf(x.soll), chf(x.diff, vorzeichen=True)] for x in p.klassen]
        si = (tabelle(["Langfristiger Topf", "Ist", "Soll", "Differenz"], z, zahlen_ab=1, responsiv=False)
              + dg.saeulen(["Ist", "Soll"], {x.name: [x.ist, x.soll] for x in p.klassen})
              + f"<p><b>Nächster Kauf:</b> {escape(p.naechster_kauf)}</p>"
              + '<p class="leise">Langfristiger Topf = Konten und Depot ohne Notreserve, zweckgebundenes Geld und den Betrag '
                '«jetzt vom Konto» für Schulden, 3a und Ziele, plus Krypto. '
                'Ziel nach Risikoprofil (unter Vermögen → Anlage-Check). Ausgleichen über neue Käufe statt Verkäufe spart '
                'Kosten.</p>')
        teile.append(karte("Aufteilung Soll-Ist", si))
    z = [[escape(a.topf), escape(a.art), escape(a.achten)] for a in p.produktarten]
    pa = (tabelle(["Topf", "Produktart", "Worauf achten"], z)
          + '<p class="leise">Produktarten, keine Produkte oder Anbieter. Kosten und Bedingungen selbst vergleichen.</p>')
    if p.teure_fonds:
        pa += "<h3>Teure Fonds im Depot</h3>" + tabelle(
            ["Fonds", "Kosten (TER)", "Wert", "Kosten/Jahr"],
            [[escape(n), f"{t:.2f} %", chf(w), chf(w * t / 100)] for n, t, w in p.teure_fonds[:8]], zahlen_ab=1)
    teile.append(karte("Produktarten", pa))
    if p.hinweise:
        teile.append(karte("Hinweise", hinweisliste(p.hinweise)))
    return "".join(teile)


FAHRZEUG_FELDER = [
    ("name", "Name (z. B. VW Golf)", "text"), ("antrieb", "Antrieb", "antrieb"), ("person", "Halter/in", "person"),
    ("erstzulassung", "Erste Inverkehrsetzung", "month"), ("kaufdatum", "Gekauft am", "date"),
    ("kaufpreis", "Kaufpreis", "zahl"), ("wert", "Eigener Verkehrswert (leer = Schätzung)", "zahl"),
    ("wert_datum", "Wert per", "date"), ("km_jahr", "Kilometer pro Jahr", "zahl"),
    ("verbrauch", "Verbrauch pro 100 km (l bzw. kWh; leer = typisch)", "zahl"),
    ("gewicht_kg", "Gesamtgewicht kg (Verkehrssteuer BL)", "zahl"), ("verkehrssteuer_jahr", "Verkehrssteuer pro Jahr (leer = Schätzung)", "zahl"),
    ("versicherung_jahr", "Versicherung pro Jahr (leer = Policen)", "zahl"), ("parkplatz_monat", "Parkplatz/Garage pro Monat", "zahl"),
    ("finanzierung", "Finanzierung", "finanzierung"), ("leasing_rate", "Leasingrate pro Monat", "zahl"),
    ("leasing_ende", "Leasing bis", "date"), ("ersatz_jahr", "Ersetzen im Jahr (leer = nach 12 Jahren)", "zahl"),
    ("ersatz_preis", "Preis des nächsten Autos (leer = Kaufpreis)", "zahl"),
    ("modell", "Marke und Modell (für den Wartungsplan, z. B. Kia EV3)", "text"),
    ("km_stand", "Kilometerstand (leer, wenn ein Sensor verknüpft ist)", "zahl"), ("km_datum", "Kilometerstand per", "date"),
    ("service_datum", "Letzter Service am", "date"), ("service_km_stand", "Kilometerstand beim letzten Service", "zahl"),
    ("service_monate", "Serviceintervall Monate (leer = Plan)", "zahl"),
    ("service_intervall_km", "Serviceintervall km (leer = Plan)", "zahl"),
    ("reifen", "Reifen", "reifen"), ("garantie_jahre", "Garantie Jahre (leer = Plan)", "zahl"),
    ("garantie_km", "Garantie km (leer = Plan)", "zahl"),
]


def _fahrzeug_form(k: dict, f: dict, i: int | None) -> str:
    import fahrzeuge as fz
    personen = [p["name"] for p in k["personen"]]
    teile = []
    for feld, text, typ in FAHRZEUG_FELDER:
        wert = f.get(feld)
        w = "" if wert in (None, "") else str(wert)
        if typ == "antrieb":
            ein = '<select name="antrieb">' + "".join(
                f'<option value="{a}"{" selected" if w == a else ""}>{t}</option>' for a, t in fz.ANTRIEBE.items()) + "</select>"
        elif typ == "person":
            ein = '<select name="person"><option value="">gemeinsam</option>' + "".join(
                f'<option{" selected" if w == p else ""}>{escape(p)}</option>' for p in personen) + "</select>"
        elif typ == "reifen":
            ein = '<select name="reifen">' + "".join(
                f'<option value="{a}"{" selected" if (w or "wechsel") == a else ""}>{t}</option>'
                for a, t in (("wechsel", "Sommer- und Winterreifen (Wechsel)"), ("ganzjahr", "Ganzjahresreifen"))) + "</select>"
        elif typ == "finanzierung":
            ein = '<select name="finanzierung">' + "".join(
                f'<option value="{a}"{" selected" if (w or "kauf") == a else ""}>{t}</option>'
                for a, t in (("kauf", "gekauft"), ("leasing", "Leasing"))) + "</select>"
        else:
            art = {"month": ' type="month"', "date": ' type="date"', "zahl": ' inputmode="decimal"'}.get(typ, "")
            ein = f'<input name="{feld}"{art} value="{escape(w)}"{" required" if feld == "name" else ""}>'
        teile.append(f"<label>{escape(text)}{ein}</label>")
    plan = f.get("ersatz_planen") is not False
    teile.append(f'<label class="entfernen"><input type="checkbox" name="ersatz_planen" value="1"{" checked" if plan else ""}>'
                 'Ersatz im Finanzplan und unter Sparen einplanen</label>')
    versteckt = f'<input type="hidden" name="i" value="{i}">' if i is not None else ""
    return (f'<form method="post" action="fahrzeuge/speichern">{versteckt}<div class="felder">{"".join(teile)}</div>'
            f'<div class="zeile"><button>{"Speichern" if i is not None else "Fahrzeug hinzufügen"}</button></div></form>')


def _fahrzeug_wartung(k: dict, db, f: dict, a) -> str:
    """Wartung: Plan, Kilometerstand, nächster Service, Garantie, Arbeiten, Sensoren und Online-Abfrage."""
    import fahrzeuge as fz
    try:
        w = fz.wartung(f, a, db)
    except Exception as e:  # noqa: BLE001
        return f'<p class="leise">Wartung nicht berechenbar: {escape(str(e))}</p>'
    heute_ = date.today()
    info = [f"Plan: {escape(w.plan)}", f"Service alle {w.service_monate} Monate bzw. {chf(w.service_km)} km"]
    if w.km_stand is not None:
        info.append(f"Kilometerstand {chf(w.km_stand)} ({escape(w.km_quelle)})")
    info.append(f"{chf(w.km_jahr)} km pro Jahr ({escape(w.km_jahr_quelle)})")
    kpis_ = []
    if w.naechster:
        tage = (w.naechster - heute_).days
        st_ = am.ROT if tage < 0 else am.GELB if tage <= 60 or (w.rest_km is not None and w.rest_km <= 2000) else am.GRUEN
        kpis_.append(kpi(f"{w.naechster:%m.%Y}", "nächster Service" + (f" · noch {chf(w.rest_km)} km"
                                                                       if w.rest_km is not None else ""), "", st_,
                         woher_=woher(k, db, f"Früheres von Zeit und Kilometern: {escape(w.grund)}. "
                                             "Nach dem Service Datum und Kilometerstand unter «Angaben bearbeiten» "
                                             "eintragen – dann beginnt das Intervall neu.", [])))
    if w.garantie_ende:
        kpis_.append(kpi(f"{w.garantie_ende:%m.%Y}", "Garantie bis" + (f" bzw. {chf(w.garantie_km)} km"
                                                                       if w.garantie_km else ""), "",
                         am.GELB if 0 <= (w.garantie_ende - heute_).days <= 120 else ""))
    if w.reifen == "wechsel":
        r_dat, r_art = fz.reifen_naechster(heute_)
        kpis_.append(kpi(f"{r_dat:%d.%m.%Y}", f"{r_art} montieren" + (" – überfällig, falls noch nicht gemacht"
                                                                         if r_dat < heute_ else ""), "",
                         am.ROT if w.reifendruck_warnung else am.GELB if r_dat < heute_ else ""))
    else:
        kpis_.append(kpi("Ganzjahr", "Reifen – kein Wechsel", "", am.ROT if w.reifendruck_warnung else ""))
    zeilen = [[escape(t), f"{d:%m.%Y}" if d else "–", chf(b) if b else "–"] for t, d, b in w.arbeiten]
    quellen = "".join(f'<li>{f"<a href={chr(34)}{escape(u)}{chr(34)} target={chr(34)}_blank{chr(34)} rel={chr(34)}noopener{chr(34)}>{escape(t)}</a>" if u else escape(t)}</li>'
                      for t, u in w.quellen)
    pruef = ""
    if w.pruefen:
        pruef = (f'<div class="hinweis warn"><p>Diese Intervalle stammen aus der Online-Abfrage über die KI'
                 f'{" (die KI war unsicher)" if (f.get("wartung") or {}).get("unsicher") else ""} – mit dem Serviceheft '
                 f'vergleichen.</p><form method="post" action="fahrzeuge/wartung_pruefen" class="aktionen">'
                 f'<input type="hidden" name="i" value="{a.i}"><button name="aktion" value="ok" class="klein">Stimmt</button>'
                 '<button name="aktion" value="weg" class="zweit klein">Verwerfen</button></form></div>')
    online = ""
    if not fz.plan_fuer(f):
        ki_an = bool((k.get("ki") or {}).get("aktiv"))
        online = (f'<form method="post" action="fahrzeuge/wartung_online" class="zeile" data-status="Frage die KI …">'
                  f'<input type="hidden" name="i" value="{a.i}"><button class="zweit klein"{"" if ki_an else " disabled"}>'
                  'Wartungsplan online abfragen</button><span class="leise">'
                  + (" über die KI-Aufgabe von Home Assistant" if ki_an else
                     " – braucht die KI-Aufgabe (Einstellungen → KI aktiv)") + "</span></form>")
    sensoren = ""
    if f.get("sensoren"):
        sensoren = ('<p class="leise">Sensoren aus Home Assistant'
                    + (f" (Gerät «{escape(str(f.get('geraet')))}»)" if f.get("geraet") else "") + ": "
                    + ", ".join(f"{fz.ROLLEN.get(r, r)} <code>{escape(e)}</code>" for r, e in f["sensoren"].items())
                    + f'</p><form method="post" action="fahrzeuge/loesen" class="zeile"><input type="hidden" name="i" '
                      f'value="{a.i}"><button class="zweit klein">Verknüpfung lösen</button></form>')
    return ("<h3>Wartung</h3>" + (f'<div class="kpis">{"".join(kpis_)}</div>' if kpis_ else "")
            + '<p class="leise">' + " · ".join(info) + "</p>" + pruef
            + tabelle(["Arbeit laut Plan", "nächstes Mal", "bei km"], zeilen, zahlen_ab=2)
            + (f'<ul class="leise">{quellen}</ul>' if quellen else "") + online + sensoren)


def _fahrzeug_ha_karte(k: dict, db) -> str:
    import fahrzeuge as fz
    import os as _os
    gefunden = fz.gefundene(db)
    liste_ = fz.liste(k)
    zeilen = []
    for g in gefunden:
        verkn = next((f["name"] for f in liste_ if f.get("geraet") == g.name), "")
        werte = "<br>".join(f"{fz.ROLLEN[r]}: {escape(g.werte.get(r, ''))} <small class=\"leise\">{escape(e)}</small>"
                            for r, e in g.sensoren.items())
        if verkn:
            aktion = f'<span class="chip gut">verknüpft mit {escape(verkn)}</span>'
        else:
            opt = "".join(f'<option value="{i}"{" selected" if fz.zu_fahrzeug(g, f) else ""}>{escape(f["name"])}</option>'
                          for i, f in enumerate(liste_))
            aktion = (f'<form method="post" action="fahrzeuge/verknuepfen" class="aktionen"><input type="hidden" '
                      f'name="geraet" value="{escape(g.name)}"><select name="i">{opt}</select>'
                      '<button class="klein">Verknüpfen</button></form>')
        zeilen.append([f"<span><b>{escape(g.name)}</b><br><small class=\"leise\">{escape(g.hersteller)} {escape(g.modell)}"
                       "</small></span>", f"<span>{werte}</span>", aktion])
    im_ha = bool(_os.environ.get("SUPERVISOR_TOKEN"))
    knopf = (f'<form method="post" action="fahrzeuge/ha_suchen" class="zeile" data-status="Suche Fahrzeuge …">'
             f'<button class="zweit"{"" if im_ha else " disabled"}>In Home Assistant suchen</button>'
             + ("" if im_ha else '<span class="leise"> – nur wenn die App im Home Assistant läuft</span>') + "</form>")
    erkl = erklaerung(
        "<p>Die App fragt Home Assistant nach allen Sensoren, die zu einem Gerät gehören und nach Kilometern, Service, "
        "Inspektion oder Reifen aussehen (Entitäts-ID, Name oder Einheit km). Ein Gerät mit Kilometerzähler gilt als "
        "Fahrzeug – z. B. aus «Kia Uvo / Hyundai Bluelink», BMW, Mercedes, VW, Tesla oder Renault.</p>"
        '<ul class="hinweise"><li><b>Kilometerstand:</b> odometer, mileage, Kilometerstand – ergibt die gemessene '
        "Fahrleistung pro Jahr.</li><li><b>km bis Service:</b> z. B. «Next Service Distance» (Kia Connect) – kommt "
        "direkt vom Hersteller und hat Vorrang vor dem Plan.</li><li><b>Tage bis Service / Service-Termin</b> "
        "(VW, Mercedes, BMW).</li><li><b>Reifendruck-Warnung:</b> Binärsensor – gibt sofort eine Erinnerung.</li></ul>"
        "<p>Nach dem Verknüpfen liest die App die Werte einmal am Tag. Fehlt ein Sensor, über den YAML-Editor unter "
        "<code>fahrzeuge[].sensoren</code> von Hand ergänzen (Rollen: km, service_km, service_tage, service_datum, "
        "reifendruck).</p>", "Wie werden die Sensoren gefunden?")
    inhalt = (f'<div class="erklaer-zeile"><span class="leise">Wie werden die Sensoren gefunden?</span> {erkl}</div>'
              + knopf + (tabelle(["Gerät", "erkannte Sensoren", ""], zeilen, zahlen_ab=9) if zeilen else
                         '<p class="leise">Noch nicht gesucht bzw. kein Gerät mit Kilometerzähler gefunden.</p>'))
    return karte("Sensoren aus Home Assistant", inhalt)


def fahrzeuge(k: dict, db) -> str:
    """Fahrzeuge: Wert, Kosten pro Jahr und Kilometer mit TCS-Vergleich, Leasing, Ersatz, MFK."""
    import fahrzeuge as fz
    liste_ = fz.liste(k)
    autos = fz.alle(k, db)
    teile = []
    if autos:
        total = sum(a.total for a in autos)
        budget_mob = None
        try:
            import budget as bu
            a_ = bu.auswerten(k, db)
            if a_:
                budget_mob = next((j for n, j, _ in a_.kategorien if n == "Mobilität"), None)
        except Exception:  # noqa: BLE001
            pass
        teile.append('<div class="kpis">' + "".join([
            kpi(chf(sum(a.wert for a in autos)), "Wert (steuerbares Vermögen)"),
            kpi(chf(total), "Kosten pro Jahr (gerechnet)"),
            kpi(chf(total / 12), "pro Monat"),
            *([kpi(chf(budget_mob), "Mobilität laut Budget (inkl. ÖV)")] if budget_mob else []),
        ]) + "</div>")
    for a, f in zip(autos, liste_):
        zeilen = [[escape(n), chf(v)] for n, v in a.kosten.items()]
        zeilen.append(["<b>Total pro Jahr</b>", f"<b>{chf(a.total)}</b>"])
        zeilen.append([f"TCS-Musterauto bei {chf(a.km_jahr)} km (Kaufpreis {chf(fz.TCS['kaufpreis'])})",
                       f'<span class="leise">{chf(a.tcs_jahr)}</span>'])
        info = [f"{fz.ANTRIEBE[a.antrieb]}" + (" · Leasing" if a.leasing else ""),
                f"Wert CHF {chf(a.wert)} ({escape(a.wert_quelle)})" if not a.leasing else escape(a.wert_quelle)]
        if a.rp_km:
            info.append(f"{a.rp_km} Rappen pro km (TCS-Musterauto {fz.TCS['rp_km']})")
        if a.mfk:
            info.append(f"nächste MFK {a.mfk:%m.%Y}")
        if a.leasing_ende:
            info.append(f"Leasing bis {a.leasing_ende:%m.%Y}")
        if a.ersatz_jahr:
            info.append(f"Ersatz {a.ersatz_jahr}: rund CHF {chf(a.ersatz_betrag)} nach Abzug des Restwerts"
                        + ("" if f.get("ersatz_planen") is not False else " (nicht eingeplant)"))
        loeschen = (f'<form method="post" action="fahrzeuge/loeschen" class="zeile"><input type="hidden" name="i" value="{a.i}">'
                    '<button class="zweit klein loeschen" onclick="return confirm(\'Fahrzeug entfernen?\')">Entfernen'
                    '</button></form>')
        teile.append(karte(a.name, '<p class="leise">' + " · ".join(info) + "</p>"
                           + tabelle(["Kosten", "CHF/Jahr"], zeilen) + hinweisliste(a.hinweise)
                           + _fahrzeug_wartung(k, db, f, a)
                           + f"<details><summary>Angaben bearbeiten</summary>{_fahrzeug_form(k, f, a.i)}{loeschen}</details>"))
    if autos:
        teile.append(_fahrzeug_ha_karte(k, db))
    teile.append(karte("Fahrzeug erfassen", (f"<details{'' if autos else ' open'}><summary>Neues Fahrzeug</summary>"
                                              + _fahrzeug_form(k, {}, None) + "</details>")))
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in fz.QUELLEN)
    teile.append(karte("Annahmen und Quellen", (
        '<p class="leise">Verkehrswert ohne eigene Angabe: −25 % im ersten Jahr, dann −15 % pro Jahr. Gekaufte Fahrzeuge '
        'erscheinen unter Vermögen als Konto der Art «Fahrzeug» (Motorfahrzeuge gehören zum steuerbaren Vermögen, Hausrat '
        'nicht); Leasingfahrzeuge nicht. Energie: Benzin CHF 1.71/l, Strom 28 Rp./kWh (TCS 2026); Unterhalt und Reifen '
        '7 Rp./km, elektrisch 5 Rp./km (Schätzung); Verkehrssteuer BL CHF 0.29 pro kg Gesamtgewicht, sonst Schätzung 500; '
        'Vignette 40. Versicherung aus den Motorfahrzeug-Policen unter Versicherungen, sonst eigene Angabe. Der Ersatz '
        'erscheint als Lebensziel im Finanzplan und unter Sparen &amp; Anlegen. MFK: nach 5, dann 3, danach alle 2 Jahre.'
        f'</p><ul>{links}</ul>')))
    return "".join(teile)


SOLAR_FELDER = [
    ("investition", "Investition (CHF)", "zahl"), ("investition_jahr", "Jahr der Investition", "zahl"),
    ("foerderung", "Förderung / Einmalvergütung (CHF)", "zahl"), ("leistung_kwp", "Leistung (kWp)", "zahl"),
    ("unterhalt_jahr", "Unterhalt pro Jahr (leer = 1 % der Investition)", "zahl"),
    ("lebensdauer", "Lebensdauer in Jahren (leer = 25)", "zahl"),
    ("strombezug_jahr", "Eigene Stromkosten pro Jahr (BL: Einspeisung netto)", "zahl"),
    ("wechselrichter_jahr", "Wechselrichter eingebaut (Jahr)", "zahl"),
    ("wechselrichter_kosten", "Wechselrichter Kosten (leer = 12 % der Investition)", "zahl"),
    ("batterie_jahr", "Batterie eingebaut (Jahr)", "zahl"), ("batterie_kosten", "Batterie Kosten", "zahl"),
    ("sensor_praefix", "Präfix der vZEV-Sensoren (leer = vzev)", "text"),
    ("mieter_jahr", "Von Hand: Verkauf an Mieter pro Jahr", "zahl"),
    ("eigen_jahr", "Von Hand: Wert Eigenverbrauch pro Jahr", "zahl"),
    ("export_jahr", "Von Hand: Einspeisevergütung pro Jahr", "zahl"),
]


def solar(k: dict, db) -> str:
    """Solaranlage und vZEV: Werte aus der vZEV-App, Rendite, Steuern, Komponenten, Finanzplan."""
    import solar as so
    c = so.cfg(k)
    a = so.auswerten(k, db)
    teile = []
    if a:
        j = a.jahr
        teile.append('<div class="kpis">' + "".join([
            kpi(chf(j.total) if j else "–", "Wertschöpfung pro Jahr"),
            kpi(chf(a.nutzen_jahr), "Nutzen nach Unterhalt und Steuern"),
            kpi(f"{a.rendite:g} %" if a.rendite is not None else "–", "Rendite pro Jahr (über die Lebensdauer)"),
            kpi(f"{a.amortisation_jahre:g} Jahre" if a.amortisation_jahre else "–", "bis die Anlage bezahlt ist"),
        ]) + "</div>")
        if j:
            z = [["Verkauf an Mieter", chf(j.mieter), "Einnahme, steuerbar"],
                 ["Eigenverbrauch", chf(j.eigen), "tiefere Stromrechnung, nicht steuerbar"],
                 ["Einspeisung", chf(j.export), "Einnahme, in BL netto steuerbar"],
                 ["− Unterhalt", chf(-a.unterhalt), "Reinigung, Versicherung, Zähler, Reparaturen"],
                 ["− Steuern auf den Ertrag", chf(-a.steuer_ertrag), f"auf rund CHF {chf(a.einkommen_steuerbar)} "
                                                                     "zum Grenzsteuersatz"],
                 ["<b>Nutzen pro Jahr</b>", f"<b>{chf(a.nutzen_jahr)}</b>", ""]]
            prod = f" · Produktion rund {chf(j.produktion)} kWh" if j.produktion else ""
            teile.append(karte("Ertrag pro Jahr", tabelle(["Posten", "CHF", ""], z, zahlen_ab=1)
                               + f'<p class="leise">Quelle: {escape(j.quelle)}{prod}.</p>'))
        if a.investition:
            z = [["Investition", chf(a.investition)], ["− Förderung", chf(-a.foerderung)],
                 ["− Steuerersparnis durch den Abzug", chf(-a.steuer_ersparnis)],
                 ["<b>Netto bezahlt</b>", f"<b>{chf(a.netto_investition)}</b>"]]
            teile.append(karte("Investition und Rendite", tabelle(["", "CHF"], z)
                               + f'<p class="leise">Rendite: interner Zinsfuss über {a.lebensdauer} Jahre mit '
                                 f'{so._zahl(c.get("degradation"), 0.5):g} % weniger Leistung pro Jahr'
                               + (f", Ende der Lebensdauer um {a.ende_jahr}" if a.ende_jahr else "") + '. Zum Vergleich: '
                                 'Amortisieren der Hypothek «bringt» den Hypothekarzins nach Steuern.</p>'))
        if a.komponenten:
            z = [[escape(b["name"]), str(b["letzte"]), str(b["letzte"] + b["lebensdauer"]), chf(b["kosten"])]
                 for b in a.komponenten]
            teile.append(karte("Komponenten", tabelle(["Teil", "eingebaut", "Ersatz um", "Kosten"], z, zahlen_ab=3)
                               + '<p class="leise">Erscheinen in der Erneuerungsplanung unter <a href="wohnen">Wohnen</a>. '
                                 'Im <a href="finanzplan">Finanzplan</a> zählen Verkauf und Einspeisung ab der '
                                 'Pensionierung als Einnahme, solange die Anlage läuft.</p>'))
        if a.offene or a.ueberfaellig:
            teile.append(karte("Rechnungen an die Mieter", f"<p>Offen CHF {chf(a.offene)}"
                               + (f", davon {a.ueberfaellig} überfällig" if a.ueberfaellig else "")
                               + ' – Details in der vZEV-App.</p>'))
        teile.append(karte("Hinweise", hinweisliste(a.hinweise)))
    felder = []
    for feld, text, typ in SOLAR_FELDER:
        w = c.get(feld)
        w = "" if w in (None, "") else str(w)
        art = ' inputmode="decimal"' if typ == "zahl" else ""
        felder.append(f'<label>{escape(text)}<input name="{feld}"{art} value="{escape(w)}"></label>')
    felder.append(f'<label class="entfernen"><input type="checkbox" name="gebaeude_bestehend" value="1"'
                  f'{"" if c.get("gebaeude_bestehend") is False else " checked"}>Gebäude stand bei Auftrag schon mindestens '
                  'zwei volle Jahre (Abzug als Energiesparmassnahme)</label>')
    form = (f'<form method="post" action="solar/speichern"><div class="felder">{"".join(felder)}</div>'
            '<div class="zeile"><button>Speichern</button></div></form>'
            '<form method="post" action="solar/holen" class="zeile nicht-drucken"><button class="zweit">Werte aus der vZEV-App '
            'holen</button></form>')
    teile.append(karte("Angaben zur Anlage", (f"<details{'' if a else ' open'}><summary>Bearbeiten</summary>{form}</details>"
                       '<p class="leise">Die laufenden Werte kommen aus den Sensoren der vZEV-App '
                       '(<code>sensor.vzev_wertschoepfung_jahr</code> mit Verkauf an Mieter, Eigenverbrauch und '
                       'Einspeisung, <code>_produktion_jahr</code>, <code>_offene_rechnungen</code>, '
                       '<code>_ueberfaellig</code>) – einmal am Tag. Ohne vZEV-App die Jahreswerte von Hand eintragen.</p>')))
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in so.QUELLEN)
    teile.append(karte("Steuern (Kanton BL) und Quellen", (
        '<ul class="hinweise"><li>Investition an einem bestehenden Gebäude: zu 100 % abziehbar wie Unterhalt (nur mit '
        'effektiven Kosten, nicht neben der Pauschale; nicht bei Bau zeitnah zum Neubau); Förderung mindert den Abzug; '
        'was das Einkommen übersteigt, in die nächste oder übernächste Steuerperiode übertragen.</li>'
        '<li>Einspeisung: Nettoertrag (Vergütung minus privater Strombezug) unter «Übrige Einkünfte»; negativ nicht '
        'abziehbar.</li><li>Stromverkauf an Mieter: als Einkommen gerechnet – Einordnung mit der Steuerverwaltung '
        'klären.</li><li>Eigenverbrauch: nicht steuerbar.</li></ul>'
        f'<ul>{links}</ul>')))
    return "".join(teile)


# ---------------------------------------------------------------- Sensoren

def sensoren_karte(k: dict) -> str:
    import sensoren
    cfg = k.get("sensoren") or {}
    praefix = str(cfg.get("praefix") or "finanz")
    st_ = sensoren.status()
    if not cfg.get("aktiv", True):
        zustand = licht(am.GRAU) + "ausgeschaltet"
    elif st_["fehler"]:
        zustand = licht(am.ROT) + escape("Fehler: " + st_["fehler"])
    elif st_["zeit"]:
        zustand = licht(am.GRUEN) + f'{st_["anzahl"]} Sensoren, zuletzt {escape(st_["zeit"][11:16])} Uhr'
    else:
        zustand = licht(am.GELB) + "noch nicht geschrieben (startet kurz nach dem Start der App)"
    zeilen = [[f'<code class="entitaet">{escape(e)}</code>', escape(str(w)) + (f" {escape(u)}" if u and w not in ("unknown",) else "")]
              for e, w, u in st_["werte"]]
    liste = tabelle(["Entität", "Wert"], zeilen, zahlen_ab=1) if zeilen else ""
    beispiel = f"""# Dashboard-Karte
type: entities
title: Finanzen
entities:
  - sensor.{praefix}_ampel
  - sensor.{praefix}_nettovermoegen
  - sensor.{praefix}_naechste_frist
  - sensor.{praefix}_erinnerungen
  - sensor.{praefix}_pensionsluecke
  - sensor.{praefix}_gespart_monat
  - sensor.{praefix}_krankenkasse_ersparnis

# Automation: Hinweis, wenn eine Ampel auf Rot geht
alias: Finanzen – Ampel rot
triggers:
  - trigger: state
    entity_id: sensor.{praefix}_ampel
    to: rot
actions:
  - action: notify.notify
    data:
      title: Finanzen
      message: "{{{{ state_attr('sensor.{praefix}_ampel', 'texte') }}}}"
"""
    form = ('<form method="post" action="einstellungen/sensoren" data-status="Sensoren werden geschrieben …">'
            '<div class="zeile"><button class="zweit">Sensoren jetzt schreiben</button></div></form>')
    return karte("Sensoren in Home Assistant",
                 f"<p>{zustand}</p>" + liste
                 + '<p class="leise">Die App schreibt die Werte beim Start, alle 15 Minuten und nach jeder Änderung. '
                   'Nach einem Neustart von Home Assistant erscheinen sie spätestens nach 15 Minuten wieder.</p>'
                 + f'<details><summary>Beispiele für Dashboard und Automation</summary><pre class="text">{escape(beispiel)}</pre></details>'
                 + form)



# ---------------------------------------------------------------- Nachlass

def nachlass(k: dict, db) -> str:
    import nachlass as nl
    cfg = k.get("nachlass") or {}
    faelle = nl.faelle(k, db)
    teile = []
    if not faelle:
        teile.append(karte("Nachlass", '<p class="leise">Der Nachlass-Vergleich braucht zwei Personen.</p>'))
    else:
        verheiratet = faelle[0].verheiratet
        kopf = ["", *[f"Tod von {escape(f.verstorben)}" for f in faelle]]

        def zeile(text, werte, ampeln=None):
            z = [text]
            for i, w in enumerate(werte):
                z.append((licht(ampeln[i]) if ampeln else "") + w)
            return z
        st_text = nl.partner_steuer(k, faelle[0].erbe_partner_mit)[1] if not verheiratet else "Ehegatten sind steuerfrei."
        zeilen = [
            zeile("Nachlass (Vermögen und Anteil Liegenschaft)", [chf(f.nachlass) for f in faelle]),
            zeile("davon Liegenschaft (Anteil nach Hypothek)", [chf(f.davon_liegenschaft) for f in faelle]),
            zeile("Erbe des Partners ohne Testament", [chf(f.erbe_partner_ohne) for f in faelle],
                  [am.ROT if not f.erbe_partner_ohne and f.nachlass else am.GRUEN for f in faelle]),
            zeile("Erbe des Partners mit Testament (höchstens)", [chf(f.erbe_partner_mit) for f in faelle]),
            zeile("Pflichtteil der Kinder", [chf(f.erbe_kinder_mit) for f in faelle]),
            zeile("Erbschaftssteuer des Partners", [chf(f.steuer_partner_mit) for f in faelle]),
            zeile("Vorsorgekapital an den Partner (PK, 3a)", [chf(f.vorsorge_kapital) for f in faelle]),
            zeile("– Steuer auf dem Vorsorgekapital", [chf(f.vorsorge_steuer) for f in faelle]),
            zeile("Risikopolicen an den Partner", [chf(f.policen) for f in faelle]),
            zeile("Renten pro Jahr an Partner und Kinder", [chf(f.renten_partner) for f in faelle]),
            zeile("Auszahlung an die Erben, damit der Partner das Haus behält", [chf(f.ausgleich_haus) for f in faelle],
                  [am.GRUEN if not f.ausgleich_haus else am.GELB if f.ausgleich_haus <= f.policen + f.vorsorge_kapital else am.ROT
                   for f in faelle]),
        ]
        hinweise = [h for f in faelle for h in f.hinweise]
        annahmen = ('<p class="leise">Nachlass = eigene Konten + Hälfte der gemeinsamen + Anteil an der Liegenschaft nach Hypothek '
                    '(Anteile unter <code>nachlass.anteil_immobilie</code>, sonst gleich). Mit Testament: verfügbare Quote '
                    + ("(Kinder behalten 1/4)." if verheiratet else "(bei Kindern die Hälfte, ohne Kinder alles).")
                    + f' Erbschaftssteuer: {escape(st_text)} Vorsorge und Policen fallen nicht in den Nachlass. '
                    'Güterrecht und Hausrat sind nicht berücksichtigt – für Testament und Erbvertrag eine Fachperson beiziehen.</p>')
        teile.append(karte("Was erhält der Partner?", tabelle(kopf, zeilen) + hinweisliste(hinweise) + annahmen))
    # Checkliste – im Konkubinat wird sie im Konkubinat-Check abgehakt (dort mit Lage und nächstem Schritt)
    import konkubinat as ko
    if ko.aktiv(k):
        offen = sum(1 for _, _, _, st_ in nl.checkliste(k) for v in st_.values() if not v)
        teile.append(karte(f"Checkliste ({offen} offen)",
                           '<p>Abhaken, mit Lage und nächstem Schritt je Bereich: <a class="knopf zweit" '
                           'href="konkubinat#t-checkliste">Konkubinat-Check öffnen</a></p>'
                           '<p class="leise">Zu jedem Punkt gibt es einen <a href="nachlass/fragebogen">Fragebogen</a> – '
                           'die Antworten erscheinen im <a href="notfall">Notfallordner</a>.</p>'))
        return "".join(teile)
    teile.append(nachlass_checkliste_karte(k, cfg, "nachlass"))
    return "".join(teile)


def nachlass_checkliste_karte(k: dict, cfg: dict, zurueck: str) -> str:
    import nachlass as nl
    liste = nl.checkliste(k)
    namen = [p["name"] for p in k["personen"]]
    zeilen = []
    import fragebogen as fb
    for s_, titel, text, status in liste:
        b = fb.NACH_SCHLUESSEL.get(s_)
        fb_link = ""
        if b and b in fb.bereiche(k):
            e_, t_ = fb.stand(k, b)
            fb_link = (f'<br><a href="nachlass/fragebogen?bereich={escape(s_)}#{escape(s_)}">Fragebogen</a> '
                       f'<small class="leise">({e_}/{t_} Angaben)</small>')
            vf_typ = {"testament": "testament", "vorsorgeauftrag": "vorsorgeauftrag",
                      "patientenverfuegung": "patientenverfuegung", "konkubinatsvertrag": "konkubinatsvertrag",
                      "begünstigung_3a": "beguenstigung_3a"}.get(s_)
            if vf_typ:
                fb_link += f' · <a href="verfuegungen?typ={vf_typ}">Entwurf erstellen</a>'
        zellen = [f'<b>{escape(titel)}</b><br><span class="leise">{escape(text)}</span>{fb_link}']
        for n in namen:
            ok = status[n]
            zellen.append(f'<label style="flex-direction:row;align-items:center;gap:6px;color:var(--text)">{licht(am.GRUEN if ok else am.GELB)}'
                          f'<input type="checkbox" name="{s_}|{escape(n)}" value="1"{" checked" if ok else ""} style="width:auto"></label>')
        zeilen.append(zellen)
    offen = sum(1 for _, _, _, st_ in liste for v in st_.values() if not v)
    zusammen = escape(str(cfg.get("zusammen_seit") or ""))
    form = (f'<form method="post" action="nachlass/checkliste"><input type="hidden" name="zurueck" value="{escape(zurueck)}">'
            + tabelle(["Was", *[escape(n) for n in namen]], zeilen, zahlen_ab=9)
            + f'<div class="felder"><label>Gemeinsamer Haushalt seit (Jahr)<input name="zusammen_seit" value="{zusammen}" inputmode="numeric"></label></div>'
            + '<div class="zeile"><button>Speichern</button></div></form>')
    return karte(f"Checkliste ({offen} offen)", form
                 + '<p class="leise">Zu jedem Punkt gibt es einen <a href="nachlass/fragebogen">Fragebogen</a> – die '
                   'Antworten erscheinen im <a href="notfall">Notfallordner</a>.</p>')


def nachlass_fragebogen(k: dict, db, q: dict | None = None) -> str:
    """Alle Fragebögen; jeder Bereich als eigenes Formular, auf Wunsch aufgeklappt (?bereich=…)."""
    import fragebogen as fb
    import nachlass as nl
    q = q or {}
    offen_bereich = (q.get("bereich") or [""])[0]
    checkliste = {s_: st_ for s_, _, _, st_ in nl.checkliste(k)}
    teile = ['<p><a href="nachlass">← Nachlass</a> · <a href="notfall">Notfallordner</a></p>'
             '<p class="leise">Pro Bereich die wichtigsten Angaben für Angehörige und Willensvollstrecker. Alles bleibt in '
             'Home Assistant; die ausgefüllten Antworten erscheinen im Notfallordner (druckbar). Keine Passwörter '
             'eintragen – nur, wo und wie man sie findet.</p>']
    for b in fb.bereiche(k):
        spalten = fb.spalten(k, b)
        namen = [("Haushalt" if w == fb.HAUSHALT else w) for w in spalten]
        zeilen = []
        for f in b.fragen:
            zellen = ["<span>" + escape(f.text) + (" <b>*</b>" if f.wichtig else "")
                      + (f'<br><small class="leise">{escape(f.hilfe)}</small>' if f.hilfe else "") + "</span>"]
            for w in spalten:
                name, v = f"{w}|{f.schluessel}", escape(fb.wert(k, b, w, f.schluessel))
                if f.art == "auswahl":
                    feld = (f'<select name="{escape(name)}" aria-label="{escape(f.text)}">' + "".join(
                        f'<option{" selected" if o == fb.wert(k, b, w, f.schluessel) else ""}>{escape(o)}</option>'
                        for o in f.auswahl) + "</select>")
                elif f.art == "datum":
                    feld = f'<input type="date" name="{escape(name)}" value="{v}" aria-label="{escape(f.text)}">'
                elif f.art == "lang":
                    feld = f'<textarea name="{escape(name)}" class="kurz" rows="2" aria-label="{escape(f.text)}">{v}</textarea>'
                else:
                    feld = f'<input name="{escape(name)}" value="{v}" aria-label="{escape(f.text)}">'
                zellen.append(feld)
            zeilen.append(zellen)
        e_, t_ = fb.stand(k, b)
        vorschlag = [w for w in spalten if w != fb.HAUSHALT and fb.erledigt_vorschlag(k, b, w)
                     and not (checkliste.get(b.schluessel) or {}).get(w)]
        if b.schluessel in checkliste and not b.je_person and fb.erledigt_vorschlag(k, b, fb.HAUSHALT) \
                and not all((checkliste.get(b.schluessel) or {}).values()):
            vorschlag = [p["name"] for p in k["personen"]]
        abhaken = (f'<button class="zweit" name="abhaken" value="1">Speichern und in der Checkliste abhaken</button>'
                   if vorschlag else "")
        status = licht(am.GRUEN if e_ == t_ else am.GELB if e_ else am.GRAU, f"{e_}/{t_}")
        vf_typ = {"testament": "testament", "vorsorgeauftrag": "vorsorgeauftrag",
                  "patientenverfuegung": "patientenverfuegung", "konkubinatsvertrag": "konkubinatsvertrag",
                  "begünstigung_3a": "beguenstigung_3a"}.get(b.schluessel)
        entwurf_link = (f'<p class="leise">Noch kein Dokument? <a href="verfuegungen?typ={vf_typ}">Entwurf mit Fragen und '
                        'Optionen erstellen</a></p>') if vf_typ else ""
        form = (entwurf_link + f'<form method="post" action="nachlass/fragebogen"><input type="hidden" name="bereich" value="{b.schluessel}">'
                + tabelle(["Frage", *[escape(n) for n in namen]], zeilen, zahlen_ab=99, responsiv=True)
                + f'<div class="zeile"><button>Speichern</button>{abhaken}</div></form>')
        teile.append(f'<details class="karte" id="{b.schluessel}"{" open" if offen_bereich == b.schluessel else ""}>'
                     f'<summary>{status} {escape(b.titel)} <small class="leise">({e_}/{t_} wichtige Angaben)</small>'
                     f'</summary>{form}</details>')
    teile.append('<p class="leise">* wichtig – erscheint im Notfallordner zuerst. Die Fragebögen ersetzen keine '
                 'Rechtsberatung; Testament und Vorsorgeauftrag brauchen die gesetzliche Form.</p>')
    return "".join(teile)


# ---------------------------------------------------------------- Budget

def budget(k: dict, db) -> str:
    import budget as bu
    a = bu.auswerten(k, db)
    import_form = f"""<form method="post" action="vermoegen/bank" enctype="multipart/form-data">
<input type="hidden" name="zurueck" value="budget">
<p class="leise">Kontoauszüge als CSV oder camt.053 (XML/ZIP) aus dem E-Banking – am besten 12 Monate aller Konten, über die Einnahmen und Ausgaben
laufen. Die App übernimmt die Monatssaldi (Vermögen) und die einzelnen Buchungen (Budget); bereits importierte Buchungen
werden erkannt. Auch über den Import-Ordner (<code>bank*.csv</code>, <code>konto*.csv</code>).</p>
<div class="zeile"><input type="file" name="datei" accept=".csv,text/csv,.txt,.xml,.zip,application/xml,application/zip" multiple required style="max-width:360px">
<button>Auszüge importieren</button></div></form>"""
    if a is None:
        return (karte("Budget und Cashflow", '<p class="leer">Noch keine Buchungen. Kontoauszug importieren:</p>' + import_form)
                + habe_karte(k, db))
    status = bu.status(a)
    gespart = a.ueberschuss + a.sparen_konto
    kpis = ('<div class="kpis">'
            + kpi(chf(a.einnahmen / 12), "Einnahmen pro Monat")
            + kpi(chf(a.ausgaben / 12), "Ausgaben pro Monat")
            + kpi(chf(gespart / 12), "Gespart pro Monat", "gut" if gespart > 0 else "schlecht", status)
            + kpi(f"{(gespart / a.einnahmen * 100 if a.einnahmen else 0):.0f} %", "Sparquote")
            + kpi(chf(a.sparen_plan / 12) if a.sparen_plan else "–", "Sparpotenzial laut Planung")
            + "</div>")
    # Diagramm: Ausgaben pro Monat nach den grössten Kategorien
    top = [n for n, _, _ in a.kategorien[:5]]
    serien = {n: [m[3].get(n, 0) for m in a.monatlich] for n in top}
    rest = [m[2] - sum(m[3].get(n, 0) for n in top) for m in a.monatlich]
    if any(rest):
        serien["Weitere"] = rest
    monate_lbl = [m[0][5:7] + "." + m[0][2:4] for m in a.monatlich]
    mittel = a.einnahmen / 12
    diagramm = dg.saeulen(monate_lbl, serien, linie_bei=mittel, linie_text=f"Ø Einnahmen {chf(mittel)}")
    zeilen = [[escape(n), chf(j / 12), chf(j), f"{p:.0f} %"] for n, j, p in a.kategorien]
    zeilen.append(["<b>Ausgaben total</b>", f"<b>{chf(a.ausgaben / 12)}</b>", f"<b>{chf(a.ausgaben)}</b>", "100 %"])
    if a.sparen_konto:
        zeilen.append(["Einzahlungen 3a, PK, Depot (Sparen)", chf(a.sparen_konto / 12), chf(a.sparen_konto), ""])
    kat_html = tabelle(["Kategorie", "Ø pro Monat", "pro Jahr", "Anteil"], zeilen)
    monat_zeilen = [[f"{m[0][5:7]}.{m[0][:4]}", chf(m[1]), chf(m[2]),
                     f'<span class="{"gut" if m[1] >= m[2] else "schlecht"}">{chf(m[1] - m[2], True)}</span>']
                    for m in reversed(a.monatlich)]
    monat_html = tabelle(["Monat", "Einnahmen", "Ausgaben", "Saldo"], monat_zeilen)
    sparen_form = ""
    if gespart > 0:
        sparen_form = (f'<form method="post" action="budget/sparen"><p class="leise">Gespart laut Konten: CHF {chf(gespart / 12)} '
                       'pro Monat (Überschuss plus Einzahlungen in 3a, PK und Depot). Übernehmen setzt das Sparpotenzial der '
                       'Personen im Verhältnis der Bruttolöhne – es fliesst in Amortisation, PK-Einkauf und Pensionslücke ein.</p>'
                       '<div class="zeile"><button class="zweit">Als Sparpotenzial übernehmen</button></div></form>')
    reihenfolge = bu.AUSGABE_KATEGORIEN + [n for n in bu.ALLE if n not in bu.AUSGABE_KATEGORIEN]
    opts = ('<option value="" disabled selected>Kategorie wählen …</option>'
            + "".join(f"<option>{escape(n)}</option>" for n in reihenfolge))
    unb_zeilen = []
    for t, n, summe in a.unbekannt:
        stich = escape(t.lower()[:30])
        unb_zeilen.append([escape(t), str(n), chf(summe),
                           f'<form method="post" action="budget/regel" class="zeile"><input type="hidden" name="stichwort" value="{stich}">'
                           f'<select name="kategorie" required>{opts}</select><button class="zweit klein">Zuordnen</button></form>'])
    unb_html = (tabelle(["Buchungstext", "Anzahl", "Summe", "Kategorie"], unb_zeilen, zahlen_ab=1) if unb_zeilen
                else '<p class="gut">Alle Ausgaben haben eine Kategorie.</p>')
    regeln = bu.regeln(k)
    regel_zeilen = [[escape(s_), escape(kat),
                     f'<form method="post" action="budget/regel/loeschen"><input type="hidden" name="stichwort" value="{escape(s_)}">'
                     f'<button class="zweit klein">Löschen</button></form>'] for s_, kat in regeln.items()]
    regel_form = f"""<form method="post" action="budget/regel"><div class="felder">
<label>Stichwort im Buchungstext<input name="stichwort" required placeholder="z. B. bäckerei muster"></label>
<label>Kategorie<select name="kategorie" required>{opts}</select></label></div>
<div class="zeile"><button>Regel speichern</button></div></form>"""
    regel_html = (tabelle(["Stichwort", "Kategorie", ""], regel_zeilen, zahlen_ab=3) if regel_zeilen else "") + regel_form
    konten_html = ('<p class="leise">' + f"{a.anzahl} Buchungen von {a.von[8:10]}.{a.von[5:7]}.{a.von[:4]} bis "
                   f"{a.bis[8:10]}.{a.bis[5:7]}.{a.bis[:4]} ({a.monate} Monate), {a.umbuchungen} Umbuchungen zwischen eigenen "
                   "Konten nicht gezählt. Konten: " + escape(", ".join(a.konten)) + "</p>"
                   '<form method="post" action="budget/loeschen" onsubmit="return confirm(\'Alle Buchungen löschen? Saldi bleiben.\')">'
                   '<div class="zeile"><button class="zweit klein">Alle Buchungen löschen</button></div></form>')
    return (kpis
            + karte("Ausgaben pro Monat", diagramm + hinweisliste(a.hinweise) + sparen_form)
            + '<div class="raster">' + karte("Nach Kategorie", kat_html) + karte("Monate", monat_html) + "</div>"
            + abos_karte(k, db) + habe_karte(k, db)
            + karte("Kontoauszüge", konten_html + import_form)
            + karte("Ohne Kategorie", unb_html) + karte("Eigene Regeln", regel_html))


def habe_karte(k: dict, db) -> str:
    """Vergleich mit Schweizer Haushalten (Haushaltsbudgeterhebung des BFS)."""
    import habe
    v = habe.vergleichen(k, db)
    if not v:
        return ""
    zeilen = []
    ohne = [z.kategorie for z in v.zeilen if not z.eigen and (z.typ or z.klasse)]
    for z in v.zeilen:
        if not z.eigen:
            continue
        abw = ""
        if z.abweichung is not None:
            stufe = am.ROT if z.abweichung >= 50 else am.GELB if z.abweichung >= 25 else None
            abw = (licht(stufe) if stufe else "") + f"{z.abweichung:+d} %"
        zeilen.append([escape(z.kategorie) + ("*" if z.unsicher else ""), chf(z.eigen), chf(z.typ), chf(z.klasse), abw])
    if not v.aus_budget:
        zeilen += [[escape(z.kategorie), "–", chf(z.typ), chf(z.klasse), ""] for z in v.zeilen
                   if not z.eigen and (z.typ or z.klasse)]
        ohne = []
    if v.sparquote is not None:
        zeilen.append(["Sparquote", f"{v.sparquote:.0f} %", f"{v.sparquote_typ:.0f} %", f"{v.sparquote_klasse:.0f} %", ""])
    tab = tabelle(["pro Monat", "Du", "Typ", "Einkommen", "±"], zeilen, zahlen_ab=1, responsiv=False)
    if ohne:
        tab += f'<p class="leise">Ohne eigene Buchungen (nicht verglichen): {escape(", ".join(ohne))}.</p>'
    return karte("Vergleich mit Schweizer Haushalten", (
        (hinweisliste(v.hinweise) if v.hinweise else "") + tab
        + f'<p class="leise">«Typ» = {escape(v.typ)}, «Einkommen» = Haushalte mit einem Bruttoeinkommen von '
          f'{escape(v.klasse)} pro Monat (deines: rund {chf(v.brutto_monat)}); ± gegenüber dem Mittel beider Gruppen; '
          '* = Schätzung des BFS unsicher. Quelle: <a href="' + habe.LINK + '" target="_blank" rel="noopener">' + habe.QUELLE + '</a> – Mittelwerte, '
          'in den Covid-Jahren 2020/21 waren Gastronomie, Ferien und Verkehr tiefer als üblich. Kinder und Betreuung, '
          'Bargeld, Kreditkarte und Buchungen ohne Kategorie fehlen im Vergleich. Sparquote = Überschuss inkl. Sparen in '
          '% der Einnahmen (beim BFS: Sparbetrag in % des Einkommens nach Sozialabzügen).</p>'))


def abos_karte(k: dict, db) -> str:
    import abos as ab
    import budget as bu
    liste = ab.erkennen(bu.alle(db), vi.alle(db))
    if not liste:
        return ""
    zeilen = []
    for a in liste:
        aend = ""
        if a.aenderung:
            aend = f' <span class="{"schlecht" if a.aenderung > 0 else "gut"}">{a.aenderung:+.0f} %</span>'
        zeilen.append([escape(a.name) + (f'<br><small class="leise">Vertrag: {escape(a.vertrag)}</small>' if a.vertrag else ""),
                       escape(a.kategorie), escape(a.rhythmus), chf(a.betrag) + aend, chf(a.pro_jahr),
                       f"{a.naechste[8:10]}.{a.naechste[5:7]}.{a.naechste[:4]}"])
    teurer = [a for a in liste if a.aenderung and a.aenderung > 3]
    hinw = [f"{escape(a.name)}: {a.aenderung:+.0f} % seit der letzten Zahlung ({a.vorher:.2f} → {a.betrag:.2f})"
            for a in teurer[:5]]
    ohne = [a for a in liste if a.kategorie in (bu.UEBRIGES,) or "abo" in a.kategorie.lower() or "telekom" in a.kategorie.lower()]
    if ohne:
        hinw.append(f"{len(ohne)} wiederkehrende {'Zahlung' if len(ohne) == 1 else 'Zahlungen'} für Abos, Telekom oder ohne Kategorie – "
                    f"{chf(sum(a.pro_jahr for a in ohne))} pro Jahr. Noch alle genutzt?")
    return karte(f"Wiederkehrende Zahlungen ({len(liste)})", (
        '<div class="kpis">' + kpi(chf(ab.summe(liste)), "pro Jahr") + kpi(chf(ab.summe(liste) / 12), "pro Monat") + "</div>"
        + (hinweisliste(hinw) if hinw else "")
        + tabelle(["Gegenpartei", "Kategorie", "Rhythmus", "Letzter Betrag", "Pro Jahr", "Nächste"], zeilen, zahlen_ab=3,
                  responsiv=True)
        + '<p class="leise">Erkannt an gleicher Gegenpartei, festem Betrag und regelmässigem Abstand (wöchentlich bis '
          'jährlich, mindestens 2–4 Zahlungen). Einkäufe mit schwankenden Beträgen zählen nicht. Kündigen musst du '
          'beim Anbieter; Versicherungen stehen mit Fristen unter «Versicherungen».</p>'))


# ---------------------------------------------------------------- Kinder

def kinder(k: dict, db) -> str:
    import kinder as ki
    jahr = date.today().year
    liste_ = ki.liste(k)
    personen = [p["name"] for p in k["personen"]]
    verheiratet = k["haushalt"].get("zivilstand", "verheiratet") == "verheiratet"

    def auswahl(name, wert, optionen):
        return (f'<select name="{name}">' + "".join(
            f'<option value="{escape(v)}"{" selected" if str(wert) == v else ""}>{escape(t)}</option>' for v, t in optionen)
            + "</select>")

    def z(v):
        try:
            f = float(v)
            return str(int(f)) if f == int(f) else str(f)
        except (TypeError, ValueError):
            return str(v)

    def block(i, c, neu=False):
        eltern = [("gemeinsam", "gemeinsam")] + [(p, f"nur {p}") for p in personen]
        obhut = [("", "automatisch (höheres Einkommen)")] + [(p, p) for p in personen]
        gutschr = [("hälftig", "hälftig")] + [(p, f"ganz {p}") for p in personen]
        a = ki.alter(c, jahr) if not neu else -1
        titel = "Neues Kind" if neu else f"{escape(c['name'])} – {a} Jahre" if a >= 0 else escape(c["name"])
        felder = [
            f'<label>Vorname<input name="name_{i}" value="{escape("" if neu else str(c["name"]))}"{"" if neu else " required"}></label>',
            f'<label>Nachname (leer = wie Elternteil)<input name="nachname_{i}" value="{escape("" if neu else str(c.get("nachname") or ""))}"></label>',
            f'<label>Geburtsdatum<input type="date" name="geburtsdatum_{i}" value="{escape("" if neu else str(ki.geburt(c) or ""))}"></label>',
            f'<label>Kind von{auswahl(f"eltern_{i}", c.get("eltern", "gemeinsam"), eltern)}</label>',
        ]
        if not verheiratet and len(personen) > 1:
            felder += [f'<label>Elterntarif / Obhut{auswahl(f"obhut_{i}", c.get("obhut", ""), obhut)}</label>',
                       f'<label>AHV-Erziehungsgutschrift{auswahl(f"gutschrift_{i}", c.get("gutschrift", "hälftig"), gutschr)}</label>']
        felder += [
            f'<label>Unterhaltsberechtigt bis Alter (18–25)<input name="ausbildung_bis_{i}" inputmode="numeric" value="{escape(z(c.get("ausbildung_bis", 18)))}"></label>',
            f'<label>Zulage/Monat (0 = Mindestansatz)<input name="zulage_monat_{i}" inputmode="decimal" value="{escape(z(c.get("zulage_monat", 0)))}"></label>',
        ]
        loeschen = "" if neu else f'<label class="entfernen"><input type="checkbox" name="loeschen_{i}" value="1">Kind entfernen</label>'
        return f'<fieldset class="kind"><legend>{titel}</legend><div class="felder">{"".join(felder)}</div>{loeschen}</fieldset>'

    bloecke = [block(i, c) for i, c in enumerate(liste_)] + [block(len(liste_), dict(ki.STANDARD), neu=True)]
    form = (f'<form method="post" action="kinder"><input type="hidden" name="anzahl" value="{len(liste_) + 1}">'
            + "".join(bloecke) + '<div class="zeile"><button>Kinder speichern</button></div></form>'
            '<p class="leise">Die Kinder fliessen in Steuern (Kinderabzug, Elterntarif, Betreuung), AHV '
            '(Erziehungsgutschriften, Kinder- und Waisenrenten), Risikoschutz, Nachlass (Pflichtteil), Krankenkasse und '
            'Erinnerungen ein. Bei «nur …» zählt das Kind nur bei dieser Person (z. B. aus einer früheren Beziehung). '
            'Kita, Tagesstruktur und Ausbildungskosten erfasst du im Lebenslauf des Kindes.</p>')
    if not liste_:
        return karte("Kinder erfassen", form)
    u = ki.uebersicht(k)
    h = u.jahre[0] if u.jahre else None
    kpis = '<div class="kpis">' + "".join([
        kpi(str(h.kinder if h else 0), f"Kinder mit Kinderabzug {jahr}"),
        kpi(chf(h.zulagen if h else 0), "Kinder- und Ausbildungszulagen/Jahr"),
        kpi(chf(h.betreuung if h else 0), "Betreuungskosten/Jahr"),
        kpi(chf(u.steuer_heute), "Steuerwirkung/Jahr (Schätzung)", "gut"),
        kpi(str(u.ende_jahr) if u.ende_jahr else "–", "Letzter Kinderabzug"),
    ]) + "</div>"
    zeilen = []
    for j in u.jahre:
        alter_ = ", ".join(f"{escape(n)} {a}" for n, a in j.alter.items())
        zeilen.append([f'<b>{j.jahr}</b><br><span class="leise">{alter_}</span>', chf(j.zulagen), chf(j.betreuung),
                       chf(j.steuer_kinder)])
    diagramm = dg.saeulen([str(j.jahr)[2:] for j in u.jahre],
                          {"Zulagen": [j.zulagen for j in u.jahre], "Steuerwirkung": [j.steuer_kinder for j in u.jahre]})
    zeit = (diagramm + tabelle(["Jahr, Alter", "Zulagen", "Betreuung", "Steuerwirkung"], zeilen)
            + '<p class="leise">Steuerwirkung = Kinderabzug Bund (' + chf(float(k["kennzahlen"].get("bund_kinderabzug", 6800)))
            + ') und Kanton (' + chf(float(k["kennzahlen"].get("kanton_kinderabzug", 0) or 0)) + ') mit dem Grenzsteuersatz, '
            'Elterntarif ' + chf(float(k["kennzahlen"].get("bund_elterntarif_kind", 263))) + ' pro Kind und Abzug der '
            'Drittbetreuung bis 14 (höchstens ' + chf(float(k["kennzahlen"].get("bund_betreuung_max", 25800))) + '). '
            'Zulagen: Mindestansätze 215 bzw. 268 pro Monat, sofern nicht erfasst.</p>')
    link = '<p class="leise">Was ein tieferes Pensum statt Kita kostet: <a href="szenarien#teilzeit">Teilzeit-Rechner unter Szenarien</a>.</p>'
    import kinderphasen as kp
    laeufe = kp.alle(k)
    hinw = u.hinweise + [h for lauf in laeufe for h in lauf.hinweise]
    return (kpis + _lebenslauf_uebersicht(k, laeufe) + "".join(_lebenslauf_kind(i, c, lauf) for i, (c, lauf) in enumerate(
                (c, kp.von(c, len(liste_))) for c in liste_) if lauf)
            + kindersparen_karte(k, db)
            + karte("Hinweise", hinweisliste(hinw) + link)
            + karte("Zulagen und Steuern bis zur Selbständigkeit", zeit) + karte("Kinder erfassen", form)
            + _lebenslauf_quellen())


def kindersparen_karte(k: dict, db) -> str:
    """Sparen für die Kinder: Bestand, Sparplan, Wert am Ziel, Lücke, Einstellungen pro Kind."""
    import kinder as ki
    import kindersparen as ks
    plaene = ks.plaene(k, db)
    if not plaene:
        return ""
    namen = [c["name"] for c in ki.liste(k)]
    zeilen, formulare = [], []
    for p in plaene:
        st_ = licht(am.GRUEN if not p.luecke and (p.monat or p.bestand) else am.GELB if p.monat or p.bestand else am.GRAU)
        zeilen.append([f"<b>{escape(p.name)}</b><br><small class=\"leise\">{p.alter} Jahre · {escape(ks.ANLAGEN[p.anlage])} "
                       f"{p.rendite:g} %</small>", chf(p.bestand), chf(p.monat),
                       f"{chf(p.ziel)}<br><small class=\"leise\">mit {p.ziel_alter} ({p.ziel_datum:%m.%Y})"
                       + ("" if p.ziel_eigen else ", Vorschlag") + "</small>",
                       chf(p.wert), f"{st_} {chf(p.luecke)}", chf(p.noetig_monat)])
        i = namen.index(p.name) if p.name in namen else 0
        c = ki.liste(k)[i]
        anlage = str(c.get("sparen_anlage") or "")
        opts = "".join(f'<option value="{a}"{" selected" if anlage == a else ""}>{escape(t)}</option>'
                       for a, t in [("", "automatisch (nach Horizont)")] + list(ks.ANLAGEN.items()))

        def w(f):
            v = c.get(f)
            return "" if v in (None, "") else escape(str(v))
        teile = "".join(f"<li>{escape(t)}: CHF {chf(b)}</li>" for t, b in p.ausbildung)
        formulare.append(f"""<details><summary>{escape(p.name)}: Sparplan und Ziel</summary>
<form method="post" action="kinder/sparen"><input type="hidden" name="i" value="{i}"><div class="felder">
<label>Sparen pro Monat (CHF)<input name="sparen_monat" inputmode="decimal" value="{w("sparen_monat")}"></label>
<label>Ziel (CHF, leer = Vorschlag {chf(p.ziel_vorschlag)})<input name="sparen_ziel" inputmode="decimal" value="{w("sparen_ziel")}"></label>
<label>bis Alter<input name="sparen_alter" inputmode="numeric" value="{w("sparen_alter")}" placeholder="18"></label>
<label>Anlage<select name="sparen_anlage">{opts}</select></label>
<label>Rendite % pro Jahr (leer = Standard)<input name="sparen_rendite" inputmode="decimal" value="{w("sparen_rendite")}"></label>
</div><div class="zeile"><button>Speichern</button></div></form>
<p class="leise">Vorschlag fürs Ziel:</p><ul class="hinweise">{teile}</ul></details>""")
    hinw = [f"{p.name}: {h}" for p in plaene for h in p.hinweise]
    zulage = sum(p.zulage for p in plaene)
    kopf = '<div class="kpis">' + "".join([
        kpi(chf(sum(p.bestand for p in plaene)), "auf Kindersparkonten"),
        kpi(chf(ks.monat_total(plaene)), "gespart pro Monat"),
        kpi(chf(zulage), "Kinder- und Ausbildungszulagen pro Monat"),
        kpi(chf(sum(p.luecke for p in plaene)), "fehlen am Ziel", "warn" if any(p.luecke for p in plaene) else ""),
    ]) + "</div>"
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in ks.QUELLEN)
    return '<div id="sparen">' + karte("Sparen für die Kinder", kopf + tabelle(
        ["Kind", "heute", "pro Monat", "Ziel", "Wert am Ziel", "fehlt", "nötig pro Monat"], zeilen, zahlen_ab=1,
        karten=True) + hinweisliste(hinw) + "".join(formulare) + (
        '<p class="leise">Bestand: Konten der Art «Kindersparen» mit dem Kind als Person unter <a href="vermoegen">Vermögen'
        '</a> – sie zählen zum Nettovermögen, aber nicht zur Notreserve. Unter <a href="sparplan">Sparen &amp; Anlegen</a> '
        'erscheint der Sparplan als zweckgebunden.</p>'
        '<details><summary>Konto auf das Kind oder auf die Eltern?</summary><ul class="hinweise">'
        '<li>Auf den Namen des Kindes: Das Geld gehört dem Kind. Die Eltern verwalten es bis 18; Erträge dürfen für '
        'Unterhalt und Ausbildung verwendet werden, das Vermögen selbst nur mit Bewilligung der Kindesschutzbehörde. '
        'Ab 18 entscheidet das Kind.</li><li>Auf den Namen der Eltern (mit Vermerk): bleibt Elternvermögen – flexibel, '
        'fällt aber in Güterrecht und Nachlass.</li><li>Steuern: Vermögen und Erträge minderjähriger Kinder versteuern '
        'die Eltern mit (ausser Lehrlingslohn bzw. Erwerbseinkommen).</li><li>Fonds-Sparplan ab rund 10 Jahren '
        'Horizont, 3–5 Jahre vor dem Bedarf schrittweise aufs Konto.</li></ul>'
        f'<ul class="hinweise">{links}</ul></details>')) + "</div>"


_PHASE_FARBE = {"kleinkind": (1, 0.5), "kita": (1, 1), "kindergarten": (2, 0.6), "primar": (2, 1), "sek1": (3, 1),
                "lehre": (4, 1), "gymnasium": (4, 0.6), "fms": (4, 0.6), "studium": (5, 1), "fh": (5, 0.6)}


def _jahr_bruch(d: date) -> float:
    return d.year + (d.timetuple().tm_yday - 1) / 365.25


def _lebenslauf_uebersicht(k: dict, laeufe: list) -> str:
    import kinderphasen as kp
    if not laeufe:
        return ""
    heute = date.today()
    zeilen = []
    for lauf in laeufe:
        balken = []
        for p in lauf.phasen:
            nr, deck = _PHASE_FARBE.get(p.schluessel, (1, 1))
            balken.append((_jahr_bruch(p.von), _jahr_bruch(p.bis), kp.KURZ[p.schluessel],
                           f"{p.titel}: {p.von:%m.%Y}–{p.bis:%m.%Y}, CHF {p.monat:,.0f}/Monat".replace(",", "'"),
                           f"var(--c{nr})", deck))
        zeilen.append((lauf.name, balken))
    von = min(_jahr_bruch(lauf.geburt) for lauf in laeufe)
    bis = max(_jahr_bruch(lauf.selbstaendig) for lauf in laeufe)
    gesehen = []
    for lauf in laeufe:
        for p in lauf.phasen:
            if p.schluessel not in [g for g, *_ in gesehen]:
                nr, deck = _PHASE_FARBE.get(p.schluessel, (1, 1))
                gesehen.append((p.schluessel, kp.PHASEN[p.schluessel], f"var(--c{nr})", deck))
    reihenfolge = list(kp.PHASEN)
    legende = [(t, f, d) for _, t, f, d in sorted(gesehen, key=lambda x: reihenfolge.index(x[0]))]
    achse = dg.zeitachse(zeilen, von, bis, _jahr_bruch(heute), legende)
    ende = max(lauf.selbstaendig.year for lauf in laeufe)
    werte = kp.jahre(k, heute.year, max(heute.year, ende))
    saeulen = dg.saeulen([str(j)[2:] for j, *_ in werte], {"Betreuung & Ausbildung": [b for _, b, _ in werte],
                                                          "Lebenshaltung": [lb for _, _, lb in werte]})
    rest = sum(lauf.rest for lauf in laeufe)
    rest_b = sum(lauf.rest_betreuung for lauf in laeufe)
    dieses = werte[0][1] + werte[0][2] if werte else 0
    spitze = max(werte, key=lambda w: w[1] + w[2]) if werte else None
    kpis = '<div class="kpis">' + "".join([
        kpi(chf(dieses), f"Kinderkosten {heute.year}"),
        kpi(chf(rest), "Noch bis zur Selbständigkeit"),
        kpi(chf(rest_b), "davon Betreuung & Ausbildung"),
        *([kpi(chf(spitze[1] + spitze[2]), f"Teuerstes Jahr ({spitze[0]})")] if spitze else []),
    ]) + "</div>"
    jetzt = []
    for lauf in laeufe:
        p = lauf.aktuell
        txt = (f"{escape(lauf.name)}: {escape(p.titel)} bis {p.bis:%m.%Y}" if p else
               f"{escape(lauf.name)}: selbständig" if lauf.selbstaendig <= heute else f"{escape(lauf.name)}: noch nicht geboren")
        jetzt.append(txt + (f", selbständig ab {lauf.selbstaendig:%m.%Y}" if lauf.selbstaendig > heute else ""))
    erklaerung = ('<p class="leise">' + " · ".join(jetzt) + '</p><p class="leise">Kosten pro Jahr in heutigen Franken: '
                  'eigene Beträge, wo erfasst, sonst Vergleichswerte. Ohne Wohnen und Krankenkasse (stecken in Miete bzw. '
                  'Hypothek und Prämien). Die Veränderung gegenüber heute fliesst in den '
                  '<a href="finanzplan">Finanzplan</a> ein.</p>')
    return karte("Lebenslauf der Kinder", kpis + achse + erklaerung + saeulen)


def _lebenslauf_kind(i: int, c: dict, lauf) -> str:
    import kinderphasen as kp
    heute = date.today()

    def wahl(name, wert, optionen):
        return (f'<select name="{name}">' + "".join(
            f'<option value="{escape(v)}"{" selected" if str(wert) == v else ""}>{escape(t)}</option>' for v, t in optionen)
            + "</select>")

    def zahl(feld, std=""):
        v = c.get(feld)
        if v in (None, ""):
            return std
        try:
            f = float(v)
            return str(int(f)) if f == int(f) else str(f)
        except (TypeError, ValueError):
            return str(v)

    weg = str(c.get("weg") or "lehre")
    danach = str(c.get("danach") or ("studium" if weg == "gymnasium" else "keine"))
    felder = [
        f'<label>Nach der Sekundarstufe I{wahl("weg", weg, [(s, t) for s, (t, _) in kp.WEGE.items()])}</label>',
        f'<label>Danach{wahl("danach", danach, [(s, t) for s, (t, _) in kp.DANACH.items()])}</label>',
        f'<label>Kita-Tage pro Woche (0 = keine Kita)<input name="kita_tage" inputmode="decimal" value="{zahl("kita_tage", "0")}"></label>',
        f'<label>Kita ab Alter in Monaten<input name="kita_ab_monate" inputmode="numeric" value="{zahl("kita_ab_monate", "4")}"></label>',
        f'<label>Mittagstisch Tage pro Woche (Schule)<input name="mittagstisch_tage" inputmode="decimal" value="{zahl("mittagstisch_tage", "0")}"></label>',
        f'<label>Nachmittagsbetreuung Std. pro Woche<input name="nachmittag_std" inputmode="decimal" value="{zahl("nachmittag_std", "0")}"></label>',
        f'<label>Einschulung später (+) / früher (−), Jahre<input name="einschulung" inputmode="numeric" value="{zahl("einschulung", "0")}"></label>',
        f'<label>Dauer Lehre/Mittelschule, Jahre (leer = üblich)<input name="sek2_jahre" inputmode="numeric" value="{zahl("sek2_jahre")}"></label>',
        f'<label>Dauer Studium, Jahre (leer = üblich)<input name="tertiaer_jahre" inputmode="numeric" value="{zahl("tertiaer_jahre")}"></label>',
        f'<label class="entfernen"><input type="checkbox" name="auswaerts" value="1"{" checked" if c.get("auswaerts") else ""}>'
        'Studium auswärts wohnend</label>',
    ]

    def feld(name, eigen, vergleich):
        wert = "" if eigen is None else (str(int(eigen)) if float(eigen) == int(eigen) else str(eigen))
        return (f'<input name="{name}" inputmode="decimal" value="{escape(wert)}" placeholder="{int(vergleich)}" '
                f'style="max-width:7em" aria-label="CHF pro Monat">')

    zeilen = []
    for p in lauf.phasen:
        jetzt = p is lauf.aktuell
        vorbei = p.bis <= heute
        titel = (f"<b>{escape(p.titel)}</b>" if jetzt else escape(p.titel)) + (" <span class=\"gut\">jetzt</span>" if jetzt else "")
        alter_ = f"{p.alter_von}–{p.alter_bis}" if p.alter_bis > p.alter_von else str(p.alter_von)
        titel += f'<br><span class="leise">{p.von:%m.%Y}–{p.bis:%m.%Y}, Alter {alter_}</span>'
        if p.notiz:
            titel += f'<br><span class="leise">{escape(p.notiz)}</span>'
        zeilen.append([
            titel if not vorbei else f'<span class="leise">{titel}</span>',
            feld(f"b_{p.schluessel}", p.betreuung_eigen, p.betreuung_vergleich),
            feld(f"l_{p.schluessel}", p.leben_eigen, p.leben_vergleich),
            chf(p.vergleich),
            chf(p.monat),
            chf(p.total),
        ])
    zeilen.append(["<b>Total von der Geburt bis zur Selbständigkeit</b>", "", "", "", "",
                   f"<b>{chf(sum(p.total for p in lauf.phasen))}</b>"])
    tab = tabelle(["Phase", "Betreuung & Ausbildung/Monat", "Lebenshaltung/Monat", "Vergleich/Monat", "Gerechnet/Monat",
                   "Total Phase"], zeilen, zahlen_ab=1)
    kopf = (f'<p class="leise">Selbständig ab {lauf.selbstaendig:%m.%Y} (Alter {kp._alter(lauf.geburt, lauf.selbstaendig)}) · '
            f'ab heute noch CHF {chf(lauf.rest)}. Leere Felder rechnen mit dem Vergleichswert (grau).</p>')
    form = (f'<form method="post" action="kinder/lebenslauf"><input type="hidden" name="i" value="{i}">'
            f'<div class="felder">{"".join(felder)}</div>{tab}'
            '<div class="zeile"><button>Lebenslauf speichern</button></div></form>')
    return karte(f"Lebenslauf {c.get('name') or 'Kind'}", kopf + form)


def _lebenslauf_quellen() -> str:
    import kinderphasen as kp
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in kp.QUELLEN)
    text = ('<p class="leise">Lebenshaltung ohne Wohnen und Krankenkasse nach Altersgruppe (1–4, 5–12, 13–18) und Anzahl '
            'Kinder; Kita zu Vollkosten (rund CHF 127 pro Tag, 50 Wochen); Mittagstisch rund CHF 32, Betreuung CHF 11.65 '
            'pro Stunde (38 Schulwochen); Gymnasium rund CHF 80, Lehre CHF 40 (Schätzung), Studium CHF 290 pro Monat '
            '(Semestergebühr und Material); auswärts studieren rund CHF 1\'600 Lebenshaltung. Subventionen, '
            'Betreuungsgutscheine und Gemeindetarife senken die Betreuungskosten oft stark – eigene Beträge erfassen.</p>')
    return karte("Vergleichswerte und Quellen", text + f"<ul>{links}</ul>")


# ---------------------------------------------------------------- Steuererklärung

def steuererklaerung(k: dict, db, q: dict | None = None) -> str:
    import steuererklaerung as se
    q = q or {}
    heute = date.today()
    std = se.standard_jahr(heute)
    try:
        jahr = int((q.get("jahr") or [std])[0])
    except ValueError:
        jahr = std
    c = se.erstellen(k, db, jahr, heute)
    erledigt = c.total - c.offen
    fehlt = se.offene_fehlende(c)
    tage = (c.frist - heute).days
    jahre = "".join(f'<option{" selected" if j == jahr else ""}>{j}</option>' for j in range(std - 3, std + 2))
    kopf = (f'<form method="get" action="steuererklaerung" class="nicht-drucken"><div class="zeile">'
            f'<label>Steuerjahr<select name="jahr" onchange="this.form.submit()">{jahre}</select></label></div></form>')
    kpis = '<div class="kpis">' + "".join([
        kpi(f"{erledigt}/{c.total}", "Punkte bereit", "gut" if not c.offen else "", am.GRUEN if not c.offen else am.GELB),
        kpi(f"{c.frist:%d.%m.%Y}", f"Frist ({tage} Tage)" if tage >= 0 else "Frist vorbei",
            "schlecht" if 0 <= tage <= 30 and c.offen else "", am.ROT if 0 <= tage <= 14 and c.offen else ""),
        kpi(str(len(fehlt)), "Werte fehlen in der App", "schlecht" if fehlt else "gut", am.GELB if fehlt else am.GRUEN),
    ]) + "</div>"
    balken = f'<div class="fortschritt"><i style="width:{erledigt / c.total * 100 if c.total else 0:.0f}%"></i></div>'
    teile = []
    alle = []
    for g in se.GRUPPEN:
        punkte = [p for p in c.punkte if p.gruppe == g]
        if not punkte:
            continue
        zeilen = []
        for p in punkte:
            label = {"daten": "aus der App", "fehlt": "fehlt", "beleg": "Beleg"}.get(p.status, "")
            marke = f' <span class="status-stb {p.status}">{label}</span>' if label else ""
            detail = " · ".join(x for x in (p.wert, p.beleg) if x)
            if p.status == "info":
                zeilen.append(f'<div class="stb-punkt info"><div class="text"><b>{escape(p.titel)}</b>'
                              f'<small>{escape(detail)}</small></div></div>')
                continue
            alle.append(p.schluessel)
            zeilen.append(f'<label class="stb-punkt{" erledigt" if p.erledigt else ""}"><input type="checkbox" name="ok_{escape(p.schluessel)}" '
                          f'value="1"{" checked" if p.erledigt else ""}><span class="text"><b>{escape(p.titel)}</b>'
                          f'{marke}<small>{escape(detail)}</small></span></label>')
        teile.append(karte(g, "".join(zeilen)))
    form = (f'<form method="post" action="steuererklaerung"><input type="hidden" name="jahr" value="{jahr}">'
            f'<input type="hidden" name="alle" value="{escape(",".join(alle))}">' + "".join(teile)
            + '<div class="zeile"><button>Stand speichern</button>'
              '<button type="button" class="zweit" onclick="window.print()">Drucken</button></div></form>')
    hinweis = ('<p class="leise">Die Liste entsteht aus den Daten der App (Personen, Kinder, Konten, Budget, Versicherungen, '
               'Wohnen, Steuerdokumente). «fehlt» heisst: ein Wert wäre zu erwarten, ist aber nicht erfasst – z. B. Saldo '
               'per 31.12. unter «Vermögen». Nach dem Einreichen die Erklärung unter «Steuern» hochladen.</p>')
    return kopf + kpis + balken + form + hinweis


# ---------------------------------------------------------------- Notfallordner

def notfall(k: dict, db) -> str:
    import dokumente as dk
    import nachlass as nl
    import notfall as nf
    import versicherungen as vi
    import kinder as ki
    cfg = nf.konfiguration(k)
    heute = date.today()
    erfasst, total = nf.vollstaendigkeit(k)
    druck = (f'<div class="druck-kopf"><b>Notfallordner – {escape(str(k["haushalt"].get("name") or ""))}</b> · Stand '
             f'{heute:%d.%m.%Y} · vertraulich</div>')
    knoepfe = ('<div class="zeile nicht-drucken"><button type="button" onclick="window.print()">Drucken bzw. als PDF '
               'sichern</button></div>')
    kpis = '<div class="kpis nicht-drucken">' + "".join([
        kpi(f"{erfasst}/{total}", "Kontakte und Ablageorte erfasst", "", am.GRUEN if erfasst >= total - 2 else am.GELB),
        kpi(cfg["stand"] or "–", "zuletzt bearbeitet"),
    ]) + "</div>"
    # Personen und Kinder
    zeilen = [[escape(konfig.vollname(k, p["name"])), escape(str(p.get("geburtsdatum", ""))),
               escape(str(k["haushalt"].get("zivilstand", "")))]
              for p in k["personen"]]
    zeilen += [[escape(konfig.vollname(k, c["name"])) + " (Kind)", escape(str(ki.geburt(c) or "")), ""]
               for c in ki.liste(k)]
    personen_html = tabelle(["Name", "Geburtsdatum", "Zivilstand"], zeilen, zahlen_ab=9)
    # Schritte
    schritte = "".join(f'<div class="stb-punkt"><div class="text"><b>{escape(s_.was)}</b> '
                       f'<span class="status-stb beleg">{escape(s_.wann)}</span><small>{escape(s_.detail)}</small></div></div>'
                       for s_ in nf.erste_schritte(k))
    # Konten
    konten = vm.konten(db)
    kz = [[escape(x["name"]), escape(vm.ARTEN.get(x["art"], x["art"])), escape(x["person"] or "gemeinsam"),
           chf(abs(x["wert"] or 0)) + (f' {x["waehrung"]} {chf(abs(x["betrag"] or 0))}' if (x["waehrung"] or "CHF") != "CHF" else "")
           + (f' <small class="leise">{x["datum"][8:10]}.{x["datum"][5:7]}.{x["datum"][:4]}</small>'
                                          if x["datum"] else "")] for x in konten]
    konten_html = tabelle(["Konto", "Art", "Inhaber", "Letzter Saldo"], kz, zahlen_ab=3, karten=True) if kz else '<p class="leer">Keine Konten erfasst.</p>'
    # Vorsorge
    vz = []
    try:
        dk.tabellen(db)
        for d in dk.neueste(dk.alle(db), ("pk_ausweis", "saeule3a", "saeule3b")):
            vz.append([escape(d["person"] or "–"), escape(dk.TYPEN.get(d["typ"], d["typ"])),
                       escape(d["anbieter"] or d["dateiname"]), escape(d["stichtag"] or "")])
    except Exception:  # noqa: BLE001
        pass
    risiko = []
    for p in k["personen"]:
        r = p.get("risiko") or {}
        teile = [f"{lbl} CHF {chf(float(r.get(s_) or 0))}" for s_, lbl in (("partnerrente_pk", "Partnerrente PK/Jahr"),
                 ("waisenrente_pk", "Waisenrente PK/Jahr"), ("todesfallkapital_pk", "Todesfallkapital PK"),
                 ("todesfallkapital_extern", "Todesfallkapital Policen")) if float(r.get(s_) or 0)]
        if teile:
            risiko.append(f"<li><b>{escape(p['name'])}:</b> {escape(', '.join(teile))}</li>")
    vorsorge_html = ((tabelle(["Person", "Dokument", "Anbieter", "Stand"], vz, zahlen_ab=9) if vz else
                      '<p class="leise">Keine Vorsorgeausweise hochgeladen (Seite Vorsorge).</p>')
                     + (f'<p><b>Leistungen im Todesfall</b></p><ul>{"".join(risiko)}</ul>' if risiko else ""))
    # Versicherungen
    vertraege = vi.alle(db)
    vt = [[escape(vi.SPARTEN.get(v["sparte"], v["sparte"])), escape(v["versicherer"]), escape(v["police"]),
           escape(v["person"] or "–"), chf(v["praemie_jahr"] or 0)] for v in vertraege]
    vers_html = tabelle(["Sparte", "Versicherer", "Police", "Person", "Prämie/Jahr"], vt, zahlen_ab=4) if vt else \
        '<p class="leise">Keine Policen hochgeladen (Seite Versicherungen).</p>'
    # Liegenschaft
    w = k.get("wohnen") or {}
    lieg = ""
    if w.get("aktiv"):
        hyp = [x for x in konten if x["art"] == "hypothek"]
        lieg = karte("Liegenschaft", "<ul>" + "".join([
            f"<li>Kaufpreis CHF {chf(float(w.get('kaufpreis', 0) or 0))}, Hypothek fällig "
            f"{escape(str(w.get('hypothek_faellig') or '–'))}</li>",
            *[f"<li>{escape(x['name'])}: CHF {chf(abs(x['wert'] or 0))}</li>" for x in hyp],
            f"<li>Anteil im Todesfall siehe <a href=\"nachlass\">Nachlass</a></li>",
        ]) + "</ul>")
    # Kontakte (Formular)
    kontakte = cfg["kontakte"] + [{"rolle": r, "name": "", "telefon": "", "notiz": ""}
                                  for r in nf.KONTAKT_ROLLEN if r not in {c.get("rolle") for c in cfg["kontakte"]}][:max(0, 9 - len(cfg["kontakte"]))]
    kontakte.append({"rolle": "", "name": "", "telefon": "", "notiz": ""})
    k_zeilen = []
    for i, c in enumerate(kontakte):
        k_zeilen.append(f'<fieldset class="kind"><div class="felder">'
                        f'<label>Rolle<input name="k_rolle_{i}" value="{escape(str(c.get("rolle", "")))}"></label>'
                        f'<label>Name<input name="k_name_{i}" value="{escape(str(c.get("name", "")))}"></label>'
                        f'<label>Telefon / E-Mail<input name="k_telefon_{i}" value="{escape(str(c.get("telefon", "")))}"></label>'
                        f'<label>Notiz<input name="k_notiz_{i}" value="{escape(str(c.get("notiz", "")))}"></label></div></fieldset>')
    ablage = "".join(f'<label>{escape(t)}{f" <small class=\"leise\">{escape(h)}</small>" if h else ""}'
                     f'<input name="a_{s_}" value="{escape(str(cfg["ablage"].get(s_, "")))}" placeholder="wo liegt es?"></label>'
                     for s_, t, h in nf.ABLAGE)
    # Druckfassung: nur ausgefüllte Kontakte und Ablageorte
    druck_k = [[escape(c.get("rolle", "")), escape(c.get("name", "")), escape(c.get("telefon", "")), escape(c.get("notiz", ""))]
               for c in cfg["kontakte"] if c.get("name") or c.get("telefon")]
    druck_a = [[escape(t), escape(str(cfg["ablage"].get(s_, "")))] for s_, t, _ in nf.ABLAGE if cfg["ablage"].get(s_)]
    nur_druck = ('<div class="nur-druck">'
                 + karte("Wichtige Kontakte", tabelle(["Rolle", "Name", "Telefon / E-Mail", "Notiz"], druck_k, zahlen_ab=9)
                         if druck_k else "<p>–</p>")
                 + karte("Wo liegt was?", tabelle(["Was", "Wo"], druck_a, zahlen_ab=9) if druck_a else "<p>–</p>")
                 + (karte("Weitere Hinweise", f"<p>{escape(cfg['notizen'])}</p>") if cfg["notizen"] else "") + "</div>")
    form = nur_druck + (f'<form method="post" action="notfall" class="nicht-drucken"><input type="hidden" name="anzahl" value="{len(kontakte)}">'
            + karte("Wichtige Kontakte", "".join(k_zeilen))
            + karte("Wo liegt was?", f'<div class="felder">{ablage}</div>')
            + karte("Weitere Hinweise", f'<textarea name="notizen" rows="4" aria-label="Weitere Hinweise" placeholder="z. B. Wünsche zur Bestattung, '
                    f'Haustiere, laufende Zahlungen">{escape(cfg["notizen"])}</textarea>')
            + '<div class="zeile"><button>Notfallordner speichern</button>'
              '<button class="zweit" name="erledigt" value="1">Speichern und in der Nachlass-Checkliste abhaken</button></div></form>')
    offen = [t for s_, t, _, st in nl.checkliste(k) if not all(st.values())]
    nachlass_html = ("<p>Offene Punkte der Nachlass-Checkliste: " + escape(", ".join(offen)) + ' – <a href="nachlass">Nachlass</a></p>'
                     if offen else '<p class="gut">Nachlass-Checkliste erledigt.</p>')
    import fragebogen as fbg
    regelungen = fbg.fuer_notfallordner(k)
    if regelungen:
        for titel_, zeilen_ in regelungen:
            b_ = next(b for b in fbg.bereiche(k) if b.titel == titel_)
            kopf_ = ["", *[("" if w == fbg.HAUSHALT else w) for w in fbg.spalten(k, b_)]]
            nachlass_html += (f"<h3>{escape(titel_)}</h3>" + tabelle(
                kopf_, [[escape(fr), *[escape(a).replace("\n", "<br>") or "–" for a in an]] for fr, an in zeilen_],
                zahlen_ab=99))
        nachlass_html += ('<p class="leise nicht-drucken">Aus den <a href="nachlass/fragebogen">Fragebögen zum Nachlass</a> '
                          '– dort ergänzen oder ändern.</p>')
    else:
        nachlass_html += ('<p class="leise nicht-drucken">Die <a href="nachlass/fragebogen">Fragebögen zum Nachlass</a> '
                          'ausfüllen – die Antworten erscheinen hier (z. B. wo das Testament liegt, wer beauftragt ist).</p>')
    return (druck + kpis + knoepfe
            + karte("Personen", personen_html)
            + karte("Erste Schritte im Todesfall", schritte)
            + karte("Wen melden – Liste für die Hinterbliebenen",
                    tabelle(["", "Stelle", "Wozu", "Person"],
                            [["☐", escape(s_), escape(w_), escape(p_ or "")] for s_, w_, p_ in nf.meldeliste(k, db)],
                            zahlen_ab=99, responsiv=True)
                    + '<p class="leise">Aus den erfassten Konten, Vorsorgedokumenten und Versicherungen – zum Abhaken '
                      'beim Ausdrucken.</p>')
            + karte("Konten und Vermögen", konten_html)
            + karte("Vorsorge", vorsorge_html)
            + karte("Versicherungen", vers_html)
            + lieg
            + karte("Testament, Vorsorgeauftrag, Begünstigungen", nachlass_html)
            + form)


# ---------------------------------------------------------------- Jahresbericht

def bericht(k: dict, db, q: dict | None = None) -> str:
    import bericht as br
    q = q or {}
    heute = date.today()
    try:
        jahr = int((q.get("jahr") or [heute.year])[0])
    except ValueError:
        jahr = heute.year
    b = br.erstellen(k, db, jahr, heute)
    staende = br.staende(db)
    erstes = int(staende[0][0][:4]) if staende else heute.year
    jahre = "".join(f'<option{" selected" if j == jahr else ""}>{j}</option>' for j in range(min(erstes, heute.year - 3), heute.year + 1))
    kopf = (f'<form method="get" action="bericht" class="nicht-drucken"><div class="zeile">'
            f'<label>Jahr<select name="jahr" onchange="this.form.submit()">{jahre}</select></label></div></form>'
            f'<div class="druck-kopf"><b>Jahresbericht {jahr} – {escape(str(k["haushalt"].get("name") or ""))}</b> · '
            f'erstellt {heute:%d.%m.%Y}</div>')

    def datum_txt(d):
        return f"{d[8:10]}.{d[5:7]}.{d[:4]}" if len(d) >= 10 else "–"

    zeilen = []
    for z in b.zeilen:
        einheit = (lambda v: f"{v:.1f} %") if z.schluessel == "sparquote" else chf
        d = z.differenz
        klasse = "gut" if z.besser else "schlecht" if z.besser is False else ""
        delta = ("–" if d is None else
                 f'<span class="{klasse}">{"+" if d > 0 else "−" if d < 0 else "±"}'
                 f'{(f"{abs(d):.1f}" if z.schluessel == "sparquote" else chf(abs(d)))}</span>')
        zeilen.append([escape(z.titel), einheit(z.vorher) if z.vorher is not None else "–",
                       einheit(z.jetzt) if z.jetzt is not None else "–", delta])
    kz = (tabelle(["Kennzahl", "Vorjahr", str(jahr), "±"], zeilen)
          + f'<p class="leise">Stand Vorjahr: {datum_txt(b.stand_vorjahr)}, Stand {jahr}: {datum_txt(b.stand)}.</p>'
          if zeilen else '<p class="leer">Noch keine Kennzahlen.</p>')
    if not b.stand_vorjahr:
        kz += ('<p class="leise">Für das Vorjahr gibt es noch keinen gespeicherten Stand. Ab jetzt hält die App jeden Monat '
               'einen Stand fest; das Nettovermögen wird, wo möglich, aus den Saldi per Jahresende ergänzt.</p>')
    # Verlauf des Nettovermögens aus den Saldi
    verlauf = karte("Nettovermögen", dg.linie({"Nettovermögen": vm.verlauf(db, monate=60)}))
    ampel_zeilen = []
    for bereich, s_ in sorted(b.ampeln.items(), key=lambda x: {am.ROT: 0, am.GELB: 1}.get(x[1], 2)):
        v = b.ampeln_vorjahr.get(bereich)
        ampel_zeilen.append([f"{licht(s_)} {escape(bereich)}", f"{licht(v)} {escape(am.TEXT.get(v, ''))}" if v else "–"])
    ampeln = karte("Ampeln", tabelle(["Bereich", "Vorjahr"], ampel_zeilen, zahlen_ab=9) if ampel_zeilen else
                   '<p class="leer">Keine Ampeln.</p>')
    aussagen = karte("Das Wichtigste", hinweisliste(b.aussagen) if b.aussagen else
                     '<p class="leise">Noch kein Vergleich möglich – der Bericht wird mit jedem gespeicherten Stand aussagekräftiger.</p>')
    mass = ""
    if b.massnahmen:
        mz = [[escape(w), escape(t), f'<a class="nicht-drucken" href="{escape(s_)}">öffnen</a>'] for w, t, s_ in b.massnahmen]
        mass = karte("Massnahmen für die nächsten 12 Monate", tabelle(["Wann", "Was", ""], mz, zahlen_ab=9))
    knoepfe = ('<form method="post" action="bericht/stand" class="nicht-drucken"><div class="zeile">'
               '<button class="zweit">Stand jetzt speichern</button>'
               '<button type="button" onclick="window.print()">Drucken bzw. als PDF sichern</button></div></form>'
               f'<p class="leise nicht-drucken">{len(staende)} gespeicherte Monatsstände. Die App speichert jeden Monat '
               'automatisch einen Stand; «Stand jetzt speichern» ersetzt den Stand des laufenden Monats.</p>')
    return kopf + aussagen + karte("Kennzahlen im Vergleich", kz) + verlauf + ampeln + mass + knoepfe


# ---------------------------------------------------------------- Neu sichten

def sichtung_fortschritt() -> str:
    """Hinweis während eine Sichtung läuft (Start nach Update oder Knopf), mit automatischer Aktualisierung."""
    import sichtung
    s = sichtung.STAND
    if not s["laeuft"]:
        return ""
    anteil = f"{s['fertig']} von {s['gesamt']}" if s["gesamt"] else "wird vorbereitet"
    aktuell = f" – gerade: {escape(s['aktuell'])}" if s["aktuell"] else ""
    return (f'<div class="meldung nicht-drucken" id="sichtung-laeuft">{licht(am.GELB, "läuft")} Dokumente werden neu '
            f'gesichtet ({escape(s["ausloeser"])}): {anteil}{aktuell}. Gescannte Dokumente brauchen beim ersten Mal '
            'etwas länger (Texterkennung). <a href="">aktualisieren</a></div>')


def sichtung_knopf(zurueck: str, text: str = "Alle Dokumente neu sichten") -> str:
    laeuft = sichtung_fortschritt()
    if laeuft:
        return laeuft
    return (f'<form method="post" action="dokumente/neu-sichten" data-status="Dokumente werden neu gelesen …" class="nicht-drucken">'
            f'<input type="hidden" name="zurueck" value="{zurueck}"><div class="zeile"><button class="zweit klein">'
            f'{escape(text)}</button><span class="leise">mit der aktuellen Erkennung, ohne erneutes Hochladen</span></div></form>')


def sichtung_karte(db) -> str:
    import sichtung
    b = sichtung.letzte(db)
    if b:
        zeit = f"{b.zeit[8:10]}.{b.zeit[5:7]}.{b.zeit[:4]} {b.zeit[11:16]}"
        info = (f"<p>Zuletzt: {zeit} ({escape(b.ausloeser)}, Version {escape(b.version)}) – {b.geprueft} geprüft, "
                f"{len(b.geaendert)} mit neuen Werten, {len(b.neu)} neu"
                + (f", {b.geschuetzt} von Hand bearbeitete belassen" if b.geschuetzt else "")
                + (f", {b.fehlend} ohne Originaldatei" if b.fehlend else "")
                + (f", {b.buchungen} Buchungen neu kategorisiert" if b.buchungen else "") + ".</p>")
        if b.details:
            zeilen = []
            vorher = None
            for d_ in b.details:
                gleich = (d_["bereich"], d_["dokument"]) == vorher
                vorher = (d_["bereich"], d_["dokument"])
                dok = "" if gleich else (f'<span>{escape(d_["bereich"])} · <a href="{escape(d_["link"])}">'
                                         f'{escape(d_["dokument"])}</a></span>')
                zeilen.append([dok, escape(d_["feld"]), f'<span class="leise">{escape(d_["alt"])}</span>',
                               f'<b>{escape(d_["neu"])}</b>'])
            info += ("<details open><summary>Geänderte Werte</summary>"
                     + tabelle(["Dokument", "Feld", "vorher", "neu"], zeilen, zahlen_ab=9, karten=True)
                     + (hinweisliste([x for x in b.geaendert if "bitte neu übernehmen" in x]) if any(
                         "bitte neu übernehmen" in x for x in b.geaendert) else "")
                     + "</details>")
        elif b.geaendert or b.neu:
            info += "<details><summary>Änderungen</summary>" + hinweisliste(b.geaendert + b.neu) + "</details>"
        if b.fehler:
            info += hinweisliste(["Fehler: " + f for f in b.fehler])
    else:
        info = '<p class="leise">Noch nicht gesichtet.</p>'
    form = ('<form method="post" action="dokumente/neu-sichten" data-status="Dokumente werden neu gelesen …">'
            '<input type="hidden" name="zurueck" value="daten">'
            '<label class="entfernen"><input type="checkbox" name="alle" value="1">auch von Hand oder per KI bearbeitete '
            'Dokumente (überschreibt deren Korrekturen)</label>'
            '<div class="zeile"><button>Jetzt neu sichten</button></div></form>')
    return karte("Dokumente neu sichten", '<p class="leise">Nach jedem App-Update liest die App alle gespeicherten Policen, '
                 'Vorsorge- und Steuerdokumente mit der neuen Erkennung neu und kategorisiert die Buchungen neu – ohne '
                 'erneutes Hochladen. Von Hand korrigierte Werte bleiben erhalten; geänderte Werte bereits übernommener '
                 'Dokumente erscheinen wieder als «noch nicht übernommen».</p>' + info + form)


# ---------------------------------------------------------------- Dokumente verwalten

def auswahl_zelle(schluessel: str) -> str:
    return f'<input type="checkbox" name="sel_{escape(schluessel)}" value="1" aria-label="auswählen">'


def loesch_knopf(schluessel: str, frage: str = "Eintrag löschen?") -> str:
    return (f'<button class="zweit klein loeschen" name="einzeln" value="{escape(schluessel)}" '
            f'onclick="return confirm(\'{escape(frage)}\')" title="löschen" aria-label="löschen">✕</button>')


def loesch_form(inhalt: str, zurueck: str, bereich: str = "", alle_text: str = "") -> str:
    """Tabelle mit Auswahl-Kästchen und Lösch-Knöpfen in ein Formular packen (keine verschachtelten Formulare)."""
    alle = (f'<input type="hidden" name="bereich" value="{escape(bereich)}">'
            f'<button class="zweit klein" name="aktion" value="alle" onclick="return confirm(\'{escape(alle_text)}\')">'
            f'{escape(alle_text.split("?")[0])}</button>') if alle_text else ""
    return (f'<form method="post" action="dokumente/loeschen" class="loesch-form" data-status="Wird gelöscht …">'
            f'<input type="hidden" name="zurueck" value="{escape(zurueck)}">' + inhalt
            + '<div class="zeile nicht-drucken"><label class="entfernen"><input type="checkbox" data-alle>alle auswählen</label>'
              '<button class="zweit klein" onclick="return confirm(\'Ausgewählte Einträge und Dateien löschen?\')">'
              'Ausgewählte löschen</button>' + alle + "</div></form>")


def dokumente(k: dict, db, q: dict | None = None) -> str:
    import konfig
    import verwaltung as vw
    q = q or {}
    filt = (q.get("bereich") or [""])[0]
    if filt not in vw.BEREICHE:
        filt = ""
    alle = vw.eintraege(db, konfig.datenordner())
    liste = [e for e in alle if not filt or e.schluessel.startswith(filt + ":")]
    dateien = [e for e in alle if e.original]
    gross = sum(e.groesse for e in alle)
    dup = [e for e in alle if e.duplikat_von]
    ohne_text = [e for e in dateien if text_status(e.text)[0] == am.ROT]
    kpis = '<div class="kpis">' + "".join([
        kpi(str(len(dateien)), "Dokumente mit Datei"),
        kpi(vw.groesse_text(gross), "Speicher"),
        kpi(str(len(dup)), "Duplikate", "", am.GELB if dup else am.GRUEN),
        kpi(str(len(ohne_text)), "ohne Text (gescannt)", "", am.ROT if ohne_text else am.GRUEN),
    ]) + "</div>"
    reiter = '<div class="zeile reiter nicht-drucken">' + "".join(
        f'<a class="knopf{"" if (b == filt) else " zweit"} klein" href="dokumente{"?bereich=" + b if b else ""}">'
        f'{escape(t)} ({sum(1 for e in alle if not b or e.schluessel.startswith(b + ":"))})</a>'
        for b, t in [("", "Alle")] + list(vw.BEREICHE.items())) + "</div>"
    zeilen = []
    for e in liste:
        if e.original:
            ts, tt = text_status(e.text)
            datei = f'{licht(ts, tt)} <a href="{escape(e.original)}">{vw.groesse_text(e.groesse)}</a>'
        else:
            datei = '<span class="leise">–</span>'
        dup_txt = (f' <span class="status-stb fehlt" title="gleicher Inhalt wie ein älteres Dokument">Duplikat</span>'
                   if e.duplikat_von else "")
        datum = e.datum[8:10] + "." + e.datum[5:7] + "." + e.datum[:4] if len(e.datum) >= 10 else e.datum
        unter = " · ".join(x for x in (e.bereich, e.art, e.person, datum) if x)
        # Art, Person und Datum unter dem Titel: auf dem Handy eine kurze Karte statt sieben Zeilen
        zeilen.append([auswahl_zelle(e.schluessel),
                       f'<a href="{escape(e.link)}">{escape(e.titel)}</a>{dup_txt}<br><small class="leise">{escape(unter)}</small>',
                       datei, loesch_knopf(e.schluessel, f"{e.titel} löschen?")])
    if not zeilen:
        return kpis + reiter + karte("Dokumente", '<p class="leer">Keine Einträge.</p>')
    bereich_name = vw.BEREICHE.get(filt, "")
    tab = tabelle(["", "Dokument", "Datei", ""], zeilen, zahlen_ab=9, filter=True, responsiv=False)
    extra = ""
    if dup:
        extra = ('<button class="zweit klein" name="aktion" value="duplikate" onclick="return confirm('
                 f"'{len(dup)} Duplikat(e) löschen? Das jeweils älteste Dokument bleibt.')\">"
                 f"{len(dup)} Duplikat(e) löschen</button>")
    inhalt = tab + (f'<div class="zeile nicht-drucken">{extra}</div>' if extra else "")
    form = loesch_form(inhalt, "dokumente" + (f"?bereich={filt}" if filt else ""), filt,
                       f"Alle {bereich_name or 'Einträge'} löschen? Dateien und Werte werden endgültig entfernt.")
    return (kpis + reiter + karte("Gespeicherte Dokumente und Einträge", form
                                  + '<p class="leise">Löschen entfernt den Eintrag und die Originaldatei im Datenordner. Bereits in '
                                    'die Einstellungen übernommene Werte bleiben erhalten. Buchungen: löscht alle Buchungen '
                                    'des Kontos (Saldi unter «Vermögen» bleiben).</p>')
            + sichtung_knopf("dokumente", "Alle Dokumente neu sichten"))


# ---------------------------------------------------------------- Vorschläge

def vorschlaege(k: dict, db, q: dict | None = None) -> str:
    import konfig
    import meta
    import vorschlaege as vs
    alle = vs.sammeln(k, db, konfig.datenordner())
    st = vs.status(db)
    sichtbar = [v for v in alle if v.schluessel not in st]
    weg = [v for v in alle if v.schluessel in st]
    hoch = sum(1 for v in sichtbar if v.gewicht == vs.HOCH)
    kpis = '<div class="kpis">' + "".join([
        kpi(str(len(sichtbar)), "Vorschläge offen", "", am.GELB if sichtbar else am.GRUEN),
        kpi(str(hoch), "davon wichtig", "", am.ROT if hoch else am.GRUEN),
        kpi(str(sum(1 for v in weg if st[v.schluessel] == "gemeldet")), "gemeldet"),
        kpi(str(sum(1 for v in weg if st[v.schluessel] == "ausgeblendet")), "ausgeblendet"),
        kpi(str(len(vs.erledigt(db, meta.version()))), f"mit {meta.version()} erledigt", "", am.GRUEN),
    ]) + "</div>"
    intro = ('<p>Die App leitet aus deinen Daten ab, wo sie besser werden kann: Werte, die du in Dokumenten von Hand '
             'korrigieren musstest, Felder, die sie nicht erkennt, Fehler im Protokoll, fehlende kantonale Werte und '
             'Einstellungen mit roter Ampel. Alles ist <b>anonymisiert</b> – Namen, Orte, Policen- und Kontonummern, '
             'Dateinamen, Datumsangaben und Beträge sind ersetzt. <b>Nichts wird automatisch gesendet:</b> du siehst unten '
             'genau den Text, den du kopieren, herunterladen oder als GitHub-Issue öffnen kannst.</p>')
    farbe = {vs.HOCH: am.ROT, vs.MITTEL: am.GELB, vs.TIEF: am.GRAU}

    def zeilen(liste, mit_status=False):
        z = []
        for v in liste:
            n = f" ({v.anzahl}×)" if v.anzahl > 1 else ""
            unten = " · ".join(x for x in (v.bereich, st.get(v.schluessel, "") if mit_status else "", v.detail) if x)
            z.append(f'<label class="vorschlag">{auswahl_zelle(v.schluessel)}<span>'
                     f'{licht(farbe[v.gewicht], vs.PRIO_TEXT[v.gewicht])} {escape(v.titel)}{n}'
                     f'<span class="leise">{escape(unten)}</span></span></label>')
        return "".join(z)

    if sichtbar:
        liste = (zeilen(sichtbar)
                 + '<div class="zeile nicht-drucken"><label class="entfernen"><input type="checkbox" data-alle>alle '
                   'auswählen</label><button class="zweit klein" name="aktion" value="ausblenden">Ausgewählte ausblenden'
                   '</button><button class="zweit klein" name="aktion" value="gemeldet">Ausgewählte als gemeldet '
                   'markieren</button></div>')
    else:
        liste = '<p class="leer">Keine offenen Vorschläge – die App findet in deinen Daten nichts zu verbessern.</p>'
    teil_liste = karte("Vorschläge aus deinen Daten",
                       f'<form method="post" action="vorschlaege">{liste}</form>'
                       '<p class="leise">Ausgeblendete und gemeldete Vorschläge kommen nicht in den Text zum Weitergeben. '
                       'Rot = wichtig (z. B. von Hand korrigierte Werte), gelb = mittel, grau = tief.</p>')
    idee_liste = "".join(
        f'<li>{escape(i["text"])} <button class="zweit klein loeschen" name="aktion" value="idee_loeschen_{i["id"]}" '
        f'onclick="return confirm(\'Idee löschen?\')">Löschen</button></li>' for i in vs.ideen(db))
    teil_idee = karte("Eigene Idee", '<form method="post" action="vorschlaege">'
                      + (f"<ul>{idee_liste}</ul>" if idee_liste else "")
                      + '<textarea name="idee" rows="3" class="kurz" aria-label="Eigene Idee" placeholder="Was fehlt dir, was stört dich?"></textarea>'
                        '<div class="zeile"><button name="aktion" value="idee">Hinzufügen</button></div></form>'
                        '<p class="leise">Namen, Beträge und Daten werden beim Weitergeben ersetzt – schreib trotzdem '
                        'nichts Persönliches hinein.</p>')
    kanton = str(k["haushalt"].get("kanton") or "").upper()
    mit_auszug = (q or {}).get("auszuege") in (["1"], ["on"])
    a_info: dict = {}
    auszuege = vs.textauszuege(k, db, a_info) if mit_auszug else None
    import leistung as le
    import usability as us
    if us.letztes(db)[0] is None:                       # erstes Mal: gleich prüfen (sonst im Hintergrund, täglich)
        us.sichern(db, us.pruefen(k, db))
    text = vs.bericht(sichtbar, meta.version(), kanton, auszuege, [e[0] for e in vs.erledigt(db, meta.version())],
                      le.bericht_text(db, konfig.datenordner()), us.bericht_text(db))
    link = vs.issue_link(meta.repository(), text, meta.version())
    schalter = ('<form method="get" action="vorschlaege" class="nicht-drucken"><label class="wahl">'
                f'<input type="checkbox" name="auszuege" value="1" onchange="this.form.submit()"'
                f'{" checked" if mit_auszug else ""}> Anonymisierte Textauszüge der betroffenen Dokumente anhängen'
                '</label><p class="leise">Hilft, die Erkennung zu verbessern, ohne die PDFs zu schicken: nur Zeilen '
                'rund um die betroffenen Felder, alle Ziffern durch 9 ersetzt (z. B. «CHF 9\'999.99»), Namen, Anrede- '
                'und Adresszeilen entfernt. Prüfe den Text unten trotzdem, bevor du ihn weitergibst.</p></form>')
    if mit_auszug:
        teile_ = [f"{len(auszuege or [])} Textauszug/-auszüge angehängt (Abschnitt «Textauszüge» am Ende des Textes)"
                  f" – {a_info.get('probleme', 0)} Dokument(e) mit Erkennungsproblemen."]
        if a_info.get("ohne_text"):
            teile_.append(f"Ohne gespeicherten Text: {', '.join(a_info['ohne_text'])} – Dokument erneut hochladen.")
        if a_info.get("ohne_zeilen"):
            teile_.append(f"Keine passenden Zeilen gefunden: {', '.join(a_info['ohne_zeilen'])}.")
        if a_info.get("fehler"):
            teile_.append(f"Fehler: {a_info['fehler']}")
        schalter += (f'<p class="{"gut" if auszuege else "warn"}">' + escape(" ".join(teile_)) + "</p>")
    teil_text = karte("Weitergeben", (
        schalter
        + f'<textarea id="vorschlaege-text" class="mittel" readonly aria-label="Vorschläge als Text">{escape(text)}</textarea>'
        '<div class="zeile nicht-drucken">'
        '<button type="button" class="zweit" data-kopieren="vorschlaege-text">Kopieren</button>'
        f'<a class="knopf zweit" href="vorschlaege.md{"?auszuege=1" if mit_auszug else ""}">Herunterladen (.md)</a>'
        f'<a class="knopf" href="{escape(link)}" target="_blank" rel="noopener noreferrer">Als GitHub-Issue öffnen</a></div>'
        '<p class="leise">«Als GitHub-Issue öffnen» füllt auf GitHub ein neues Issue mit diesem Text vor – abgeschickt wird '
        'erst, wenn du dort auf «Submit» klickst (GitHub-Konto nötig; das Issue ist öffentlich). Danach die Vorschläge '
        'oben als gemeldet markieren.</p>') if sichtbar else '<p class="leer">Nichts weiterzugeben.</p>')
    teil_weg = ""
    if weg:
        teil_weg = ('<details class="karte"><summary>Ausgeblendet und gemeldet (' + str(len(weg)) + ")</summary>"
                    '<form method="post" action="vorschlaege">'
                    + zeilen(weg, True)
                    + '<div class="zeile"><button class="zweit klein" name="aktion" value="einblenden">Ausgewählte '
                      'wieder einblenden</button><button class="zweit klein" name="aktion" value="alle_einblenden">Alle '
                      'wieder einblenden</button></div></form></details>')
    erl = vs.erledigt(db)
    teil_erledigt = ""
    if erl:
        z = []
        for v, version, datum, durch in erl:
            wie = f"durch Update auf {version}" if durch == "update" else "durch deine Änderung"
            z.append(f'<li>{licht(am.GRUEN, "erledigt")} {escape(v.titel)} '
                     f'<span class="leise">· {escape(v.bereich)} · {escape(wie)} · {escape(datum)}</span></li>')
        teil_erledigt = ('<details class="karte"' + (" open" if any(e[1] == meta.version() and e[3] == "update"
                                                                      for e in erl) else "")
                         + f'><summary>Erledigt ({len(erl)})</summary><ul class="hinweise">{"".join(z)}</ul>'
                         '<p class="leise">Die App merkt sich die offenen Vorschläge. Kommt einer nach einem Update nicht '
                         'mehr vor – z. B. weil die neue Version ein Feld jetzt selbst richtig liest –, wird er hier '
                         'abgehakt. Bei Dokumenten erkennt sie das, sobald die Version deine Korrekturen selbst trifft; '
                         'deine Werte bleiben dabei unverändert.</p></details>')
    return (kpis + karte("Woher die Vorschläge kommen", intro) + teil_liste + teil_text + teil_idee + teil_erledigt
            + ux_karte(k, db) + usability_karte(db) + leistung_karte(db) + teil_weg)


def usability_karte(db) -> str:
    """Usability-Score gesamt und pro Seite mit den gefundenen Problemen."""
    import usability as us
    e, vorher = us.letztes(db)
    if not e:
        return ""
    farbe = am.GRUEN if e.score >= 90 else am.GELB if e.score >= 75 else am.ROT
    diff = f" ({'+' if e.score >= vorher.score else ''}{e.score - vorher.score} seit {vorher.version})" if vorher else ""
    kpis = '<div class="kpis">' + "".join([
        kpi(f"{e.score}/100", "Usability-Score" + diff, "", farbe),
        kpi(str(sum(1 for s in e.seiten if s.score < 100)), "Seiten mit Verbesserungspotenzial"),
        kpi(str(sum(len(s.probleme) for s in e.seiten) + len(e.darstellung)), "gefundene Punkte"),
    ]) + "</div>"
    zeilen = []
    for s in (x for x in e.seiten if x.score < 100):
        st_ = am.GRUEN if s.score >= 90 else am.GELB if s.score >= 75 else am.ROT
        probleme = "<br>".join(f"{escape(p.titel)} <span class=\"leise\">– {escape(p.detail)}</span>" for p in s.probleme)
        zeilen.append([f'{licht(st_)} <a href="{s.pfad or "./"}">{escape(s.titel)}</a>', str(s.score),
                       f"<div>{probleme or '<span class=\"gut\">keine Auffälligkeiten</span>'}</div>"])
    gut = [s.titel for s in e.seiten if s.score >= 100]
    tab = (tabelle(["Seite", "Score", "Gefunden"], zeilen, zahlen_ab=1, responsiv=True) if zeilen else "") + (
        f'<p class="leise">Ohne Auffälligkeiten: {escape(", ".join(gut))}.</p>' if gut else "")
    dar = ""
    if e.darstellung:
        dar = "<h3>Darstellung (alle Seiten)</h3>" + hinweisliste([f"{p.titel} – {p.detail}" for p in e.darstellung])
    erkl = ('<p class="leise">Die App zeigt alle Seiten mit deinen Daten an und prüft sie automatisch: lange Seiten, '
            'Tabellen, die auf dem Handy seitlich scrollen oder sehr lang werden, Formulare, Felder ohne Beschriftung, '
            'viele Kennzahlen, Diagramme ohne Beschreibung, Ladezeit und den Farbkontrast in Hell und '
            f'Dunkel. Pro Seite 100 Punkte minus Abzüge. Geprüft {escape(e.zeit.replace("T", " "))} (Version '
            f'{escape(e.version)}); läuft einmal am Tag im Hintergrund. Die Punkte stehen auch oben in der Liste '
            '(Bereich «Usability») und im Text zum Weitergeben.</p>')
    knopf = ('<form method="post" action="vorschlaege/usability" class="zeile nicht-drucken">'
             '<button class="zweit">Jetzt prüfen</button></form>')
    return f'<div id="usability">{karte("Usability", kpis + tab + dar + erkl + knopf)}</div>'


def leistung_karte(db) -> str:
    """Messwerte zur Leistung: System, Datenmengen, Ladezeiten und Rechenzeiten dieser Version."""
    import leistung as le
    ms, vorher = le.messungen(db)
    s = le.system(db, konfig.datenordner())
    mb = lambda b: f"{b / 1024 / 1024:,.0f} MB".replace(",", "'")  # noqa: E731
    kpis = ('<div class="kpis">'
            + kpi(f"{s['kerne']} Kerne", f"Last {s['last'][0]} / {s['last'][1]} / {s['last'][2]} (1/5/15 Min.)")
            + kpi(mb(s["ram_frei"]), f"RAM frei von {mb(s['ram_total'])}")
            + kpi(mb(s["prozess"]), f"Speicher der App · läuft seit {s['laufzeit_h']:g} h")
            + kpi(mb(s["db"] + s["dokumente"]), f"Daten (Datenbank {mb(s['db'])}, Dokumente {mb(s['dokumente'])})")
            + (kpi(f"{s['treffer']:.0f} %", "aus dem Zwischenspeicher") if s.get("treffer") is not None else "")
            + "</div>")
    arten = {"seite": "Seite", "aktion": "Aktion", "funktion": "Berechnung", "hintergrund": "Hintergrund"}

    def zeit(v):
        return f"{v / 1000:.1f} s" if v >= 1000 else f"{v:.0f} ms" if v >= 1 else "< 1 ms"

    def farbe(m):
        grenze = le.LANGSAM_SEITE_MS if m.art in ("seite", "aktion") else le.LANGSAM_FUNKTION_MS
        return am.ROT if m.mittel_ms >= 2 * grenze else am.GELB if m.mittel_ms >= grenze else am.GRUEN
    zeilen = [[licht(farbe(m)) + escape(m.name), arten.get(m.art, m.art), str(m.anzahl), zeit(m.mittel_ms), zeit(m.max_ms),
               "" if m.vorher_ms is None else zeit(m.vorher_ms)] for m in ms[:40]]
    tab = (tabelle(["Was", "Art", "Aufrufe", "Ø", "Längster", f"Ø {vorher}" if vorher else "Vorversion"], zeilen,
                   zahlen_ab=2, responsiv=True) if zeilen else '<p class="leise">Noch keine Messungen in dieser Version.</p>')
    daten = ", ".join(f"{t} {n:,}".replace(",", "'") for t, n in s["zeilen"].items() if n)
    return karte("Leistung", kpis + "<details><summary>Ladezeiten und Rechenzeiten dieser Version</summary>" + tab
                 + "</details>" + (f'<p class="leise">Datensätze: {escape(daten)}</p>' if daten else "")
                 + '<p class="leise">Gemessen werden Ladezeit jeder Seite und Aktion, die grossen Berechnungen (z. B. '
                   'Finanzplan, Ampeln, Erinnerungen, Texterkennung) und die Hintergrundaufgaben – pro Version, sortiert nach '
                   'der gesamten Zeit. Langsame Stellen erscheinen oben als Vorschlag im Bereich «Leistung»; die Messwerte '
                   '(nur Zeiten und Mengen) stehen auch im Text zum Weitergeben.</p>')


# ---------------------------------------------------------------- Verfügungen (Testament & Co.)

def _vf_feld(f, wert: str) -> str:
    name = escape(f.schluessel)
    hilfe = f'<small class="leise">{escape(f.hilfe)}</small>' if f.hilfe else ""
    if f.art == "auswahl" and f.schluessel in ("ziel",):
        optionen = "".join(
            f'<label class="wahl"><input type="radio" name="{name}" value="{escape(o.wert)}"'
            f'{" checked" if o.wert == wert else ""}><span>{escape(o.text)}</span></label>' for o in f.optionen)
        return f'<fieldset class="breit wahl-gruppe"><legend>{escape(f.text)}</legend>{optionen}{hilfe}</fieldset>'
    if f.art == "auswahl":
        opts = "".join(f'<option value="{escape(o.wert)}"{" selected" if o.wert == wert else ""}>{escape(o.text)}</option>'
                       for o in f.optionen)
        return f'<label>{escape(f.text)}<select name="{name}">{opts}</select>{hilfe}</label>'
    if f.art == "lang":
        return (f'<label class="breit">{escape(f.text)}<textarea name="{name}" class="kurz" rows="3">{escape(wert)}'
                f'</textarea>{hilfe}</label>')
    typ = {"datum": "date", "zahl": "text"}.get(f.art, "text")
    modus = ' inputmode="decimal"' if f.art == "zahl" else ""
    return f'<label>{escape(f.text)}<input type="{typ}" name="{name}" value="{escape(wert)}"{modus}>{hilfe}</label>'


def verfuegungen(k: dict, db, q: dict | None = None) -> str:
    from urllib.parse import quote
    import fragebogen as fb
    import nachlass as nl
    import verfuegungen as vf
    q = q or {}
    typ = (q.get("typ") or [""])[0]
    wer = (q.get("wer") or [""])[0]
    hinweis = ('<p class="leise">Die Entwürfe ersetzen keine Rechtsberatung. Bei Liegenschaften, Patchwork-Familien, '
               'Unternehmen oder grossen Vermögen das Testament von einer Notarin bzw. einem Anwalt prüfen lassen. '
               'Alles bleibt in Home Assistant.</p>')
    if typ not in vf.NACH_TYP or typ not in [t_.schluessel for t_ in vf.typen(k)]:
        zeilen = []
        for t_ in vf.typen(k):
            zellen = [f"<b>{escape(t_.titel)}</b><br><small class=\"leise\">{escape(t_.form)}</small>"]
            for w in vf.spalten(k, t_):
                begonnen = vf.begonnen(k, t_, w)
                zellen.append(f'<a class="knopf {"zweit " if begonnen else ""}klein" '
                              f'href="verfuegungen?typ={t_.schluessel}&amp;wer={quote(w)}">'
                              f'{"Entwurf bearbeiten" if begonnen else "Erstellen" if t_.je_person else "Gemeinsam erstellen"}</a>'
                              + (f' <small class="leise">{licht(am.GRUEN, "begonnen")}begonnen</small>' if begonnen else ""))
            if not t_.je_person:
                zellen += [""] * (len(k["personen"]) - 1)
            zeilen.append(zellen)
        kopf = ["Dokument", *[escape(p["name"]) for p in k["personen"]]]
        return (karte("Verfügungen erstellen",
                      '<p>Mit Fragen und Optionen zum Entwurf: Die App kennt eure Familiensituation (Zivilstand, Kinder, '
                      'Liegenschaft), rechnet beim Testament die Pflichtteile nach geltendem Recht und schreibt den Text. '
                      'Danach von Hand abschreiben bzw. ausdrucken, datieren und unterschreiben.</p>'
                      + tabelle(kopf, zeilen, zahlen_ab=99, responsiv=True) + hinweis)
                + '<p class="leise">Wo die fertigen Dokumente liegen, gehört in die <a href="nachlass/fragebogen">'
                  'Fragebögen zum Nachlass</a> – von dort in den <a href="notfall">Notfallordner</a>.</p>')
    t_ = vf.NACH_TYP[typ]
    if wer not in vf.spalten(k, t_):
        wer = vf.spalten(k, t_)[0]
    a = vf.mit_vorgaben(k, typ, wer)
    felder = "".join(_vf_feld(f, str(a.get(f.schluessel, ""))) for f in vf.fragen(k, typ, wer))
    andere = "".join(f' · <a href="verfuegungen?typ={typ}&amp;wer={quote(w)}">{escape(w)}</a>'
                     for w in vf.spalten(k, t_) if w != wer)
    titel = f"{t_.titel} – {'beide' if wer == vf.HAUSHALT else wer}"
    form = (f'<form method="post" action="verfuegungen"><input type="hidden" name="typ" value="{typ}">'
            f'<input type="hidden" name="wer" value="{escape(wer)}"><div class="felder">{felder}</div>'
            '<div class="zeile"><button>Speichern und Entwurf aktualisieren</button></div></form>')
    teile = [f'<p class="nicht-drucken"><a href="verfuegungen">← alle Verfügungen</a>{andere}</p>',
             karte(f"Fragen: {titel}", form).replace('<section class="karte"', '<section class="karte nicht-drucken"', 1)]
    if typ == "testament":
        l = vf.lage(k, wer, a, nl.nachlass_von(k, db, wer)[0])
        v = vf.verteilung(l, a)
        zeilen = [[escape(e), vf._pz(g), vf._pz(p_), f"<b>{vf._pz(n)}</b>",
                   chf(float(n) * l.nachlass) if l.nachlass else "–"] for e, g, p_, n in v.zeilen]
        info = (f'<p class="leise">Verfügbare Quote: {vf._pz(vf.verfuegbar(l))}. Pflichtteile: Nachkommen und Ehegatte je '
                'die Hälfte des gesetzlichen Erbteils, Eltern keinen (seit 2023). Konkubinatspartner sind ohne Testament '
                'keine Erben. Beträge: geschätzter Nachlass laut Vermögen und Liegenschaft.</p>')
        if v.nutzniessung:
            info += ('<p class="leise">Nutzniessung: Der Ehegatte nutzt zusätzlich den Anteil der gemeinsamen Kinder '
                     'lebenslang (Erträge, Wohnen); sie endet bei Wiederverheiratung für den Pflichtteil.</p>')
        teile.append(karte("Wer erhält was?", tabelle(["Erbe", "ohne Testament", "Pflichtteil", "laut Entwurf",
                                                       "ca. CHF"], zeilen)
                           + (hinweisliste(v.warnungen) if v.warnungen else "") + info)
                     .replace('<section class="karte"', '<section class="karte nicht-drucken"', 1))
    entwurf = vf.text(k, typ, wer)
    fb_bereich = fb.NACH_SCHLUESSEL.get(t_.fragebogen)
    vermerk = (f'<form method="post" action="verfuegungen/vermerken" class="inline"><input type="hidden" name="typ" '
               f'value="{typ}"><input type="hidden" name="wer" value="{escape(wer)}"><button class="zweit">Im '
               'Nachlass-Fragebogen als «in Arbeit» vermerken</button></form>') if fb_bereich else ""
    teile.append(f'<section class="karte entwurf"><h2>Entwurf: {escape(titel)}</h2>'
                 f'<p class="hinweis-text">{licht(am.GELB, "Form")} {escape(t_.form)}</p>'
                 f'<textarea id="entwurf-text" class="mittel nicht-drucken" readonly>{escape(entwurf)}</textarea>'
                 f'<pre class="nur-druck entwurf-druck">{escape(entwurf)}</pre>'
                 '<div class="zeile nicht-drucken"><button type="button" class="zweit" data-kopieren="entwurf-text">'
                 'Kopieren</button><button type="button" class="zweit" onclick="window.print()">Drucken</button>'
                 f'{vermerk}</div>'
                 '<p class="leise nicht-drucken">Platzhalter in [eckigen Klammern] beim Abschreiben ersetzen.</p></section>')
    teile.append(hinweis)
    return "".join(teile)


# ---------------------------------------------------------------- Steuern bezahlen

def steuerzahlung(k: dict, db, q: dict | None = None) -> str:
    """Steuern bezahlen: offene Beträge je Steuerjahr, Steuerkonto mit allen Positionen, Erfassen und Bearbeiten."""
    import steuerzahlung as sz
    q = q or {}
    heute = date.today()
    posten = sz.auswerten(k, db, heute)
    offen = [p for p in posten if p.offen > 0]
    naechste = min((p for p in offen if p.faellig >= heute), key=lambda p: p.faellig, default=None)
    ueber = [p for p in offen if p.faellig < heute]
    teile = ['<div class="kpis">' + "".join([
        kpi(chf(sz.offen_total(posten)), "offen insgesamt", "warn" if ueber else "",
            am.ROT if any(p.quelle != "definitiv" for p in ueber) else (am.GELB if offen else am.GRUEN)),
        kpi(f"{naechste.faellig:%d.%m.%Y}" if naechste else "–",
            f"nächste Fälligkeit ({naechste.name} {naechste.jahr}{' ' + naechste.person if naechste.person else ''})"
            if naechste else "nächste Fälligkeit"),
        kpi(chf(sum(p.monatlich for p in offen)), "pro Monat zurücklegen bis zur Fälligkeit"),
    ] + ([kpi(chf(sz.guthaben(posten)), "Guthaben auf dem Steuerkonto (verrechnet)", "gut", am.GRUEN)]
         if sz.guthaben(posten) else [])) + "</div>"]
    zeilen = []
    reihe = {pe: i for i, pe in enumerate(sz.personen(k))}
    for p in sorted(posten, key=lambda p: (p.faellig, p.art, reihe.get(p.person, 0))):
        if p.offen > 0 and p.faellig < heute:
            st_ = licht(am.ROT if p.quelle != "definitiv" else am.GELB, "überfällig")
        elif p.offen > 0:
            st_ = licht(am.GELB if (p.faellig - heute).days <= 45 else am.GRAU, "offen")
        else:
            st_ = licht(am.GRUEN, "bezahlt")
        bez_ = chf(p.bezahlt) + (f' <small class="leise">inkl. Guthaben {chf(p.guthaben_ein)}</small>'
                                 if p.guthaben_ein else "")
        if p.guthaben_aus:
            st_ = licht(am.GRUEN, "Guthaben")
        zeilen.append([str(p.jahr), escape(p.name) + (f'<br><small class="leise">{escape(p.person)}</small>' if p.person
                                                      else ""),
                       f"{chf(p.soll)} <small class=\"leise\">{escape(p.quelle)}</small>",
                       f"<span>{bez_}</span>", f"{st_} {chf(p.offen)}" + (f' <small class="gut">+{chf(p.guthaben_aus)} '
                                                                    'Guthaben</small>' if p.guthaben_aus else ""),
                       f"{p.faellig:%d.%m.%Y}" + (' <small class="leise">angenommen</small>' if p.faellig_angenommen else ""),
                       "<br>".join(escape(h) for h in p.hinweise)])
    fae_j, _ = sz.faellig(k, "kanton", heute.year)
    if fae_j < heute and any(not any(p.jahr == heute.year and p.art == "kanton" and p.person == pe for p in posten)
                             for pe in sz.personen(k)):
        zeilen.append(["", "", "", "", "", "", f'<span class="leise">Für {heute.year} sind noch keine Rechnung und keine '
                       f'Zahlung der Staatssteuer erfasst (fällig war sie am {fae_j:%d.%m.%Y}) – unten eintragen bzw. aus '
                       'den Buchungen übernehmen, dann rechnet die App Nachzahlung oder Rückerstattung.</span>'])
    teile.append(karte("Offene Steuern", tabelle(["Jahr", "Steuer", "Betrag", "bezahlt", "offen", "fällig", "Hinweis"],
                                                 zeilen, zahlen_ab=2, karten=True) if zeilen else
                       '<p class="leer">Noch nichts erfasst – Rechnung oder Zahlung unten eintragen.</p>'))
    teile.append(_steuerkonto(k, db, sz, posten, heute, str((q.get("b") or [""])[0])))
    c = sz.cfg(k)
    vg, vz = sz.zinsen(k, "kanton")
    fae, angenommen = sz.faellig(k, "kanton", heute.year)

    def wert(x):
        return "" if c.get(x) in (None, "") else escape(str(c.get(x)))
    raten = str(c.get("raten") or "einmal")
    _fuss = float((k.get("steuern") or {}).get("gemeindesteuerfuss") or 0)
    fuss_text = (f" (jetzt {_fuss:g} % → Gemeinde {sz.gemeinde_anteil(k) * 100:.0f} % des Totals)" if _fuss
                 else " (noch nicht erfasst)")
    teile.append(karte("Einstellungen zum Bezug", f"""
<form method="post" action="steuerzahlung/einstellungen"><div class="felder">
<label>Fälligkeit Staatssteuer (TT.MM.; jetzt {fae:%d.%m.}{" angenommen" if angenommen else ""})
<input name="faellig_kanton" value="{wert("faellig_kanton")}" placeholder="30.09."></label>
<label>Vergütungszins Vorauszahlung % (jetzt {vg:g})<input name="verguetungszins" inputmode="decimal" value="{wert("verguetungszins")}"></label>
<label>Verzugszins % (jetzt {vz:g})<input name="verzugszins" inputmode="decimal" value="{wert("verzugszins")}"></label>
<label>Im Liquiditätsplan<select name="raten"><option value="einmal"{" selected" if raten != "monatlich" else ""}>auf einmal bei Fälligkeit</option>
<option value="monatlich"{" selected" if raten == "monatlich" else ""}>in Monatsraten bis zur Fälligkeit</option></select></label>
<label class="entfernen"><input type="checkbox" name="gemeinde_separat" value="1"{" checked" if c.get("gemeinde_separat") else ""}>
Gemeinde stellt eine eigene Rechnung</label>
<p class="leise breit">Aufteilung über den Gemeindesteuerfuss unter <a href="einstellungen#f-steuern-gemeindesteuerfuss">Einstellungen → Steuern</a>{fuss_text}.</p>
<label>Fälligkeit Gemeindesteuer (TT.MM.)<input name="faellig_gemeinde" value="{wert("faellig_gemeinde")}"></label>
</div><div class="zeile"><button>Speichern</button></div></form>"""))
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in sz.QUELLEN)
    teile.append(karte("So funktioniert der Bezug", (
        '<ul class="hinweise"><li>Kanton: Die provisorische Rechnung kommt zu Beginn des Steuerjahres (BL: im Januar); '
        'fällig ist sie im Steuerjahr selbst (BL: 30. September). Danach läuft Verzugszins, vorher gibt es auf '
        'Vorauszahlungen Vergütungszins.</li><li>Bund: Die direkte Bundessteuer ist am 1. März des Folgejahres fällig '
        'und innert 30 Tagen zu zahlen; 2026 gibt es auf Vorauszahlungen keinen Vergütungszins (0 %).</li>'
        '<li>Mit der definitiven Rechnung (nach der Veranlagung) folgt die Schlussabrechnung: Nachzahlung oder '
        'Rückerstattung samt Zins.</li><li>Ohne Rechnung schätzt die App den Betrag aus <a href="steuern">Steuern '
        'heute</a>.</li></ul>' f'<p class="leise">Quellen:</p><ul class="hinweise">{links}</ul>')))
    return "".join(teile)


# ---------------------------------------------------------------- Liquidität

def liquiditaet(k: dict, db) -> str:
    """Liquiditätsplan: Kontostand Monat für Monat über die nächsten 12 Monate."""
    import liquiplan as lp
    p = lp.rechnen(k, db)
    t = p.tief
    status = am.ROT if t.ende < 0 else (am.GELB if p.reserve and t.ende < p.reserve else am.GRUEN)
    teile = ['<div class="kpis">' + "".join([
        kpi(chf(p.start), "auf den Bankkonten heute" + (f" (Saldi {date.fromisoformat(p.stand_vom):%d.%m.})"
                                                         if p.stand_vom else "")),
        kpi(chf(t.ende), f"Tiefpunkt im {t.name}", "schlecht" if t.ende < 0 else "", status),
        kpi(chf(p.monate[-1].ende), f"Ende {p.monate[-1].name}"),
        kpi(chf(p.zuruecklegen), "pro Monat für grosse Rechnungen zurücklegen"),
    ]) + "</div>"]
    serien = {"Bankkonten am Monatsende": [(m.name, round(m.ende)) for m in p.monate]}
    if p.reserve:
        serien["Notreserve"] = [(m.name, p.reserve) for m in p.monate]
    teile.append(karte("Kontostand in den nächsten 12 Monaten", dg.linie(serien, "Liquiditätsplan", sortieren=False)
                       + hinweisliste(p.hinweise)))
    zeilen = []
    for m in p.monate:
        gross = sorted((x for x in m.posten), key=lambda x: x.betrag)
        details = "".join(
            f'<span class="zeilen-posten"><a href="{x.seite}">{escape(x.name)}</a> {chf(x.betrag)}'
            + (' <small class="leise">geschätzt</small>' if x.geschaetzt else "") + "</span>" for x in gross)
        details = f"<span>{details}</span>" if details else ""
        zeilen.append([m.name, chf(m.einnahmen), chf(m.laufend + m.sparen), chf(m.einzeln), details or "–",
                       f'<b class="{"schlecht" if m.ende < 0 else ("warn" if p.reserve and m.ende < p.reserve else "")}">'
                       f'{chf(m.ende)}</b>'])
    kopf_ein = "Einnahmen" if p.quelle == "buchungen" else "Überschuss vor grossen Posten"
    teile.append(karte("Monat für Monat", tabelle(["Monat", kopf_ein, "laufend und Sparen", "einzeln",
                                                   "grosse Posten", "Stand Ende"], zeilen, zahlen_ab=1, karten=True)))
    rubriken: dict[str, float] = {}
    for m in p.monate:
        for x in m.posten:
            rubriken[x.rubrik] = rubriken.get(x.rubrik, 0.0) - x.betrag
    if rubriken:
        teile.append(karte("Grosse Posten in 12 Monaten", dg.balken_liste(sorted(rubriken.items(), key=lambda x: -x[1]))
                           + '<p class="leise">Steuern laut <a href="steuerzahlung">Steuern bezahlen</a>; Rechnungen, '
                             'die nicht monatlich kommen, aus den Buchungen erkannt (<a href="budget">Budget</a>); '
                             'Versicherungen ohne erkannte Buchung jährlich im Monat des Vertragsbeginns.</p>'))
    teile.append(karte("So rechnet der Plan", (
        f'<p>Start: Saldi der Bankkonten unter <a href="vermoegen">Vermögen</a>. '
        + ("Einnahmen, laufende Ausgaben und Sparen aus den importierten Buchungen – Einnahmen pro Kalendermonat, wenn "
           "12 Monate vorliegen (13. Monatslohn im richtigen Monat). Steuern und die grossen Posten sind aus dem "
           "Durchschnitt herausgenommen und erscheinen im Monat, in dem sie anfallen."
           if p.quelle == "buchungen" else
           "Ohne Buchungen: Sparpotenzial aus den Einstellungen als Überschuss pro Monat, die grossen Posten im Monat, "
           "in dem sie anfallen.")
        + ' Lebensziele erscheinen mit <code>monat</code> im richtigen Monat, sonst im Juli. Notreserve laut '
          '<a href="sparplan">Sparen &amp; Anlegen</a>.</p>')))
    return "".join(teile)


# ---------------------------------------------------------------- Simulationen

def simulationen(k: dict, db, q: dict | None = None) -> str:
    """Benannte Varianten des Plans verwalten und nebeneinander vergleichen."""
    import simulation as si
    q = q or {}
    sid = str((q.get("id") or [""])[0])
    sims = si.alle(db)
    bearbeiten = next((s for s in sims if str(s["id"]) == sid), None)
    teile = []
    if sims:
        erg = si.vergleich(k, db)
        basis = erg[0][1]
        zeilen = []
        for s, e in erg:
            if e.fehler:
                zeilen.append([escape(e.name), f'<span class="schlecht">{escape(e.fehler)}</span>', "", "", "", "", "", ""])
                continue

            def diff(x, ref, besser_hoeher=True):
                if s is None or round(x) == round(ref):
                    return ""
                d = x - ref
                gut = (d > 0) == besser_hoeher
                return f' <small class="{"gut" if gut else "schlecht"}">{"+" if d > 0 else "−"}{chf(abs(d))}</small>'
            aenderungen = "".join(f"<li>{escape(si.beschreiben(a))}</li>" for a in (s or {}).get("aenderungen", []))
            name = (f"<b>{escape(e.name)}</b>" + (f'<ul class="hinweise klein">{aenderungen}</ul>' if aenderungen else "")
                    + (f'<small class="leise">{escape(s["notiz"])}</small>' if s and s.get("notiz") else ""))
            if s is None:
                name = "<b>Heute</b><br><small class=\"leise\">aktuelle Einstellungen</small>"
                aktionen = ""
            else:
                aktionen = (f'<span class="aktionen"><a class="knopf zweit klein" href="simulationen?id={s["id"]}#bearbeiten">Bearbeiten</a>'
                            + "".join(f'<form method="post" action="simulationen/{a}" class="inline"{z}><input type="hidden" '
                                      f'name="id" value="{s["id"]}"><button class="zweit klein">{t}</button></form> '
                                      for a, t, z in (("kopieren", "Kopieren", ""),
                                                      ("uebernehmen", "Übernehmen",
                                                       ' onsubmit="return confirm(\'Änderungen dieser Simulation in '
                                                       'die Einstellungen übernehmen?\')"'),
                                                      ("loeschen", "Löschen",
                                                       ' onsubmit="return confirm(\'Simulation löschen?\')"'))) + "</span>")
            reicht = "bis Endalter" if e.reicht_bis is None else str(e.reicht_bis)
            zeilen.append([name, escape(e.pension),
                           chf(e.luecke) + diff(e.luecke, basis.luecke, False),
                           chf(e.vermoegen_pension) + diff(e.vermoegen_pension, basis.vermoegen_pension),
                           f"{e.erfolg:.0f} %" + ("" if s is None or e.erfolg == basis.erfolg else
                                                  f' <small class="{"gut" if e.erfolg > basis.erfolg else "schlecht"}">'
                                                  f'{e.erfolg - basis.erfolg:+.0f}</small>'),
                           reicht, chf(e.einkauf), aktionen])
        teile.append(karte("Vergleich", tabelle(
            ["Variante", "Pensionierung", "Lücke pro Jahr", "Vermögen bei Pension", "Erfolg", "Geld reicht",
             "PK-Einkäufe", ""], zeilen, zahlen_ab=2, karten=True)
            + dg.linie({e.name: [(j, round(v)) for j, v in e.verlauf] for _, e in erg if e.verlauf and not e.fehler},
                       "Freies Vermögen (mittlerer Verlauf)")
            + '<p class="leise">Lücke: Bedarf minus Renten und Kapitalverzehr pro Jahr in heutigen Franken. Erfolg: Anteil '
              'der simulierten Börsenverläufe, in denen das Geld bis zum Endalter reicht. Vermögen und Verlauf: freies '
              'Vermögen im mittleren Verlauf. Farbig: besser bzw. schlechter als heute. Alle Simulationen rechnen auf den '
              'aktuellen Einstellungen – «Übernehmen» schreibt die Änderungen dorthin (der PK-Einkaufsplan wird dabei '
              'ersetzt, nicht ergänzt).</p>'))
    # Formular
    werte: dict[tuple[str | None, str], object] = {}
    if bearbeiten:
        for a in bearbeiten["aenderungen"]:
            if a["schluessel"] == "ziele":
                werte.setdefault((None, "ziele"), []).append(a["wert"])
            else:
                werte[(a.get("person"), a["schluessel"])] = a["wert"]

    def feld(person, i, schl, name, typ, grenzen):
        heute_ = si.heute_wert(k, schl, person)
        w = werte.get((person, schl))
        fname = f"{'p' + str(i) if person else 'h'}:{schl}"
        if typ == "wahl":
            opts = '<option value="">unverändert</option>' + "".join(
                f'<option value="{o}"{" selected" if w == o else ""}>{o}</option>' for o in grenzen)
            return f'<label>{escape(name)} <small class="leise">heute {escape(str(heute_))}</small><select name="{fname}">{opts}</select></label>'
        if typ == "einkauf":
            v = si.einkauf_text(w) if w is not None else ""
            ph = si.einkauf_text(heute_)
        elif typ == "ziel":
            liste = werte.get((None, "ziele")) or []
            v = "\n".join(f"{z['name']}; {z['jahr']}; {int(z['betrag'])}" for z in liste)
            return (f'<label class="breit">{escape(name)} <small class="leise">eines pro Zeile</small>'
                    f'<textarea name="{fname}" rows="2" style="min-height:0;height:4.5em" placeholder="Weltreise; 2032; 40000">{escape(v)}</textarea></label>')
        else:
            v = "" if w is None else f"{w:g}" if isinstance(w, (int, float)) else str(w)
            ph = "" if heute_ in (None, "") else f"{float(heute_):g}" if isinstance(heute_, (int, float)) else str(heute_)
        breit = ' class="breit"' if typ == "einkauf" else ""
        return (f'<label{breit}>{escape(name)}<input name="{fname}" value="{escape(v)}" placeholder="{escape(ph)}"'
                f'{"" if typ == "einkauf" else " inputmode=decimal"}></label>')
    bloecke = []
    for i, p in enumerate(k["personen"]):
        bloecke.append(f'<fieldset><legend>{escape(p["name"])}</legend><div class="felder">'
                       + "".join(feld(p["name"], i, *d) for d in si.PERSON) + "</div></fieldset>")
    bloecke.append('<fieldset><legend>Haushalt und Annahmen</legend><div class="felder">'
                   + "".join(feld(None, 0, *d) for d in si.HAUSHALT) + "</div></fieldset>")
    titel = f"Simulation «{bearbeiten['name']}» bearbeiten" if bearbeiten else "Neue Simulation"
    form = (f'<form method="post" action="simulationen/speichern" data-status="Simulation wird gerechnet …">'
            + (f'<input type="hidden" name="id" value="{bearbeiten["id"]}">' if bearbeiten else "")
            + f'''<div class="felder"><label>Name<input name="name" required value="{escape(bearbeiten["name"] if bearbeiten else "")}"
placeholder="z. B. Pension mit 62"></label><label class="breit">Notiz<input name="notiz" value="{escape(bearbeiten["notiz"] if bearbeiten else "")}"></label></div>'''
            + "".join(bloecke)
            + '<p class="leise">Nur ausfüllen, was sich gegenüber heute ändert – leere Felder bleiben wie in den '
              'Einstellungen (grau: heutiger Wert). Pensum und Lohn gelten ab sofort bis zur Pensionierung.</p>'
            + '<div class="zeile"><button>Simulation speichern</button>'
            + (' <a class="knopf zweit" href="simulationen">Abbrechen</a>' if bearbeiten else "") + "</div></form>")
    teile.append(f'<div id="bearbeiten">{karte(titel, form)}</div>')
    if not sims:
        teile.insert(0, karte("Simulationen", '<p>Mit Simulationen probierst du Varianten aus, ohne die Einstellungen zu '
                                              'ändern – z. B. «Pension mit 62», «Pensum 80 %», «PK-Einkäufe 2027–2030» oder '
                                              '«mehr Risiko». Die App rechnet jede Variante mit Pensionslücke, Vermögen, '
                                              'Erfolgsquote und Steuern und stellt sie neben die heutige Planung. Die '
                                              'Rechner unter <a href="szenarien">Szenarien</a> (PK-Einkauf) können ihr '
                                              'Ergebnis direkt als Simulation speichern.</p>'))
    return "".join(teile)


# ---------------------------------------------------------------- PK-Einkauf: Varianten

def pk_varianten_karte(k: dict, db) -> str:
    """PK-Einkauf: Varianten pro Person nebeneinander – Steuern, Kapitalbezug, Zins und Invaliditätsdeckung."""
    import pk_einkauf as pe
    try:
        vergleiche = pe.alle(k, db)
    except Exception as e:  # noqa: BLE001
        import logging
        logging.getLogger("finanz").warning("PK-Varianten: %s", e)
        return ""
    if not vergleiche:
        return ""
    teile = []
    for v in vergleiche:
        zeilen = []
        for x in v.varianten:
            marken = []
            if x.schluessel == v.beste_steuern and x.einkauf:
                marken.append('<span class="chip gut">steuerlich optimal</span>')
            if x.schluessel == v.beste_total:
                marken.append('<span class="chip">bestes Total</span>')
            aktionen = ""
            if x.einkauf and x.schluessel != "geplant":
                aktionen = '<span class="aktionen">' + "".join(
                    f'<form method="post" action="szenarien/einkauf_variante" class="inline"{z}><input type="hidden" '
                    f'name="person" value="{escape(v.person)}"><input type="hidden" name="variante" value="{x.schluessel}">'
                    f'<input type="hidden" name="aktion" value="{a}"><button class="zweit klein">{t}</button></form>'
                    for a, t, z in (("simulation", "Als Simulation", ""),
                                    ("uebernehmen", "Übernehmen",
                                     ' onsubmit="return confirm(\'Geplante Einkäufe durch diese Variante ersetzen?\')"'))) + "</span>"
            zeilen.append([f"<b>{escape(x.name)}</b> " + " ".join(marken), x.jahre, chf(x.einkauf),
                           f"<span>{chf(x.steuern)}" + (f' <small class="leise">{x.satz:.0f} %</small>' if x.einkauf else "")
                           + "</span>",
                           chf(-x.kapitalsteuer) if x.kapitalsteuer else "–", chf(x.zins), f"<b>{chf(x.netto)}</b>",
                           chf(x.iv_mehr) if x.iv_mehr else "–", chf(x.iv_praemie) if x.iv_praemie else "–",
                           f"<b>{chf(x.total)}</b>", aktionen])
        iv = v.iv
        basis_opts = "".join(f'<option value="{s}"{" selected" if iv.basis == s else ""}>{escape(t)}</option>'
                             for s, t in pe.IV_BASIS.items())
        p = next(x for x in k["personen"] if x["name"] == v.person)
        r = p.get("risiko") or {}
        lage = (f'<p>Invalidität heute: CHF {chf(iv.heute)} pro Jahr (AHV, PK, extern) – Ziel {chf(iv.ziel)} '
                f'({float(r.get("iv_ziel_prozent") or pe.IV_ZIEL):g} % des Lohns). Externe IV-Rente CHF {chf(iv.extern)}'
                + (f', Prämie CHF {chf(iv.praemie)} pro Jahr ({escape(iv.praemie_quelle)}) bis {iv.bis}' if iv.praemie else "")
                + ".</p>")
        einst = f"""<details><summary>Invalidität: Reglement und Police von {escape(v.person)}</summary>
<form method="post" action="szenarien/iv_einstellungen"><input type="hidden" name="person" value="{escape(v.person)}">
<div class="felder"><label class="breit">Invalidenrente der PK wird gerechnet<select name="iv_basis">{basis_opts}</select></label>
<label>Ziel IV-Deckung % des Lohns<input name="iv_ziel_prozent" inputmode="decimal" value="{escape(str(r.get("iv_ziel_prozent") or ""))}" placeholder="{pe.IV_ZIEL:g}"></label>
<label>Prämie externe IV-Versicherung/Jahr (leer = aus Policen)<input name="iv_praemie_extern" inputmode="decimal" value="{escape(str(r.get("iv_praemie_extern") or ""))}"></label>
</div><div class="zeile"><button>Speichern</button></div></form>
<p class="leise">Steht im Reglement «Invalidenrente in % des versicherten Lohnes», ändert ein Einkauf nichts. Rechnet die
Kasse die Rente aus dem projizierten Altersguthaben (wie das BVG-Minimum), steigt sie um rund Einkauf × Umwandlungssatz.</p></details>"""
        balken = dg.balken_liste([(x.name, max(0, x.total)) for x in v.varianten if x.einkauf])
        teile.append(f"<h3>{escape(v.person)} – Potenzial CHF {chf(v.potenzial)}, Pensionierung {v.pension}</h3>"
                     + tabelle(["Variante", "Jahre", "Einkauf", "Steuern gespart", "Steuer beim Bezug", "Zins PK vs. sicher",
                                "Netto", "IV-Rente +", "IV-Prämie gespart", "Total", ""], zeilen, zahlen_ab=2, responsiv=False)
                     + balken + lage + hinweisliste(v.hinweise) + einst)
    return '<div id="varianten">' + karte("PK-Einkauf: Varianten im Vergleich", "".join(teile) + (
        '<p class="leise">Steuern gespart: Einkommenssteuer mit dem heutigen Einkommen pro Jahr (Progression – verteilt '
        'spart mehr). Steuer beim Bezug: zusätzliche Kapitalbezugssteuer auf dem eingekauften Betrag samt Zins. Zins PK vs. sicher: '
        'was die PK-Verzinsung bis zur Pensionierung mehr (oder weniger) bringt als eine sichere Anlage zum Zins aus dem '
        'Anlage-Check. Netto = Steuern + Zins − Steuer beim Bezug. IV-Prämie gespart: Prämien der '
        'externen IV-Versicherung, die wegen der höheren PK-Rente gekürzt werden könnten (nur der Teil, den der Einkauf '
        'zusätzlich möglich macht). Total = Netto + IV-Prämie. Nicht eingerechnet: höhere Rendite, die das Geld in Aktien '
        'brächte, und dass es bis zur Pensionierung gebunden ist (Vorbezug Wohneigentum 3 Jahre gesperrt).</p>')) + "</div>"


def ux_karte(k: dict, db) -> str:
    """UX-Score: Befragung (UEQ-S), Verhalten und technische Usability, mit Verlauf, Hinweisen und Kurzbefragung."""
    import ux
    ux.sichern(db)
    e = ux.berechnen(k, db)
    v = e.verhalten

    def farbe(x):
        return am.GRAU if x is None else am.GRUEN if x >= 80 else am.GELB if x >= 60 else am.ROT

    def wert(x):
        return "–" if x is None else f"{x}/100"
    kpis = '<div class="kpis">' + "".join([
        kpi(wert(e.score), "UX-Score", "", farbe(e.score)),
        kpi(wert(e.teile["befragung"]), "Befragung (40 %)" + (" – fällig" if e.umfrage_faellig else ""), "",
            farbe(e.teile["befragung"])),
        kpi(wert(e.teile["verhalten"]), "Verhalten (40 %)", "", farbe(e.teile["verhalten"])),
        kpi(wert(e.usability), "Usability (20 %)", "", farbe(e.usability)),
    ]) + "</div>"
    zeilen = []
    for n, x in v.teile.items():
        zeilen.append([escape(n), f"{round(x * 100)}"])
    if e.befragung:
        b = e.befragung
        zeilen += [["Bedienung (UEQ pragmatisch, −3 bis +3)", f"{b.pragmatisch:+.1f} {ux.bewertung_ueq(b.pragmatisch)}"],
                   ["Erleben (UEQ hedonisch, −3 bis +3)", f"{b.hedonisch:+.1f} {ux.bewertung_ueq(b.hedonisch)}"],
                   ["Vertrauen in die Zahlen (1–5)", str(b.vertrauen)], ["Hilft bei Entscheiden (1–5)", str(b.nutzen)]]
    details = tabelle(["Teil", "Wert"], zeilen, zahlen_ab=1) if zeilen else ""
    fakten = (f'<p class="leise">Aufgezeichnet seit {v.tage} Tag(en) (Fenster {ux.FENSTER} Tage): Nutzung in '
              f'{v.wochen_aktiv} von {v.wochen} Wochen, {v.seiten_genutzt} von {v.seiten_total} Seiten geöffnet, '
              f'{v.formulare} Formulare ({v.eingabefehler} mit Eingabefehler)'
              + (f", Saldi {v.saldi_tage} Tage alt" if v.saldi_tage is not None else "")
              + (f", {v.erinnerungen_ueberfaellig} Erinnerungen über 30 Tage offen" if v.erinnerungen_ueberfaellig else "")
              + ".</p>")
    hinw = hinweisliste([f"{t} – {d}" for t, d, _ in e.hinweise]) if e.hinweise else ""
    verlauf = ux.verlauf(db)
    diagramm = dg.linie({"UX-Score": [(d[2:], s) for d, s, _ in verlauf]}, "UX-Score") if len(verlauf) >= 2 else ""
    paare = "".join(
        f'<div class="ueq" role="radiogroup" aria-label="{escape(neg)} oder {escape(pos)}"><span>{escape(neg)}</span>'
        + "".join(f'<label title="{w:+d}"><input type="radio" name="u{i}" value="{w}" required><i>{w:+d}</i></label>'
                  for w in range(-3, 4)) + f"<span>{escape(pos)}</span></div>"
        for i, (neg, pos, _) in enumerate(ux.UEQ_S))
    eigene = "".join(
        f'<p class="ueq-frage">{escape(text)}</p><div class="ueq ueq5" role="radiogroup" aria-label="{escape(text)}">'
        '<span>trifft nicht zu</span>'
        + "".join(f'<label><input type="radio" name="{s}" value="{w}" required><i>{w}</i></label>' for w in range(1, 6))
        + "<span>trifft zu</span></div>" for s, text in ux.EIGENE)
    form = (f'<details{" open" if e.umfrage_faellig else ""}><summary>Kurzbefragung'
            + (" – jetzt fällig" if e.umfrage_faellig else f" – zuletzt {e.befragung.datum}" if e.befragung else "")
            + '</summary><form method="post" action="vorschlaege/ux_umfrage"><p class="leise">Wie erlebst du die App? '
              'Spontan pro Zeile ankreuzen – es gibt kein richtig oder falsch.</p>' + paare + eigene
            + '<label class="breit">Was fehlt oder stört? (freiwillig)<input name="notiz"></label>'
              '<div class="zeile"><button>Absenden</button></div></form></details>')
    links = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>' for t, u in ux.QUELLEN)
    erkl = ('<details><summary>UX und Usability – der Unterschied</summary><p>Usability: Kann man die App gut '
            'bedienen? Der Usability-Score prüft das automatisch an jeder Seite. UX: Wie wird die App als Ganzes erlebt '
            '– bringt sie etwas, vertraut man ihr, bleiben die Daten gepflegt? Dafür zählen die Kurzbefragung (UEQ-S) '
            'und das Verhalten der letzten 90 Tage. Aufgezeichnet werden nur Seitennamen und ob ein Formular einen '
            'Eingabefehler hatte, nur in der eigenen Datenbank; ausschalten mit <code>ux.aufzeichnen: false</code>.</p>'
            f'<ul class="hinweise">{links}</ul></details>')
    return f'<div id="ux">{karte("UX", kpis + hinw + details + fakten + diagramm + form + erkl)}</div>'


# ---------------------------------------------------------------- Datenqualität und Annahmen

def datenqualitaet(k: dict, db) -> str:
    """Woher jeder Wert kommt, ob er bestätigt ist, wo er auffällt – und wo sich zwei Stellen widersprechen."""
    import herkunft
    import konsistenz as ko
    import pruefung
    infos = herkunft.alle(db, k)
    befunde = ko.pruefen(k, db)
    felder = alle_felder(k)
    zeilen, zaehler = [], {s: 0 for s in HERKUNFT_STATUS}
    reihen = []
    for pfad, titel in felder:
        i = infos.get(pfad)
        if i is None:
            continue
        p_st, grund = pruefung.pruefen(k, pfad)
        zaehler[i.status] = zaehler.get(i.status, 0) + 1
        rang = {"beispiel": 0, "pruefen": 1, "veraltet": 2, "unbekannt": 3, "standard": 5, "ok": 6}.get(i.status, 4)
        if p_st in (am.ROT, am.GELB):
            rang = min(rang, 1 if p_st == am.ROT else 3)
        reihen.append((rang, pfad, titel, i, p_st, grund))
    gruppen_: dict[str, list] = {"zuerst": [], "unbekannt": [], "rest": []}
    for rang, pfad, titel, i, p_st, grund in sorted(reihen, key=lambda x: (x[0], x[1])):
        st_, farbe = HERKUNFT_STATUS.get(i.status, ("", am.GRAU))
        wert = i.wert if not isinstance(i.wert, (int, float)) or isinstance(i.wert, bool) else (
            chf(i.wert) if abs(i.wert) >= 100 else f"{i.wert:g}")
        haken = ("" if i.status in ("ok", "standard") else
                 f'<label class="entfernen"><input type="checkbox" name="b:{escape(pfad)}" value="1"> bestätigen</label>')
        zeile = [f'<a href="einstellungen#f-{pfad.replace(".", "-")}">{escape(_gruppe_name(k, pfad) + titel)}</a>',
                 escape(str(wert if wert not in (None, "") else "–")), f"{licht(farbe)} {escape(st_)}",
                 escape(i.text if i.text != st_ else ""),
                 (licht(p_st) + " " + escape(grund)) if p_st in (am.ROT, am.GELB) else "", haken]
        if rang <= 3 and i.status != "unbekannt" or p_st in (am.ROT, am.GELB):
            gruppen_["zuerst"].append(zeile)
        elif i.status == "unbekannt":
            gruppen_["unbekannt"].append(zeile)
        else:
            gruppen_["rest"].append(zeile)
    kopf = ["Wert", "aktuell", "Status", "Herkunft", "Prüfung", ""]
    pruefen_n = zaehler.get("pruefen", 0) + zaehler.get("veraltet", 0) + zaehler.get("unbekannt", 0)
    kpis = '<div class="kpis">' + "".join([
        kpi(str(len(befunde)), "Widersprüche", "schlecht" if befunde else "gut", am.ROT if befunde else am.GRUEN),
        kpi(str(zaehler.get("beispiel", 0)), "Beispielwerte der Vorlage", "schlecht" if zaehler.get("beispiel") else "",
            am.ROT if zaehler.get("beispiel") else am.GRUEN),
        kpi(str(pruefen_n), "zu prüfen (Dokument, automatisch, alt, unbekannt)", "", am.GELB if pruefen_n else am.GRUEN),
        kpi(str(zaehler.get("ok", 0)), "von Hand bzw. bestätigt", "gut", am.GRUEN),
    ]) + "</div>"
    teile = [kpis]
    if befunde:
        bz = [[escape(b.thema), escape(b.a), escape(b.b), escape(b.erklaerung) + f' <a href="{b.seite}">öffnen</a>']
              for b in befunde]
        teile.append(karte("Widersprüche", tabelle(["Was", "Hier", "Dort", "Was tun"], bz, zahlen_ab=9, karten=True)))
    if zaehler.get("beispiel"):
        teile.append(karte("Beispielwerte", '<p class="schlecht">Einige Werte stammen noch aus der Vorlage der App und '
                                            'gehören nicht zu euch. Alle Rechnungen, die sie brauchen, sind deshalb '
                                            'falsch – zuerst diese Werte eintragen (oben in der Liste, rot).</p>'))
    zuerst = (tabelle(kopf, gruppen_["zuerst"], zahlen_ab=9, karten=True) if gruppen_["zuerst"]
              else '<p class="gut">Nichts Auffälliges – alle Beispielwerte ersetzt, alle Dokumentwerte bestätigt.</p>')
    unbekannt = (f'<details><summary>Herkunft unbekannt: {len(gruppen_["unbekannt"])} Werte aus der Zeit vor der '
                 'Aufzeichnung</summary>' + tabelle(kopf, gruppen_["unbekannt"], zahlen_ab=9, karten=True, filter=True)
                 + "</details>" if gruppen_["unbekannt"] else "")
    rest = (f'<details><summary>Geprüft bzw. Standardwerte: {len(gruppen_["rest"])} Werte</summary>'
            + tabelle(kopf, gruppen_["rest"], zahlen_ab=9, karten=True, filter=True) + "</details>"
            if gruppen_["rest"] else "")
    teile.append(karte("Zuerst prüfen", f"""<form method="post" action="datenqualitaet/bestaetigen">{zuerst}{unbekannt}{rest}
<div class="zeile"><button>Ausgewählte bestätigen</button>
<button class="zweit" name="alle" value="1" onclick="return confirm('Alle Werte ohne Auffälligkeit (auch die mit unbekannter Herkunft) als geprüft markieren?')">Alle unauffälligen bestätigen</button></div>
<p class="leise">Herkunft: «von Hand» = im Formular eingetragen; ein Dokument, ein automatischer Abgleich oder ein Import
werden mit Namen genannt; «unbekannt» = vor der Aufzeichnung (ab Version 0.55) gesetzt. Bestätigen heisst: «Ich habe den
Wert geprüft, er stimmt.» Werte, die sich jedes Jahr ändern (Lohn, PK, 3a, Steuern), gelten nach 15 Monaten als
«veraltet?». Ändern über den Link – die Einstellungen öffnen sich beim Feld.</p></form>"""))
    return "".join(teile)


ANNAHMEN = [
    # (Pfad, Bezeichnung, Standard, Begründung, wirkt auf)
    ("annahmen.teuerung", "Teuerung % pro Jahr", 1.0, "Langfristige Erwartung der SNB rund 1 %; rechnet nominale "
     "Prognosen (PK, 3a) in heutige Franken um", "Pensionslücke, Finanzplan, Kaufkraft der PK-Renten"),
    ("annahmen.lohnentwicklung", "Reale Lohnentwicklung % pro Jahr", 0.0, "vorsichtig: keine reale Lohnerhöhung",
     "PK-Guthaben und AHV-Einkommen bis zur Pensionierung"),
    ("anlage.risiko", "Anlagerisiko (tief, mittel, hoch)", "mittel", "Rendite nominal: tief 2,0 %, mittel 3,5 %, hoch "
     "5,0 % pro Jahr bei 25/50/75 % Aktien; Schwankung Aktien 16 %, sichere Anlagen 4 % pro Jahr",
     "Finanzplan (Monte Carlo), Anlage-Check, Kindersparen"),
    ("anlage.zins_konto", "Zins Sparkonto %", 0.3, "typischer Zins Privat-/Sparkonto 2026", "Liquidität, Steuern bezahlen"),
    ("anlage.zins_sicher", "Zins sichere Anlage %", 1.0, "Festgeld, Kassenobligation, Geldmarkt",
     "PK-Einkauf (Zinsvorteil), Anlage-Check"),
    ("haushalt.bedarf_ruhestand", "Bedarf im Ruhestand pro Jahr", None, "eigene Schätzung (heutige Franken, netto)",
     "Pensionslücke, Finanzplan, Notreserve"),
    ("haushalt.entnahme_jahre", "Kapitalverzehr über Jahre", 25, "bis rund 90 bei Pensionierung mit 65",
     "Pensionslücke (Kapitalverzehr pro Jahr)"),
    ("haushalt.entnahme_rendite", "Rendite im Ruhestand %", 2.0, "vorsichtig, gemischtes Portfolio",
     "Pensionslücke (Kapitalverzehr)"),
    ("finanzplan.bis_alter", "Finanzplan bis Alter", 95, "Lebenserwartung mit Reserve", "Finanzplan (Erfolgsquote)"),
]


def annahmen(k: dict, db) -> str:
    """Alle Annahmen an einem Ort – mit Standard, Begründung und Wirkung; ändern direkt hier."""
    import konfig
    import pruefung
    vorlage = konfig.vorlage()
    zeilen = []
    for pfad, titel, std, grund, wirkung in ANNAHMEN:
        w = pruefung._lesen(k, pfad)
        if std is None:
            std = pruefung._lesen(vorlage, pfad)
        abw = w not in (None, "") and str(w) != str(std) and std is not None
        wert = "" if w is None else (f"{w:g}" if isinstance(w, float) else str(w))
        zeilen.append([escape(titel), f'<input name="{pfad}" value="{escape(wert)}" placeholder="{escape(str(std))}" '
                                      f'aria-label="{escape(titel)}" '
                                      f'style="max-width:9em">' + (' <small class="warn">eigener Wert</small>' if abw else ""),
                       escape(str(std if not isinstance(std, float) else f"{std:g}")), escape(grund), escape(wirkung)])
    for i, p in enumerate(k["personen"]):
        for feld, titel, grund in (("pk.zins", "PK-Zins %", "laut Vorsorgeausweis; BVG-Mindestzins 1,25 % (2026)"),
                                   ("pk.umwandlungssatz", "PK-Umwandlungssatz %", "laut Vorsorgeausweis; BVG 6,8 %")):
            w = pruefung._lesen(p, feld)
            zeilen.append([escape(f"{p['name']}: {titel}"),
                           f'<input name="personen.{i}.{feld}" value="{escape("" if w is None else f"{float(w):g}")}" '
                           f'aria-label="{escape(titel)}" style="max-width:9em">', "–", escape(grund),
                           "PK-Prognose, Pensionslücke, PK-Einkauf"])
    kz = k["kennzahlen"]
    fix = [("AHV-Maximalrente pro Monat", chf(kz["ahv_max"])), ("AHV-Plafond Ehepaar", f'{kz["ahv_plafond_ehepaar"]} %'),
           ("BVG-Mindestzins", f'{kz["bvg_mindestzins"]:g} %'), ("BVG-Umwandlungssatz", f'{kz["bvg_umwandlungssatz"]:g} %'),
           ("3a-Maximum mit PK", chf(kz["saeule3a_max"])), ("Koordinationsabzug BVG", chf(kz["bvg_koordinationsabzug"]))]
    return (karte("Annahmen", f"""<form method="post" action="annahmen/speichern">
{tabelle(["Annahme", "Wert", "Standard", "Begründung", "wirkt auf"], zeilen, zahlen_ab=9, karten=True)}
<div class="zeile"><button>Speichern</button></div></form>
<p class="leise">Diese Werte stecken in den Prognosen. Sie sind Schätzungen, keine Fakten: Wer sie ändert, sieht sofort,
wie empfindlich ein Ergebnis darauf reagiert – zum Vergleich ohne Risiko eignen sich die
<a href="simulationen">Simulationen</a>.</p>""")
            + karte(f"Gesetzliche Werte {kz.get('jahr', '')}", tabelle(["Wert", ""], [[escape(a), escape(b)] for a, b in fix],
                                                                      zahlen_ab=1)
                    + '<p class="leise">Stand laut BSV bzw. ESTV; die App führt sie mit jeder Version nach.</p>'))


def _steuerkonto(k: dict, db, sz, posten: list, heute: date, bearbeiten: str) -> str:
    """Steuerkonto pro Steuerjahr und Steuer wie im Kontoauszug, darunter Erfassen bzw. Bearbeiten einer Position."""
    re_ = sz.rechnungen(k, db)
    buchungen = sz.zahlungen(db)
    pers_liste = sz.personen(k)
    mehrere = pers_liste != [""]
    konten: dict[tuple[str, int, str], list] = {}
    for (j, a, t, pe), r in re_.items():
        roh_p = r.get("roh", pe)
        konten.setdefault((pe, j, a), []).append(("r", f"r{j}-{a}-{t}" + (f"-{roh_p}" if roh_p else ""),
                                                  r.get("faellig") or "", t, -float(r["betrag"]), r))
    for z in buchungen:
        typ = z.get("typ") or "zahlung"
        b = abs(float(z["betrag"]))
        pe = sz.person_von(k, z.get("person"))
        konten.setdefault((pe, z["jahr"], z["art"]), []).append(("z", f"z{z['id']}", z["datum"], typ,
                                                                 sz.WIRKUNG.get(typ, 1) * b, z))
        if typ == "umbuchung" and z.get("gegenjahr"):
            konten.setdefault((pe, int(z["gegenjahr"]), z["art"]), []).append(("z", f"z{z['id']}", z["datum"],
                                                                               "umbuchung_aus", b, z))
    offen_jahre = {(p.person, p.jahr, p.art) for p in posten if p.offen > 0.5}
    bloecke = []
    reihe = {p: i for i, p in enumerate(pers_liste)}
    for (pe, j, a) in sorted(konten, key=lambda x: (reihe.get(x[0], 99), -x[1], x[2])):
        if mehrere and (not bloecke or bloecke[-1][0] != pe):
            bloecke.append((pe, f'<h3 class="person-titel">{escape(pe)}</h3>'))
        # Rechnungen zuerst (Belastung des Steuerjahres), danach die Buchungen nach Valuta
        eintraege = sorted(konten[(pe, j, a)], key=lambda e: (e[0] != "r", e[3] == "definitiv", e[2] or f"{j}-01-01"))
        defi = any(e[3] == "definitiv" for e in eintraege)
        saldo, zeilen = 0.0, []
        for quelle, schl, datum, typ, wirkung, roh in eintraege:
            ersetzt = typ == "provisorisch" and defi
            if not ersetzt:
                saldo += wirkung
            text = sz.POSITIONEN.get(typ, typ)
            if typ == "umbuchung":
                text += f" {roh.get('gegenjahr')}"
            elif typ == "umbuchung_aus":
                text += f" {roh['jahr']}"
            if quelle == "r" and roh.get("quelle") == "Dokument":
                aktion = '<a href="steuern#dokumente">aus Dokument</a>'
            else:
                loeschen = (f'<form method="post" action="steuerzahlung/position_loeschen" class="inline" onsubmit="return '
                            f'confirm(\'Position löschen?\')"><input type="hidden" name="b" value="{schl}">'
                            f'<button class="zweit klein">Löschen</button></form>')
                aktion = (f'<span class="aktionen"><a class="knopf zweit klein" href="steuerzahlung?b={schl}#erfassen">'
                          f'Bearbeiten</a>{loeschen}</span>')
            notiz = escape((roh.get("notiz") or "") if quelle == "z" else "")
            zeilen.append([f"{date.fromisoformat(datum[:10]):%d.%m.%Y}" if datum else "–",
                           escape(text) + (' <small class="leise">ersetzt durch definitiv</small>' if ersetzt else "")
                           + (f'<br><small class="leise">{notiz}</small>' if notiz else ""),
                           f'<span class="{"gut" if wirkung > 0 else ""}">{"+" if wirkung > 0 else "−"}{chf(abs(wirkung))}</span>',
                           "<span>" + chf(saldo) + (" <small class=\"gut\">zu deinen Gunsten</small>" if saldo > 0.5 else
                                                    " <small>offen</small>" if saldo < -0.5 else "") + "</span>", aktion])
        titel = f"{j} · {escape(sz.bezeichnung(k, a))}: " + (f"offen CHF {chf(-saldo)}" if saldo < -0.5 else
                                                           f"Guthaben CHF {chf(saldo)}" if saldo > 0.5 else "ausgeglichen")
        auf = " open" if (pe, j, a) in offen_jahre or j >= heute.year else ""
        bloecke.append((pe, f'<details{auf}><summary>{titel}</summary>'
                        + tabelle(["Datum", "Position", "Betrag", "Saldo", ""], zeilen, zahlen_ab=2, karten=True)
                        + "</details>"))
    bloecke = [b_ for _, b_ in bloecke]
    # Formular: neu oder bearbeiten
    vor: dict = {}
    if bearbeiten.startswith("z") and bearbeiten[1:].isdigit():
        z = sz.einer(db, int(bearbeiten[1:]))
        if z:
            vor = {"jahr": z["jahr"], "art": z["art"], "position": z.get("typ") or "zahlung", "betrag": abs(z["betrag"]),
                   "datum": z["datum"], "gegenjahr": z.get("gegenjahr") or "", "notiz": z.get("notiz") or "",
                   "person": sz.person_von(k, z.get("person"))}
    elif bearbeiten.startswith("r"):
        try:
            j_, a_, t_, *p_ = bearbeiten[1:].split("-", 3)
            pe_ = sz.person_von(k, p_[0] if p_ else "")
            r = re_.get((int(j_), a_, t_, pe_))
            if r:
                vor = {"jahr": int(j_), "art": a_, "position": t_, "betrag": r["betrag"], "datum": r.get("faellig") or "",
                       "gegenjahr": "", "notiz": "", "person": pe_}
        except ValueError:
            pass
    jahr_std = heute.year if heute.month >= 2 else heute.year - 1
    arten = "".join(f'<option value="{a}"{" selected" if vor.get("art") == a else ""}>{escape(sz.bezeichnung(k, a))}</option>'
                    for a in sz.arten(k))
    positionen = "".join(f'<option value="{p_}"{" selected" if vor.get("position", "zahlung") == p_ else ""}>{escape(t_)}</option>'
                         for p_, t_ in sz.POSITIONEN.items())

    def w(x, std=""):
        v = vor.get(x, std)
        return escape(f"{v:g}" if isinstance(v, float) else str(v))
    person_feld = ("<label>Person (eigenes Steuerkonto)<select name=\"person\">" + "".join(
        f'<option{" selected" if vor.get("person") == pe else ""}>{escape(pe)}</option>' for pe in pers_liste)
        + "</select></label>") if mehrere else ""
    form = f"""<form method="post" action="steuerzahlung/position">{f'<input type="hidden" name="b" value="{escape(bearbeiten)}">' if vor else ""}
<div class="felder">{person_feld}
<label>Steuerjahr<input name="jahr" inputmode="numeric" value="{w("jahr", jahr_std)}" required></label>
<label>Steuer<select name="art">{arten}</select></label>
<label>Position<select name="position">{positionen}</select></label>
<label>Betrag (CHF)<input name="betrag" inputmode="decimal" value="{w("betrag")}" required></label>
<label>Datum (Valuta; bei Rechnungen: fällig am, leer = Standard)<input name="datum" type="date" value="{w("datum", heute.isoformat() if not vor else "")}"></label>
<label>anderes Steuerjahr (nur Umbuchung)<input name="gegenjahr" inputmode="numeric" value="{w("gegenjahr")}"></label>
<label class="breit">Notiz<input name="notiz" value="{w("notiz")}"></label></div>
<div class="zeile"><button>{"Änderung speichern" if vor else "Position speichern"}</button>
{'<a class="knopf zweit" href="steuerzahlung#erfassen">Abbrechen</a>' if vor else ""}</div>
<p class="leise">Wie im Kontoauszug der Steuerverwaltung: <b>Steuern provisorisch</b> bzw. <b>definitiv</b> belasten das
Konto (die definitive ersetzt die provisorische), <b>Zahlung</b>, <b>Vergütungszins</b> und <b>Rückerstattungszins</b>
schreiben gut, <b>Verzugszins</b> belastet. <b>Umbuchung auf Jahr</b> bzw. <b>aus Jahr</b> verschiebt ein Guthaben
zwischen zwei Steuerjahren – einmal erfassen genügt, sie erscheint in beiden Jahren. <b>Rückerstattung erhalten</b>:
Auszahlung eines Guthabens. Ohne Umbuchung rechnet die App ein Guthaben nach der definitiven Rechnung selbst ins
Folgejahr.{" Im Konkubinat hat jede Person ihr eigenes Steuerkonto mit eigenen Rechnungen." if mehrere else ""}</p></form>"""
    neu = sz.aus_buchungen(k, db)
    uebernehmen = (f'<form method="post" action="steuerzahlung/uebernehmen" class="zeile"><button class="zweit">'
                   f'{len(neu)} Buchung{"" if len(neu) == 1 else "en"} der Kategorie «Steuern» übernehmen</button></form>'
                   '<p class="leise">Belastungen als Zahlung, Gutschriften als Rückerstattung; Steuerjahr und Steuer '
                   'aus dem Buchungstext geraten – danach im Steuerkonto prüfen.</p>' if neu else "")
    return (karte("Steuerkonto", uebernehmen + ("".join(bloecke) if bloecke else
                                                '<p class="leer">Noch keine Positionen – unten erfassen.</p>')
                  + '<p class="leise">Hochgeladene provisorische Rechnungen und Veranlagungen unter <a href="steuern">Steuern'
                    '</a> erscheinen automatisch («aus Dokument»); eine eigene Angabe gleicher Art geht vor.</p>')
            + f'<div id="erfassen">{karte("Position bearbeiten" if vor else "Position erfassen", form)}</div>')
