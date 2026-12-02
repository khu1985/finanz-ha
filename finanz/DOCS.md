# Finanzplanung

Finanzplanung eines Schweizer Haushalts – Ehepaar, Konkubinat oder Einzelperson – direkt im Home Assistant:
Vorsorge, Steuern, Wohneigentum, Vermögen, Versicherungen, Szenarien und Anlageberater. Die App erscheint als
«Finanzen» in der Seitenleiste; Ampeln zeigen auf einen Blick, wo etwas ansteht.

**Keine Anlage-, Steuer- oder Rechtsberatung.** Die Ergebnisse sind Schätzungen mit vereinfachten Modellen.
Für Entscheide (PK-Einkauf, Kapitalbezug, Heirat, Hauskauf) die Werte mit Vorsorgeausweis, IK-Auszug,
kantonalem Steuerrechner oder einer Fachperson prüfen.

## Inhalt

1. [Erste Schritte](#erste-schritte)
2. [Bedienung](#bedienung)
3. [Seiten](#seiten)
4. [Vorsorge](#vorsorge) · [Steuern](#steuern) · [Wohnen](#wohnen) · [Vermögen](#vermögen) · [Solar und vZEV](#solaranlage-und-vzev) · [Fahrzeuge](#fahrzeuge) · [Sparen und Anlegen](#sparen-und-anlegen) · [Budget](#budget-und-cashflow) ·
   [Versicherungen](#versicherungen) · [Finanzplan](#finanzplan) · [Lebensereignisse](#lebensereignisse) · [Szenarien](#szenarien) · [Anlageberater](#anlageberater) ·
   [Nachlass](#nachlass-und-absicherung) · [Erinnerungen](#erinnerungen) · [Sensoren](#sensoren-in-home-assistant)
5. [Jahresbericht](#jahresbericht) · [Fremdwährungen](#konten-in-fremdwährung) · [Liegenschaft](#liegenschaft-wert-und-erneuerung) · [Kinder](#kinder) · [Lebenslauf der Kinder](#lebenslauf-der-kinder) · [Teilzeit](#teilzeit-und-kinderbetreuung) · [E-Steuerauszug](#e-steuerauszug-der-bank) · [Steuererklärung](#steuererklärung-vorbereiten) · [Verfügungen](#verfügungen) · [Fragebögen](#fragebögen-zum-nachlass) · [Notfallordner](#notfallordner) · [Zuzug in die Schweiz](#zuzug-in-die-schweiz) · [Nicht verheiratet (Konkubinat)](#nicht-verheiratet-konkubinat)
6. [Ampeln](#ampeln) · [Plausibilität](#plausibilität-der-einstellungen) · [Vorschläge](#vorschläge-für-die-weiterentwicklung) · [Dokumente verwalten und löschen](#dokumente-verwalten-und-löschen) · [Dokumente neu sichten](#dokumente-neu-sichten) · [Uploads und Texterkennung](#uploads-und-dateigrösse)
7. [Persönliche Daten und Import-Ordner](#persönliche-daten-und-import-ordner)
8. [Konfiguration](#konfiguration)
9. [Rechenmodell](#rechenmodell)
10. [KI (optional)](#ki-optional)
11. [Daten, Sicherung und Sicherheit](#daten-sicherung-und-sicherheit)
12. [Fehlersuche](#fehlersuche)

## Erste Schritte

1. **Daten erfassen** – eine der beiden Varianten:
   - **Einstellungen** öffnen und die Musterwerte im Formular ersetzen: pro Person Vorname (Anzeige in der App) und
     Nachname (für Verfügungen und Schreiben), Geburtsdatum, Bruttolohn,
     Sparpotenzial, AHV-Beitragsjahre, Werte aus dem Vorsorgeausweis, 3a; Steuern aus der letzten Veranlagung;
     Wohneigentum.
   - Eine vorbereitete `finanz.yaml` unter **Einstellungen → Daten & Import → Experte** einfügen oder in den
     [Import-Ordner](#persönliche-daten-und-import-ordner) kopieren.
2. **Dokumente hochladen** – die App liest die Werte aus und übernimmt sie auf Knopfdruck:
   - Vorsorgeausweise, 3a- und IK-Auszüge unter **Vorsorge**
   - Steuererklärungen, Veranlagungen und den E-Steuerauszug der Bank unter **Steuern**
   - Versicherungspolicen unter **Versicherungen** (oder eine Liste als CSV)
3. **Vermögen** erfassen: Kontoauszüge aus dem E-Banking als camt.053 (XML/ZIP) oder CSV importieren, Saldi von Hand
   oder als eigene Liste (`Datum;Konto;Saldo;Art;Person`).
4. **Kinder** auf der Seite Kinder erfassen (Geburtsdatum, Kind von) und im Lebenslauf Kita, Tagesstruktur und
   Ausbildungsweg ergänzen.
5. Nach Bedarf: **Fahrzeuge**, **Solar & vZEV** (Werte aus der vZEV-App), 3a-Konten und Sparkonten mit Bezugslimite
   unter **Vermögen**, Lebensziele im **Finanzplan**.
6. **Heute** (Startseite) zeigt, was jetzt zu tun ist; der Teil **Alle Bereiche** alle Ampeln. Werte mit «TODO» in
   der Konfiguration sind Platzhalter; ihre Zahl steht als Hinweis auf «Heute».

Geplante PK-Einkäufe, verpfändete Vorsorge oder eine weitere Person werden im YAML-Editor erfasst, z. B.:

```yaml
personen:
  - name: Anna
    nachname: Muster
    pk:
      einkauf_geplant:
        - {jahr: 2027, betrag: 20000}
```

## Bedienung

- **Menü** mit wenigen Einträgen; verwandte Seiten liegen als Reiter darunter:

  | Gruppe | Menüeintrag (Reiter) |
  |---|---|
  | Heute | Heute (Checklisten, Jahresbericht, Berater) |
  | Geld | Budget (Liquidität 12 Monate), Vermögen (Sparen & Anlegen, Sparziele), Steuern (Steuern bezahlen, Steuererklärung) |
  | Zukunft | Vorsorge (Entnahmeplan, Pflege im Alter), Finanzplan (Rechner, Simulationen, Lebensereignisse, Nebenerwerb, Auszeit) |
  | Familie & Wohnen | Wohnen (Solar & vZEV, Fahrzeuge, Umzug), Kinder, Versicherungen |
  | Absicherung | Nachlass (Konkubinat, Erben & Schenken, Verfügungen, Notfallordner) |
  | App | Dokumente, Einstellungen (Datenqualität, Annahmen, Daten & Import, Vorschläge, Protokoll, Änderungen) |

  Auf grossen Bildschirmen als Seitenleiste, auf dem Handy hinter dem Knopf «Menü» – dort sind die Gruppen durch
  Linien getrennt und die Seiten eingerückt; alle Gruppen sind offen. Auf Tablets eine wischbare Leiste mit allen
  Seiten. Die Reiter stehen oben auf der Seite; auf einem Reiter ist im Menü der Eintrag der Gruppe hervorgehoben.
  Ein farbiger Punkt markiert Menüeinträge (samt ihren Reitern) mit gelber oder roter Ampel; bei Einstellungen bzw.
  dem Reiter Protokoll steht die Zahl der Warnungen von heute. Adressen und Lesezeichen bleiben gleich – nur die
  frühere Seite «Übersicht» ist jetzt der Teil «Alle Bereiche» bzw. «Kennzahlen & Hinweise» von «Heute»;
  `uebersicht` leitet dorthin weiter.
- **Teile langer Seiten:** Unter den Reitern gliedert eine zweite Leiste (Knöpfe) lange Seiten in Teile; sichtbar ist
  jeweils ein Teil, die App merkt sich den zuletzt gewählten pro Seite. Heute (Jetzt, Alle Bereiche, Kennzahlen &
  Hinweise), Vermögen (Überblick, Konten, Erfassen & Import,
  3a & Anlagen), Wohnen (Tragbarkeit, Amortisation, Steuern, Unterhalt & Wert), Versicherungen (Verträge, Krankenkasse,
  Deckung & Risiko, Hochladen & Import), Kinder (Überblick, Sparen, Zulagen & Steuern, Erfassen), Rechner (PK-Einkauf,
  Teilzeit, Frühpension, Hypothek, Heirat), Einstellungen (Haushalt, je Person ein Teil mit den Abschnitten Person
  und Lohn, AHV, Pensionskasse, Säule 3a, Risiko und Zuzug – nur der erste offen –, Steuern, Wohnen, KI &
  Erinnerungen), Konkubinat (Check, Abhaken),
  Notfallordner (Im Todesfall, Vermögen & Verträge, Kontakte & Ablage), Steuern bezahlen und Vorschläge. Links auf
  eine Stelle (z. B. `wohnen#amortisationstabelle`) öffnen den passenden Teil; Drucken und Browser ohne JavaScript
  zeigen alles. Kennzahlen zwischen zwei Karten gehören zum Teil der folgenden Karte. Breite Vergleichstabellen
  (Amortisation, Amortisationsstrategie, PK-Einkauf-Varianten) scrollen am Handy seitlich mit fester erster Spalte,
  statt jede Zeile als Karte zu zeigen. «Änderungen» zeigt die letzten fünf Versionen, ältere zugeklappt.
- **Löschen** in Listen (Dokumente, Versicherungen, Konten) als kleines ✕ statt Text-Knopf; mehrere über die
  Auswahl-Kästchen.
- **Nachhaltigkeit** (Vermögen → 3a & Anlagen): Anteil nachhaltig ausgerichteter Wertschriften – automatisch aus dem
  Fondsnamen (ESG, SRI, Sustainable, Climate, Paris-aligned …, Selbstdeklaration des Anbieters) oder eigene Einstufung
  je Position (`wertschriften.nachhaltig`).
- **Screenreader:** Dateiauswahl und Textfelder ohne sichtbare Beschriftung haben eine Beschriftung für Screenreader.
- **Filter** über längeren Tabellen (Konten, Dokumente, Versicherungen, Vorsorgedokumente, Wertschriften, Finanzplan
  Jahr für Jahr): «Filter» aufklappen; pro Spalte Textsuche («enthält …») oder – bei wenigen verschiedenen Werten wie
  Art, Person, Sparte, Phase – Mehrfachauswahl. Die Zeile zeigt, wie viele Einträge passen; der Filter bleibt beim
  Neuladen der Seite erhalten, «Filter zurücksetzen» löscht ihn.
- **Version** neben «Finanzen» öffnet die Änderungen.
- **Darstellung:** Der Knopf daneben wechselt zwischen Auto (wie das Gerät), Hell und Dunkel; die Wahl bleibt im
  Browser gespeichert.
- **Statusanzeige:** Ladebalken beim Seitenwechsel; bei Uploads, Importen, KI und Beratern ein Hinweisfenster mit
  Spinner, Anzahl und Grösse der Dateien. Knöpfe sind während der Verarbeitung gesperrt.
- **Hinweise der App** auf «Heute» – nur, wenn es etwas zu tun gibt, jeweils als Link: alte oder fehlende Saldi,
  noch keine Verträge, offene TODO, wartende Dateien im Import-Ordner, Warnungen von heute (gleiche Meldungen zählen
  einmal, auch bei der Zahl im Menü).
- **Kurz-Zeile** oben auf Budget, Liquidität, Vermögen, Sparen & Anlegen, Steuern, Steuern bezahlen, Steuererklärung,
  Vorsorge, Finanzplan, Lebensereignisse, Wohnen, Kinder, Versicherungen, Nachlass und Fahrzeuge (dazu Konkubinat: wie viele Bereiche geregelt sind und was zuerst): die Kernaussage in einem Satz und – bei gelber oder roter Ampel der Seite – was zu tun ist.
- **Zugeklappte Karten** (▸) für selten Gebrauchtes: Erfassen und Importieren unter Vermögen und Versicherungen,
  «Nach Art», «Prämien nach Sparte», «Alle Kassen im Vergleich», unter Wohnen Steuererklärung, Deklaration je
  Person, «Amortisation bis zur Fälligkeit» und Bauteile. Ein Link auf einen Abschnitt darin klappt ihn auf.
- **Erklärungen «i»** an Kennzahlen und Tabellen: wie gerechnet wird und aus welchen Einstellungen (mit Herkunft und
  Stand), siehe [Datenqualität und Annahmen](#datenqualität-und-annahmen).
- **Protokoll:** neueste Einträge zuerst, Filter nach Stufe, Download. Die Stufe für neue Einträge steht in der
  App-Konfiguration (`log_level`).
- **Handy:** Kennzahlen zweispaltig, breite Tabellen als Karten, grosse Bedienelemente.

## Seiten

| Seite | Inhalt |
|---|---|
| Heute | Startseite: ein Satz, was jetzt zählt; vier Kennzahlen (Nettovermögen mit Veränderung in 30 Tagen, Bankkonten, offene Steuern, Pensionslücke pro Monat). Teil «Jetzt»: Aufgaben der nächsten 30 Tage (höchstens 5, mit «erledigt»; lange Texte mit «mehr»), Bereiche mit gelber bzw. roter Ampel (höchstens 5), Hinweise der App. Teil «Alle Bereiche»: alle Ampeln und alle anstehenden Erinnerungen. Teil «Kennzahlen & Hinweise»: Kennzahlen, Hinweise, Vermögensverlauf, Einkommen im Ruhestand |
| Checklisten | Reiter unter «Heute»: Monats-Check (Kontoauszüge, Saldi, fällige Aufgaben, Steuerzahlungen, erkannte Werte bestätigen, neue Dokumente) und Jahresabschluss (Saldi per 31.12., Lohnausweise, 3a-Bescheinigungen, Vorsorgeausweis, Wertschriften, Hypothek, Abzüge, Prämien, Steuererklärung bis 31.3.); Punkte mit Status aus den Daten haken sich selbst ab, die übrigen von Hand; offene Checklisten erscheinen als Erinnerung (Monats-Check fällig am 10., Jahresabschluss Januar bis April) |
| Jahresbericht | Reiter unter «Heute»: Vergleich mit dem Vorjahr, das Wichtigste, Ampeln, Massnahmen der nächsten 12 Monate, Drucken |
| Vorsorge | Pensionslücke, AHV, Pensionskasse, 3a, Vorsorgedokumente |
| Sparziele | Reiter unter «Vermögen»: Ziele mit Betrag, Datum und Konto, Fortschritt, nötiger Betrag pro Monat (siehe [Sparziele](#sparziele)) |
| Erben & Schenken | Reiter unter «Nachlass»: Geld zwischen den Generationen (siehe [Erben und Schenken](#erben-und-schenken)) |
| Umzug | Reiter unter «Wohnen»: Gemeinden vergleichen (siehe [Umzug](#umzug)) |
| Nebenerwerb | Reiter unter «Finanzplan»: Nebenerwerb bzw. Selbständigkeit (siehe [Nebenerwerb](#nebenerwerb)) |
| Auszeit | Reiter unter «Finanzplan»: Sabbatical, unbezahlter Urlaub, Weiterbildung (siehe [Auszeit](#auszeit)) |
| Entnahmeplan | Reiter unter «Vorsorge»: Rente oder Kapital im Vergleich, Bezugsplan, Jahr für Jahr bis 95, Tod eines Partners, Börsencrash (siehe [Entnahmeplan](#entnahmeplan-im-ruhestand)) |
| Pflege im Alter | Reiter unter «Vorsorge»: Heimkosten, Deckung durch Renten und Vermögen, Ergänzungsleistungen (siehe [Pflege](#pflege-im-alter)) |
| Steuern | Reiter «Steuern bezahlen»: offene Beträge je Steuerjahr (im Konkubinat pro Person), Fälligkeit, Vergütungs- und Verzugszins, Steuerkonto mit allen Positionen (auch aus den Buchungen); Steuern heute (pro Steuererklärung), Abzüge simulieren, Steuerdokumente mit Vergleich und Abgleich, E-Steuerauszug der Bank, Kapitalbezug |
| Wohnen | Tragbarkeit, maximaler Kaufpreis, Wegfall Eigenmietwert, Amortisation bis zur Fälligkeit, Amortisation bei Fälligkeit im Vergleich (Höhe, Zins und Ertrag wählbar), Amortisationsstrategie (Varianten bis zur Pensionierung), Zinsrisiko bei der Verlängerung, Wert der Liegenschaft und Erneuerungsplanung; Reiter «Solar & vZEV» und «Fahrzeuge» |
| Kinder | Sparen für die Kinder (Bestand, Sparplan, Ziel, Wert am Ziel), Lebenslauf je Kind (Kita, Kindergarten, Schule, Lehre bzw. Gymnasium, Studium) mit eigenen Kosten und Vergleichswerten je Phase, Kosten pro Jahr, Zulagen und Steuerwirkung, Kinder erfassen |
| Sparen & Anlegen | Reiter unter «Vermögen»: Reihenfolge für den nächsten Franken (Reserve, Schulden, 3a, zweckgebunden, PK-Einkauf, langfristig), Sparplan pro Monat, Aufteilung Soll-Ist, Produktarten |
| Vermögen | Vermögen pro Person (Diagramm), Konten (auch in Fremdwährung) mit eigener Seite zum Verwalten, Saldi, Säule 3a je Konto mit gestaffeltem Bezug, Wertschriften pro Position, Anlage-Check, Bank-Import (camt.053, CSV), eigene Liste, Verlauf, Aufteilung nach Art |
| Budget | Reiter «Liquidität 12 Monate»: Kontostand Monat für Monat mit Steuern und grossen Rechnungen, Tiefpunkt, Notreserve; Einnahmen, Ausgaben nach Kategorie und Monat, Sparquote, Vergleich mit dem Sparpotenzial, wiederkehrende Zahlungen, Vergleich mit Schweizer Haushalten, eigene Regeln |
| Solar & vZEV | Werte der vZEV-App (Verkauf an Mieter, Eigenverbrauch, Einspeisung), Nutzen nach Unterhalt und Steuern, Investition mit Abzug und Rendite, Komponenten, offene Rechnungen |
| Fahrzeuge | Wert (als Konto unter Vermögen), Kosten pro Jahr und Kilometer mit TCS-Vergleich, Leasing, Ersatz als Lebensziel, MFK und Leasingende als Erinnerung |
| Versicherungen | Verträge, Deckungscheck, Kündigungstermine, Krankenkasse (Franchise, Modell, alle Kassen im Vergleich), Risiko Invalidität und Tod, Prämien |
| Lebensereignisse | Reiter unter «Finanzplan»: Stellenverlust, Trennung bzw. Scheidung, Kosten im Paar aufteilen |
| Finanzplan | Lebensziele, Jahr für Jahr bis 95, Bandbreite aus 1000 simulierten Verläufen, Wahrscheinlichkeit, dass das Geld reicht, tragbarer Bedarf |
| Szenarien | Reiter «Rechner» unter «Finanzplan»: PK-Einkauf: Varianten im Vergleich (Steuern, Kapitalbezug, Zins, IV-Deckung); Reiter «Simulationen»: Varianten verwalten und vergleichen; PK-Einkauf optimieren (geplante Einkäufe entfernen), Teilzeit und Kinderbetreuung, Frühpensionierung, Hypothekar-Strategie, Vergleich verheiratet ↔ Konkubinat (mit Individualbesteuerung) |
| Steuererklärung | Checkliste pro Steuerjahr mit Belegen und Werten aus der App, Saldi per 31.12., Vorjahr |
| Nachlass | Was der Partner im Todesfall erhält, Erbschaftssteuer, Checkliste Testament, Begünstigungen, Vorsorgeauftrag, Fragebögen pro Punkt |
| Konkubinat | Reiter unter «Nachlass» (nur unverheiratete Paare): Konkubinat-Check je Bereich mit Lage, Ampel und nächstem Schritt (siehe [Nachlass](#nachlass-und-absicherung)) |
| Verfügungen | Reiter unter «Nachlass»: Testament, Vorsorgeauftrag, Patientenverfügung, Konkubinatsvertrag, 3a-Begünstigung, Ehevertrag, Erbvertrag, Darlehen, Schenkung bzw. Erbvorbezug mit Fragen und Optionen entwerfen; Pflichtteile, Verteilung, Text mit vollen Namen zum Abschreiben bzw. Drucken |
| Notfallordner | Reiter unter «Nachlass»: Druckbare Übersicht für Angehörige: Konten, Vorsorge (je Person und Anbieter nur der neueste Ausweis – ältere bleiben unter Dokumente als Archiv), Policen, Kontakte, Ablageorte, erste Schritte, Antworten der Fragebögen, Meldeliste für den Todesfall |
| Berater | Reiter unter «Heute»: Situation, Beraterprofile, Amortisations-Szenario, Beratungen |
| Einstellungen | Formular mit Plausibilitäts-Ampel pro Feld und «Speichern» pro Bereich (Leiste bei ungespeicherten Änderungen), Namen aufteilen; Reiter «Datenqualität» (Herkunft, Bestätigen, Widersprüche), «Annahmen» (alle Annahmen an einem Ort); Reiter «Daten & Import»: Sensoren, Import-Ordner, Dokumente neu sichten, YAML-Editor, Export und Import von `finanz.yaml` |
| Dokumente | Alle hochgeladenen Dokumente und Buchungen: Datei öffnen, Text-Ampel, Duplikate, einzeln, ausgewählt oder alle löschen |
| Vorschläge | Aus den eigenen Daten abgeleitete, anonymisierte Verbesserungsvorschläge für die App, wahlweise mit anonymisierten Textauszügen; erledigte werden selbst abgehakt; UX-Score (Kurzbefragung, Verhalten, Usability); Usability-Score pro Seite; Leistung (Ladezeiten, Rechenzeiten, System, Datenmengen); kopieren, herunterladen oder als GitHub-Issue öffnen |
| Protokoll | Log der App (Aktionen, Warnungen, Fehler), filterbar, rotiert bei 1 MB |
| Änderungen | Changelog der installierten Version |

## Vorsorge

![Rechenmodell Vorsorge](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/vorsorge.svg)

- **AHV** pro Person mit Beitragsjahren, Erziehungsjahren, Durchschnittseinkommen, Rente pro Monat und Jahr
  (13. AHV-Rente), bei Ehepaaren plafoniert.
- **Pensionskasse:** Verlauf des Altersguthabens bis zur Pensionierung, Einkäufe, Kapitalbezug, Rente. Ist ein
  Alterskapital laut Vorsorgeausweis erfasst, rechnet die App mit dieser Prognose (plus geplante Einkäufe).
- **Säule 3a:** Kapital bei Pensionierung und Steuerersparnis der Beiträge.
- **Pensionslücke:** AHV + PK-Renten + Kapitalverzehr gegenüber dem Bedarf im Ruhestand.
- **Vorsorgedokumente:** Vorsorgeausweis, 3a-Auszug, 3b-Police bzw. 3b-Konto und IK-Auszug als PDF hochladen
  (mehrere Dateien auf einmal möglich). Erkannt werden u. a. Altersguthaben, Einkaufspotenzial, Prognose mit 65,
  Sparbeitrag, Umwandlungssatz, Invaliden-, Partner- und Waisenrenten, Todesfallkapital, Jahreslohn, 3a-Saldo,
  3b-Rückkaufswert bzw. -Guthaben, Prämie, Erlebensfall- und Todesfallkapital sowie AHV-Beitragsjahre. Der Stand
  des Dokuments kommt aus «Stichtag», «gültig ab», «Stand» oder «per» – Geburts-, Eintritts- und Bezugsdaten zählen
  nicht; ohne Stichwort der jüngste 1.1. bzw. 31.12. Nennt ein 3a- oder 3b-Jahresauszug keine Prämie, übernimmt die
  App sie aus der Police unter Versicherungen (gleiche Policennummer bzw. einzige Spar-Police des Anbieters). Das
  3b-Guthaben wird als Saldo eines Vorsorge-Kontos unter «Vermögen» übernommen (Konto wählbar; eine gleichnamige
  verpfändete 3b unter Wohnen wird nachgeführt), die 3b-Todesfallleistung als «Todesfallkapital Policen»; das
  3a-Guthaben als Saldo eines 3a-Kontos (Feld leer lassen = nur Einstellungen). Auf der Dokumentseite stehen
  erkannte und heutige Werte nebeneinander; Person wählen, Werte prüfen, übernehmen. Dazu eine Einschätzung
  (Ersparnis eines Einkaufs, Umwandlungssatz, Beitragslücken, Partnerrente im Konkubinat).

### Entnahmeplan im Ruhestand

Reiter «Entnahmeplan» unter Vorsorge: Rente oder Kapital – und reicht das Geld? Jahr für Jahr ab der Pensionierung
bis `entnahme.bis_alter` (Standard 95) in heutigen Franken, je Steuereinheit (Ehepaar gemeinsam, im Konkubinat jede
Person mit der Hälfte des Bedarfs `haushalt.bedarf_ruhestand`):

| Variante | PK-Kapitalanteil |
|---|---|
| Nur Rente | 0 % |
| Wie eingestellt | `personen[].pk.kapitalbezug_anteil` |
| Halb Rente, halb Kapital | 50 % |
| Nur Kapital | 100 % |

Einnahmen: AHV ab dem Rentenalter (Kaufkraft ungefähr erhalten), PK-Rente (nominal fix, verliert die Teuerung).
Kapitalbezüge (PK und 3a, gestaffelt wie unter Vorsorge) mit Kapitalleistungssteuer im Bezugsjahr; laufend
Einkommenssteuer auf Renten und ⅓ des Vermögensertrags (`haushalt.entnahme_rendite`) abzüglich `entnahme.abzuege`
pro Person (Standard 8'000) sowie Vermögenssteuer. Startvermögen: freie Konten heute (gemeinsame anteilig) plus
`sparen_monat` bis zur Pensionierung ohne Rendite. Die Tabelle zeigt Renten im ersten Jahr, Kapital- und laufende
Steuern, Vermögen mit 85 und am Ende und ob das Geld reicht; darunter der Bezugsplan und – zugeklappt – Jahr für Jahr.
Vereinfacht: Tarife in heutigen Franken, keine Waisenrenten, Hypothek nicht zurückbezahlt.

Teil **Tod eines Partners**: Stirbt eine Person mit `entnahme.tod_alter` (Standard 80), rechnet die App für jede
Variante weiter, was dem Überlebenden bleibt – Vermögen (Ehepaar: je die Hälfte; Konkubinat: das eigene), Erbe
(Ehepaar ohne Testament ½ neben Kindern bzw. alles, mit Testament ¾; Konkubinat nur mit Testament die verfügbare
Quote minus Erbschaftssteuer), eigene AHV (Ehepaar ohne Plafonierung mit 20 % Verwitwetenzuschlag bzw. 80 % der Rente
des Verstorbenen, höchstens die Maximalrente), eigene PK-Rente und die Partnerrente der PK
(`personen[].pk.partnerrente_anteil`, Standard 60 % der Altersrente; im Konkubinat nur bei gemeldeter
Partnerschaft). Bedarf allein: `entnahme.bedarf_allein` % (Standard 70) des Haushaltsbedarfs. Die Tabelle zeigt Renten
vorher und nachher, Vermögen und Erbe, ob das Geld bis zum Endalter reicht und was übrig bleibt.

Teil **Börsencrash**: Verlust von `entnahme.crash` % (Standard 30) auf dem Aktienanteil `entnahme.aktienanteil` %
(Standard 50) im ersten Ruhestandsjahr, danach normale Rendite ohne Aufholeffekt. Je Variante: reicht das Geld noch,
Vermögen mit 85 mit und ohne Crash, was am Ende fehlt. Empfohlene Reserve: die Entnahmen der ersten
`entnahme.reserve_jahre` (Standard 3) Ruhestandsjahre auf Konten.

### Pflege im Alter

Reiter «Pflege im Alter» unter Vorsorge, pro Person in heutigen Franken (`pflege`):

| Annahme | Standard |
|---|---|
| Heimtaxe Hotellerie und Betreuung (`taxe_tag`) | 190 pro Tag |
| Eigenanteil Pflege (`pflege_tag`, KVG Art. 25a: höchstens 20 % des höchsten Kassenbeitrags) | 23 pro Tag |
| Persönliche Auslagen (`auslagen_monat`) | 400 pro Monat |
| Eintritt (`eintritt_alter`), Dauer (`dauer_jahre`) | 85, 3 Jahre |
| Hilflosenentschädigung (`hilflosigkeit`: mittel 50 %, schwer 80 % der AHV-Minimalrente; leicht im Heim ohne Anspruch) | mittel |
| EL-Vermögensschwelle (`el_schwelle`, Ehepaare `el_schwelle_paar`) | 100'000 / 200'000 |

Die Seite zeigt Heimkosten, Renten (AHV und PK im Eintrittsjahr), Hilflosenentschädigung, die Lücke pro Jahr, das
freie Vermögen bei Eintritt (aus dem Entnahmeplan), wie viele Jahre es die Lücke deckt und ab wann Ergänzungsleistungen
möglich wären. Die selbst bewohnte Liegenschaft zählt für die EL-Schwelle nicht – im Heim nur, solange der Ehegatte
darin wohnt; im Konkubinat zählt der Hausanteil deshalb voraussichtlich mit (Hinweis auf der Seite). Dazu Massnahmen:
Wohnrecht für den Partner, Vorsorgeauftrag, Vermögensverzicht bei Schenkungen, Rückerstattung der EL durch die Erben
(Nachlass über 40'000), Hilflosenentschädigung, Pflegereserve. Taxen und EL-Berechnung bei der SVA prüfen.

## Steuern

![Rechenmodell Steuern](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/steuern.svg)

- **Steuern heute:** Bund nach Tarif, Kanton und Gemeinde als Kurve durch die letzte Veranlagung, Grenz- und
  effektiver Steuersatz – bei Konkubinat pro Steuererklärung.
- **Abzüge simulieren:** 3a-Maximum und PK-Einkäufe pro Person mit Ersparnis; der optimale Einkauf über mehrere
  Jahre steht unter [Szenarien](#szenarien).
- **Steuerdokumente:** Steuererklärungen, Veranlagungsverfügungen und Steuerrechnungen hochladen (auch mehrere
  Jahre). Erkannt werden Steuerperiode, Person, steuerbares Einkommen Kanton und Bund, steuerbares Vermögen,
  Staats-, Gemeinde- und Bundessteuer, Lohn, Eigenmietwert, Mietertrag und Abzüge (3a, PK-Einkauf, Schuldzinsen,
  Liegenschaftsunterhalt, Berufskosten, Kinder). Daraus entstehen:
  - **Vergleich pro Person** über die Jahre (Veranlagung vor Erklärung) mit Veränderung zum Vorjahr
  - **Grenzsteuersatz** Kanton + Gemeinde aus zwei Veranlagungen (Δ Steuer ÷ Δ Einkommen), übernehmbar
  - **Abgleich** Erklärung ↔ Veranlagung: Korrekturen der Steuerverwaltung (Einsprache meist innert 30 Tagen)
  - **Hinweise:** 3a offen, PK-Einkauf ungenutzt, Unterhalt Pauschale vs. effektiv, Eigenmietwert bis 2028,
    Mietertrag, Kinderabzug im Konkubinat
  - **Übernahme** in die Steuer-Einstellungen der Person, Eigenmietwert und 3a
- **Kapitalbezug PK und 3a:** alles im Pensionsjahr gegenüber gestaffelt, pro Steuereinheit.
- **Vermögenssteuer:** Betrag aus der Veranlagung (`steuern.vermoegenssteuer`, auch aus Steuerdokumenten) oder
  steuerbares Vermögen × `kennzahlen.vermoegen_promille` ‰. «Steuern total pro Jahr» = Einkommens- plus Vermögenssteuer.


### Steuern bezahlen

Reiter unter Steuern: was pro Steuerjahr noch offen ist und bis wann.

| Steuer | Rechnung | fällig | Zinsen 2026 |
|---|---|---|---|
| Staats- und Gemeindesteuer (BL) | provisorisch im Januar, definitiv nach der Veranlagung | 30. September des Steuerjahres | Vergütungszins 0,1 % auf Vorauszahlungen, Verzugszins 5 % |
| Direkte Bundessteuer | nach dem Steuerjahr | 1. März des Folgejahres, zahlbar bis 31. März | Vergütungszins 0 %, Verzugszins 4 % |

- **Betrag:** definitive vor provisorischer Rechnung vor Schätzung aus «Steuern heute». Rechnungen von Hand oder aus
  hochgeladenen Steuerdokumenten (provisorische Rechnung, Veranlagungsverfügung).
- **Bezahlt:** Zahlungen von Hand oder aus den Buchungen der Kategorie «Steuern» übernommen (Steuer und Jahr aus dem
  Text geraten, Bundessteuer im ersten Halbjahr fürs Vorjahr).
- **Steuerkonto:** pro Steuerjahr und Steuer alle Positionen wie im Kontoauszug der Steuerverwaltung, mit
  laufendem Saldo: Steuern provisorisch und definitiv (die definitive ersetzt die provisorische), Zahlung,
  Vergütungszins, Rückerstattungszins, Verzugszins, Umbuchung auf bzw. aus Jahr (einmal erfasst, wirkt in beiden
  Jahren), Rückerstattung erhalten, Guthaben laut Steuerkonto. Jede Position lässt sich bearbeiten (auch die Art,
  z. B. provisorisch → definitiv) und löschen; Werte aus hochgeladenen Dokumenten sind als «aus Dokument» markiert.
- **Konkubinat:** jede Person hat ihr eigenes Steuerkonto – Rechnungen, Zahlungen, Guthaben und Schätzung
  (aus «Steuern heute» der Person) getrennt; im Formular die Person wählen. Steuerdokumente gehen an die Person des
  Dokuments, Buchungen an die Person des Kontos (bzw. den Namen im Buchungstext). Ältere Einträge ohne Person
  gehören zur ersten Person und lassen sich beim Bearbeiten umteilen.
- **Guthaben (Saldo zu Ihren Gunsten):** Zeigt die definitive Rechnung, dass zu viel bezahlt wurde, rechnet die App
  das Guthaben ins nächste Steuerjahr derselben Steuer (wie die Steuerverwaltung es verrechnet) – ausser eine
  «Rückerstattung erhalten» ist erfasst. Ein Guthaben laut Kontoauszug des Steuerkontos lässt sich direkt beim
  Steuerjahr erfassen, mit dem es verrechnet wird. Gutschriften in den Buchungen werden als Rückerstattung übernommen.
- **Ergebnis:** offen, Fälligkeit, aufgelaufener Verzugszins, Vergütungszins beim Bezahlen heute (verglichen mit dem
  Zins des Sparkontos aus dem Anlage-Check), Betrag pro Monat bis zur Fälligkeit, Nachzahlung bzw. Rückerstattung.
- **Einstellungen** (`steuerzahlung`): Fälligkeit der Staatssteuer, eigene Zinssätze, Raten im Liquiditätsplan,
  Gemeinde mit eigener Rechnung (Fälligkeit; Aufteilung über den Gemeindesteuerfuss). Für andere Kantone kennt die App den Vergütungszins 2026;
  die Fälligkeit (30. September angenommen) steht auf der provisorischen Rechnung.

### Sparziele

Reiter «Sparziele» unter Vermögen: Ziele (`sparziele`: name, betrag, datum als Monat, konto oder stand). Mit Konto zählt
dessen Saldo als Stand, sonst der Stand von Hand (direkt in der Tabelle änderbar). Je Ziel: Fortschritt, Monate bis zum
Datum und der nötige Betrag pro Monat; zusammen verglichen mit dem geplanten Sparen (`personen[].sparen_monat`).

### Erben und Schenken

Reiter «Erben & Schenken» unter Nachlass (`generationen.posten`): erwartete Erbschaften, erhaltene Erbvorbezüge und
Schenkungen, Schenkungen an Kinder (einmalig) sowie Unterstützung der Eltern (Betrag pro Jahr von–bis). Die Seite
zeigt die Summen, was bis zur Pensionierung je Person netto zusammenkommt, Jahr für Jahr (heutige Franken, ohne
Rendite) und Hinweise: Steuer nach dem Wohnkanton der Erblasser bzw. Schenkenden (Nachkommen in BL befreit),
Ausgleichung von Erbvorbezügen unter Geschwistern, Pflichtteil, Konkubinat (Erbe gehört der erbenden Person),
Vermögensverzicht bei Ergänzungsleistungen (Schenkungen zählen weiter, minus 10'000 pro Jahr – mit dem Eintrittsalter
aus «Pflege im Alter») und Unterstützungsabzug.

### Auszeit

Reiter «Auszeit» unter Finanzplan (`auszeit`: person, beginn als Monat, monate, lohn in % während der Auszeit,
kosten einmalig, pk_weiter ja/nein): Lohnausfall brutto und netto (13 % Sozialabzüge), Steuerersparnis im Auszeitjahr
(Rechnung im Folgejahr), entgangene PK-Altersgutschriften und die tiefere Rente ab der Pensionierung (mit Zins und
Umwandlungssatz) bzw. die Beiträge, wenn die PK selbst weitergeführt wird, und was die Auszeit unter dem Strich
kostet. Hinweise: AHV-Beitragsjahr (ganzes Kalenderjahr ohne Lohn → als Nichterwerbstätige anmelden), Unfall
(Abredeversicherung), Risikodeckung der PK, kein 3a ohne Erwerbseinkommen, provisorische Steuerraten.

### Nebenerwerb

Reiter «Nebenerwerb» unter Finanzplan (`nebenerwerb`: person, gewinn, art neben/haupt): AHV/IV/EO der Selbständigen
2026 – 10 % ab 60'500, sinkende Skala ab 10'100 mit 5.371 % (linear angenähert), Mindestbeitrag 530 (bei Nebenerwerb
der tiefste Satz), Nebenerwerb bis 2'500 nur auf Wunsch –, Steuern mit eurem Tarif auf dem Gewinn nach AHV, was
bleibt, und ohne Pensionskasse die «grosse» Säule 3a (20 % des Erwerbseinkommens, höchstens 36'288) mit der
Steuerersparnis. Hinweise zu Anmeldung, provisorischen Beiträgen, UVG, Taggeld und freiwilliger BVG-Versicherung.
Werte unter `kennzahlen` (z. B. `ahv_satz`, `dreia_gross`) übersteuerbar.

## Wohnen

Tragbarkeit nach Bankenpraxis (Mieteinnahmen zu 80 %), Belehnung, maximal tragbarer Preis, effektive Kosten,
Wirkung des Wegfalls des Eigenmietwerts ab 2029 und – mit Fälligkeit der Hypothek – das **Amortisations-Szenario**:
heute liquide Mittel (ohne die Arten unter `wohnen.nicht_antasten`) + Sparen bis zur Fälligkeit + verpfändete
3a/3b − Steuer beim Bezug − geplante PK-Einkäufe (nach Steuerersparnis) − Notreserve, verglichen mit Ziel- und
Maximal-Amortisation.

### Amortisationsstrategie

Varianten von heute bis zur ersten Pensionierung, Jahr für Jahr gleich gerechnet:

| Variante | Vorgehen |
|---|---|
| Nicht (direkt) amortisieren | Hypothek bleibt bis auf die verpfändete 3a/3b, Geld bleibt angelegt |
| Ziel bei Fälligkeit | `wohnen.amortisation_ziel` bei der nächsten Fälligkeit |
| Maximum bei Fälligkeit | so viel wie möglich (höchstens `amortisation_max`), Notreserve bleibt |
| Fälligkeit + jährlich | Ziel bei Fälligkeit, danach jedes Jahr die Hälfte des Sparens (braucht eine flexible Tranche) |
| Nur was im Alter nötig ist | direkt nur, was für die Tragbarkeit nach der Pensionierung nötig ist (mit `verpfaendet_aufloesen: pension` als «Indirekt, tragbar im Alter»: die verpfändete 3a/3b amortisiert erst bei der Pensionierung) |

Verpfändete 3a/3b (`wohnen.verpfaendet`): Mit `wohnen.verpfaendet_aufloesen: faelligkeit` (Standard) werden sie bei der
Fälligkeit der Hypothek aufgelöst und amortisieren in allen Varianten gleich – Guthaben mit Rendite plus Beiträge bis
zur Fälligkeit, minus `steuer_bezug_verpfaendet`; das Geld kommt nicht aus der Liquidität. `pension`: erst im Alter.

Pro Variante: amortisierter Betrag, Hypothek bei der Pensionierung, Zinsen nach Steuern, Vorteil gegenüber «nicht
amortisieren» – einmal mit sicher angelegtem Geld (`anlage.zins_sicher`, versteuert), einmal mit Wertschriften
(Rendite des Anlagerisikos, ⅓ als steuerbarer Ertrag) –, Tragbarkeit im Alter (kalkulatorischer Zins und 1 %
Nebenkosten im Verhältnis zu Renten und 80 % der Mieteinnahmen) und tiefste Liquidität gegenüber der Notreserve;
Diagramm der Hypothek über die Zeit. Schuldzinsen sind bis zum Wegfall des Eigenmietwerts (1.1.2029) voll abziehbar,
danach nur noch für den vermieteten Teil. Festhypotheken werden nur bei Fälligkeit (danach alle 5 Jahre angenommen)
amortisiert. Markiert sind die Variante, die bei sicherer Anlage vorne liegt, und die mit Wertschriften – jeweils
unter denen, die die Notreserve halten und im Alter tragbar sind. «i» an Kennzahlen, Varianten und Spalten erklärt
die Rechnung.

### Amortisation bei Fälligkeit: Höhe im Vergleich

Tabelle auf der Seite Wohnen: direkte Amortisation bei der Fälligkeit in Schritten von CHF 100'000, jeweils mit der
verpfändeten 3a/3b, Resthypothek, Zinsen pro Jahr, Steuerersparnis durch den Zinsabzug (nach dem Wegfall des
Eigenmietwerts nur der vermietete Teil), Netto-Zinskosten, Restliquidität (freie Konten plus Sparen bis zur
Fälligkeit, minus geplante PK-Einkäufe), Ertrag und Ertrag nach Steuern (⅓ steuerbar), Vorteil gegenüber «keine
direkte Amortisation» und Belehnung – für das erste volle Jahr nach der Fälligkeit. Hypothekarzins und Anlageertrag
sind frei wählbar («Aktualisieren», gespeichert als `wohnen.vergleich_zins` und `vergleich_ertrag`; 0 = Zins unter
Wohnen bzw. konservative Rendite). Im Konkubinat amortisiert jede Person gleich viel aus eigenem Geld: Die Tabelle
zeigt die Liquidität und die verpfändete Vorsorge pro Person (Zuordnung über den Namen des Vertrags) und markiert
Beträge, deren Hälfte die Liquidität einer Person (abzüglich ihres Anteils an der Notreserve) übersteigt.

- **Grenzsteuersatz:** im Jahr nach der Fälligkeit, nachdem die für dieses Jahr geplanten PK-Einkäufe abgezogen sind
  (`personen[].pk.einkauf_geplant`). Im Konkubinat pro Person: Die Zinsen tragen beide je zur Hälfte, den Ertrag
  versteuert, wem das Geld gehört. Ein Hinweis nennt die verwendeten Sätze.
- **Markierung:** «vorne» bei der besten Höhe, die beide Personen tragen können; ändern CHF 100'000 mehr oder weniger
  das Ergebnis um weniger als 0.1 % pro Jahr, steht «praktisch gleich» – dann entscheiden Sicherheit und
  Flexibilität.
- **Hinweise:** Fragen an die Bank zu den verpfändeten Policen (prämienfrei stellen, Rückkaufswert,
  Begünstigung, Todesfallschutz) und – bei indirekter Amortisation – ein neues 3a-Konto nach der Auflösung, damit
  der Steuerabzug weiterläuft.

### Zinsrisiko bei der Verlängerung

Teil «Zinsrisiko» unter Wohnen: Was halten Budget und Tragbarkeit bei der Fälligkeit (`wohnen.hypothek_faellig`)
aus? Für 2, 3, 4, 5 und 6 % je ohne zusätzliche und mit der grössten möglichen direkten Amortisation (aus dem Vergleich
bei Fälligkeit): Resthypothek, Zinsen nach Steuern (nach dem Wegfall des Eigenmietwerts nur noch der vermietete Anteil
abziehbar), Mehrkosten pro Monat gegenüber heute inklusive übriger Wirkung des Systemwechsels, was vom geplanten Sparen
(`sparen_monat`) bleibt und die Tragbarkeit mit heutigen Löhnen und 1 % Unterhalt. Die **Schmerzgrenze** ist der
Zins, bei dem das Sparen auf null fällt; Hinweise, ab welchem Zins die Tragbarkeit über der Grenze liegt und wie sich
das Risiko absichern lässt.

### Umzug

Reiter «Umzug» unter Wohnen: Gemeinden im gleichen Kanton (`umzug.gemeinden`: name, steuerfuss in % der
Staatssteuer, region, wohnkosten pro Monat, arbeitsweg_km) gegenüber heute (`umzug.wohnkosten_heute`,
`arbeitsweg_km_heute`). Steuern: die heutige Staats- und Gemeindesteuer jeder Steuereinheit wird mit dem heutigen
Gemeindesteuerfuss (Einstellungen → Steuern) aufgeteilt und mit dem neuen Fuss gerechnet. Krankenkasse:
Grundversicherung mit gleicher Franchise und gleichem Modell in der Prämienregion (Prämien des Kantons müssen geladen
sein). Arbeitsweg: km × 2 × `arbeitstage` (220) × `km_kosten` (0.70). Nicht gerechnet: Vermögens- und
Liegenschaftssteuer, Handänderung, Umzugskosten, Kantonswechsel.

### Teilweise vermietet und Miteigentum

| Einstellung | Bedeutung |
|---|---|
| Wohnen → Eigenmietwert Staat | Eigenmietwert der **ganzen** Liegenschaft, wie wenn alles selbst bewohnt wäre |
| Wohnen → Eigenmietwert Bund | 0 = Staat × Kantonsfaktor (BL: 1,2); sonst eigener Wert |
| Wohnen → Zimmer / davon dauernd nicht genutzt | Unternutzungsabzug: Eigenmietwert × ungenutzte Zimmer ÷ (Zimmer + 2 Nebenräume beim Haus bzw. + 1 bei Stockwerkeigentum) |
| Wohnen → Selbstnutzung seit | Datum für die Steuererklärung |
| Wohnen → Vermieteter Anteil % | z. B. 38 für eine Einliegerwohnung; der Eigenmietwert gilt nur für den Rest (62 %) |
| Wohnen → Mieteinnahmen/Jahr | brutto für die ganze Liegenschaft |
| Person → Anteil an der Liegenschaft % | Eigentumsanteil für getrennte Erklärungen (Konkubinat, Miteigentum); 0 = Rest zu gleichen Teilen |

Beispiel: Eigenmietwert 40'000, 38 % vermietet, Mieteinnahmen 29'760, Miteigentum je 50 % → jede Person deklariert
Eigenmietwert 12'400 (40'000 × 62 % × 50 %), Mieteinnahmen 14'880 und die Hälfte der Schuldzinsen; die
Unterhaltspauschale gilt auf Eigenmietwert und Mieteinnahmen (ohne überwälzte Nebenkosten): Bund 10 % bei Gebäuden bis
10 Jahre, sonst 20 %; BL Staat 20 % bzw. 25 %; ohne Baujahr gilt «älter als 10 Jahre». Staat und Bund werden getrennt
gerechnet (eigener Eigenmietwert und eigene Pauschale).

Unternutzung gilt nur für Zimmer, die dauernd nicht genutzt werden – nicht für Gäste-, Arbeits- oder Bastelzimmer,
nicht für Zimmer, die für ausgezogene Kinder bereitgehalten werden, und nicht für Ferien- und Zweitwohnungen; den
Nachweis erbringt die steuerpflichtige Person.
Die Seite Wohnen zeigt das heute und ab 2029: Für den vermieteten Teil bleiben Mieteinnahmen steuerbar und
Unterhalt abziehbar, Schuldzinsen nur noch im Verhältnis der vermieteten Liegenschaft zum Gesamtvermögen. Die
Steuererklärungs-Checkliste und der Nachlass rechnen mit denselben Anteilen. Beim Übernehmen aus einem
Steuerdokument rechnet die App den deklarierten Eigenmietwert und Mietertrag auf die ganze Liegenschaft hoch.

## Vermögen

Konten mit Art (Bank, Wertschriften, Krypto, Säule 3a, Vorsorge 3b, Immobilie, Fahrzeug, Hypothek, Kredit,
Kindersparen, Sonstiges) und Person – auch ein Kind (siehe [Sparen für die Kinder](#sparen-für-die-kinder)).

| Kennzahl | Was zählt |
|---|---|
| Nettovermögen | alle Konten, Schulden negativ |
| Frei verfügbar | ohne Immobilie, Hypothek, Säule 3a und Vorsorge 3b |
| Gebundene Vorsorge | Säule 3a und Vorsorge 3b (Policen, verpfändet) |
| freies Vermögen der Pensionsplanung (Pensionslücke, Finanzplan) | ohne Immobilie, Hypothek und Säule 3a – die 3a kommt über das 3a-Modell bei der Pensionierung dazu; 3b-Policen laufen typischerweise bis dahin und zählen mit |

**Vermögen pro Person.** Direkt unter den Kennzahlen zeigt ein gestapelter Balken je Person und für «gemeinsam», was
wem gehört – aufgeteilt in Konten, Wertschriften, Säule 3a, Vorsorge 3b, Immobilie, Fahrzeug und Sonstiges, Hypothek
und Kredite abgezogen. Die Zuordnung kommt aus der Person des Kontos (Konten ohne Person zählen als gemeinsam; ein
Hinweis nennt sie). Hell daneben steht das Pensionskassen-Guthaben aus den Einstellungen: Es gehört der Person, zählt
aber nicht zum Nettovermögen. Bei zwei Personen rechnet die Karte zusätzlich aus, wie viel jede hat, wenn das
Gemeinsame je zur Hälfte geteilt wird – als Anhaltspunkt für Nachlass und Lebensereignisse.

**Säule 3a.** Jedes 3a-Konto bzw. 3a-Depot als Konto der Art «Säule 3a» mit Person erfassen – von Hand, per
Bank-Import (VIAC, frankly, finpension sowie Konten mit «3a» oder «Vorsorgekonto» im Namen werden erkannt) oder aus
einem 3a-Auszug unter Vorsorge («3a-Konto unter Vermögen»). Hat eine Person 3a-Konten, führt die App Guthaben, Anzahl
und Anteile der Konten in den Einstellungen nach (`personen[].saeule3a.guthaben`, `.konten`, `.anteile`); der Wert in
den Einstellungen gilt nur ohne 3a-Konten. Die Karte «Säule 3a» zeigt die Konten je Person und den geplanten Bezug:
ein Konto pro Jahr, frühestens 5 Jahre vor dem Referenzalter, das grösste im Pensionsjahr; die Kapitalbezugssteuer
rechnet gestaffelt im Verhältnis der Kontostände. Personen mit 3a-Guthaben nur in den Einstellungen legen es mit
«Als 3a-Konto anlegen» als Konto an. Bis 0.40 als «Vorsorge» importierte 3a-Konten werden beim Update einmalig
umgestellt. Die 3a erscheint nicht im Vermögen der Steuererklärung und fällt nicht in den Nachlass (Begünstigung).
**Sparkonten mit Bezugslimite.** Auf der Kontoseite (Konto anklicken → «Sparkonto: Bezugslimite und Kündigung»)
pro Bankkonto erfassen, wie viel ohne Kündigung bezogen werden kann (pro Kalenderjahr oder Monat, in der
Kontowährung; 0 = ohne Limite), die Kündigungsfrist für mehr und eine allfällige Rückzugskommission. Die Kontenliste
zeigt die Limite. Damit rechnen: der Anlage-Check (Hinweis, wenn die Notreserve nicht sofort verfügbar ist) und Sparen &
Anlegen («Jetzt vom Konto» nur, soweit ohne Kündigung beziehbar; der Rest mit Hinweis auf die Frist).

**Anlage-Check.** Teilt das Finanzvermögen (Konten, Depot, Krypto, Übriges) in Töpfe: Notreserve (`wohnen.reserve`,
sonst ein halber Jahresbedarf), Amortisation bei Fälligkeit (Ziel bzw. Maximum, soweit nicht aus Sparen und
verpfändeter Vorsorge gedeckt; sicher und terminiert anlegen), geplante PK-Einkäufe und den langfristigen Topf mit
Aktienquote nach Risikoprofil (tief 25 %, mittel 50 %, hoch 75 %; Renditeannahmen 2 / 3,5 / 5 %). Dazu der Anteil auf
Konten, in Aktien und Krypto (Richtwert höchstens 5 %), der mögliche Mehrertrag pro Jahr und bis zur Pensionierung,
Hinweise zu Klumpenrisiko (Arbeitgeberaktien) und Hypothekarzins. Risikoprofil und Zinsen auf der Karte einstellbar
(`anlage`). Keine Produktempfehlungen.

## Solaranlage und vZEV

Die Seite **Solar & vZEV** verbindet die Finanzplanung mit der vZEV-App. Diese schreibt ihre Kennzahlen als Sensoren
nach Home Assistant; die Finanz-App liest einmal am Tag (oder mit «Werte aus der vZEV-App holen»)
`sensor.vzev_wertschoepfung_jahr` (Attribute Verkauf an Mieter, Eigenverbrauch, Einspeisung), `_produktion_jahr`,
`_offene_rechnungen` und `_ueberfaellig` und speichert sie. Gilt das Vorjahr als abgeschlossen (Stand im Dezember),
rechnet sie damit, sonst mit dem laufenden Jahr, hochgerechnet mit der typischen Monatsverteilung der Produktion. Die
Jahreswerte landen zusätzlich unter `solar.werte_vzev`. Ohne vZEV-App die Jahreswerte von Hand eintragen.

Angaben unter `solar`: Investition, Jahr, Förderung (Einmalvergütung), Leistung, Unterhalt (Standard 1 % der Investition
pro Jahr), Lebensdauer (25 Jahre), eigene Stromkosten, Wechselrichter und Batterie (Jahr, Kosten), Präfix der Sensoren,
ob das Gebäude bei Auftrag schon mindestens zwei volle Jahre stand.

| Wo | Was |
|---|---|
| Solar & vZEV | Ertrag pro Jahr (Mieter, Eigenverbrauch, Einspeisung − Unterhalt − Steuern zum Grenzsteuersatz), Investition minus Förderung minus Steuerersparnis, Jahre bis zur Amortisation, Rendite (interner Zinsfuss über die Lebensdauer, 0,5 % weniger Leistung pro Jahr), offene Rechnungen |
| Steuern | Kanton BL: Investition an bestehenden Gebäuden zu 100 % abziehbar wie Unterhalt (nur effektive Kosten; Förderung mindert; Übertrag auf zwei Folgejahre); Einspeisung netto (Vergütung − privater Strombezug) unter «Übrige Einkünfte»; Verkauf an Mieter als Einkommen gerechnet (Einordnung mit der Steuerverwaltung klären) |
| Steuererklärung | Punkte «Stromverkauf und Einspeisung» (mit Werten) und im Investitionsjahr «Solaranlage als Energiesparmassnahme» |
| Wohnen | Module (Lebensdauer der Anlage, Standard 25 Jahre), Wechselrichter (12 Jahre) und Batterie (12 Jahre) in der Erneuerungsplanung |
| Finanzplan | Verkauf und Einspeisung nach Unterhalt und Steuern ab der Pensionierung als Einnahme, solange die Anlage läuft; nach der Lebensdauer fällt der Ertrag samt tieferer Stromkosten weg |
| Erinnerungen | Januar–März: vZEV-Jahresabrechnung für die Steuererklärung; überfällige Rechnungen der Mieter |

## Fahrzeuge

Reiter **Fahrzeuge** unter Wohnen: pro Auto Name, Antrieb, Halter/in, erste Inverkehrsetzung, Kaufdatum
und -preis, Kilometer pro Jahr, Verbrauch, Gesamtgewicht, Parkplatz, Versicherung, Finanzierung (gekauft oder Leasing
mit Rate und Ende) und Ersatz (Jahr, Preis). Gespeichert unter `fahrzeuge[]`.

| Was | Wie gerechnet |
|---|---|
| Verkehrswert | eigener Wert (z. B. Eurotax) mit Datum, sonst Schätzung: −25 % im ersten Jahr, dann −15 % pro Jahr; Leasingfahrzeuge 0 |
| Vermögen | gekaufte Fahrzeuge als Konto der Art «Fahrzeug», Wert monatlich nachgeführt – zählt zum Nettovermögen und zur Steuererklärung (Motorfahrzeuge sind steuerbar, Hausrat nicht), nicht zum freien Vermögen |
| Kosten pro Jahr | Wertverlust bzw. Leasingrate, Versicherung (eigene Angabe, sonst Motorfahrzeug-Policen), Verkehrssteuer (BL CHF 0.289846 pro kg Gesamtgewicht, sonst Schätzung 500 oder eigene Angabe), Vignette 40, Parkplatz, Energie (Benzin 1.71/l, Diesel 1.80/l, Strom 0.28/kWh), Unterhalt und Reifen (7 Rp./km, elektrisch 5 Rp./km, Schätzung) |
| Vergleich | TCS-Musterauto 2026: Kaufpreis 45'000, 74 Rappen pro km (Fixkosten 6'977, variable Kosten 4'135 pro Jahr bei 15'000 km); dazu «Mobilität» aus dem Budget |
| Ersatz | Jahr (Standard: Leasingende bzw. 12 Jahre nach der ersten Inverkehrsetzung) und Preis abzüglich Restwert – als Lebensziel im Finanzplan und unter Sparen & Anlegen (abschaltbar) |
| Erinnerungen | MFK (nach 5, dann 3, danach alle 2 Jahre) 90 Tage vorher, Leasingende 6 Monate vorher, Vignette im Dezember; Service, Reifenwechsel, Reifendruck, Garantieende und einzelne Arbeiten laut Wartungsplan (siehe unten) |

### Wartung

Pro Fahrzeug unter «Angaben bearbeiten»: Marke und Modell, Kilometerstand (mit Datum), letzter Service (Datum und
Kilometerstand), eigene Serviceintervalle, Reifen (Sommer/Winter oder Ganzjahr), Garantie.

| Was | Woher |
|---|---|
| Wartungsplan | eigene Intervalle → Online-Abfrage (KI, zum Prüfen markiert) → eingebauter Plan des Modells mit Quelle (Kia EV3: Inspektion alle 24 Monate bzw. 30'000 km, Bremsflüssigkeit 24 Monate, Innenraumfilter 30'000 km, Kühlmittel erstmals nach 120 Monaten bzw. 180'000 km, eCall-Batterie 4 Jahre; Garantie 7 Jahre bzw. 150'000 km) → typisch je Antrieb (elektrisch 24 Monate/30'000 km, Benzin und Diesel 12 Monate/20'000 km, Hybrid 12 Monate/15'000 km) |
| Kilometerstand und Fahrleistung | Sensor (gemessen ab 30 Tagen Verlauf) vor eigener Angabe (bis heute fortgeschrieben) |
| nächster Service | früheres von Zeit (Monate nach dem letzten Service bzw. der Inverkehrsetzung) und Kilometern (km bis Service vom Fahrzeug bzw. Intervall minus gefahrene km, umgerechnet mit der Fahrleistung); Termin bzw. Tage bis Service vom Fahrzeug haben Vorrang |
| Reifen | Winterreifen fällig 31.10., Sommerreifen 30.4. (Faustregel «von O bis O»); die Erinnerung erscheint zwei Wochen vor Monatsbeginn und bleibt bis «erledigt» sichtbar (Winter bis 31.12., Sommer bis 31.5.); Profil 4 bzw. 3 mm empfohlen |

**Wartungsplan online abfragen:** Für Modelle ohne eingebauten Plan fragt die App über die KI-Aufgabe von Home
Assistant (Einstellungen → KI) nach Serviceintervall, Arbeiten, Garantie und Quelle. Das Ergebnis steht unter
`fahrzeuge[].wartung` und bleibt markiert, bis es mit «Stimmt» bestätigt oder verworfen wird. Hersteller bieten für
Wartungspläne keine offene Schnittstelle; aktuelle Werte des eigenen Autos liefert die Herstellerintegration in Home
Assistant (z. B. Kia Connect: «Next Service Distance»).

**Sensoren aus Home Assistant:** «In Home Assistant suchen» fragt über die Template-API alle Sensoren ab, die zu einem
Gerät gehören und nach Kilometern, Service, Inspektion oder Reifen aussehen. Ein Gerät mit Kilometerzähler (odometer,
mileage, Kilometerstand) gilt als Fahrzeug; der Vorschlag zum Verknüpfen passt Name bzw. Modell an. Erkannte Rollen:
`km`, `service_km` (z. B. «Next Service Distance», «service inspection distance»), `service_tage`, `service_datum`,
`reifendruck` (Binärsensor). «Last Service …» wird übergangen. Nach dem Verknüpfen (`fahrzeuge[].geraet`,
`fahrzeuge[].sensoren`) liest die App die Werte einmal am Tag (Tabelle `fahrzeug_werte`); Meilen werden in km
umgerechnet. Fehlende Sensoren lassen sich im YAML-Editor ergänzen.

## Sparen und Anlegen

Die Seite **Sparen & Anlegen** führt Anlage-Check, Vorsorge, Steuern und Finanzplan zu einer Reihenfolge zusammen –
eine übliche Faustregel mit den eigenen Zahlen, keine Anlageberatung:

| Schritt | Was die App rechnet |
|---|---|
| 1. Notreserve | Lücke zur Reserve (`wohnen.reserve`, sonst halber Jahresbedarf), über 12 Monate auffüllen |
| 2. Teure Schulden | Konten der Art «Kredit» (Konsumkredit, Leasing), zuerst tilgen |
| 3. Säule 3a | Was dieses Jahr pro erwerbstätige Person noch offen ist, mit der Steuerersparnis; im Sparplan das Maximum pro Monat |
| 4. Zweckgebunden | fehlender Betrag für die Amortisation bis zur Fälligkeit und Lebensziele (Finanzplan) bis zum Zieljahr |
| 5. PK-Einkauf | Potenzial, Steuerersparnis auf einem Beispielbetrag; lohnt sich meist ab 25 % Grenzsteuersatz; 3 Jahre Sperrfrist für Kapitalbezug und WEF |
| 6. Langfristig | Rest, mit der Aktienquote des Risikoprofils |

- **Jetzt vom Konto:** Geld über Notreserve und zweckgebundenem Betrag wird in derselben Reihenfolge eingesetzt
  (Kredit tilgen, 3a dieses Jahr, Ziele zurücklegen, der Rest langfristig).
- **Sparplan pro Monat:** verteilt das Sparpotenzial (`personen[].sparen_monat`) auf die Schritte; reicht es für
  1–4 nicht, steht der fehlende Betrag als Hinweis.
- **Aufteilung Soll-Ist:** langfristiger Topf (Konten und Depot ohne Reserve und Zweck, plus Krypto) – Aktien gegen
  das Ziel und welche Anlageklasse beim nächsten Kauf dran ist (ausgleichen über Käufe statt Verkäufe). Mit
  Wertschriften-Positionen auch der Schweiz-Anteil am Depot (üblich rund 20–40 %).
- **Produktarten** pro Topf und worauf zu achten ist (Kosten, Einlagensicherung, Laufzeit, Steuern) – keine Produkte
  oder Anbieter. Fonds mit Kosten über 0,5 % pro Jahr aus den Wertschriften werden aufgelistet.

Saldi von Hand, als eigene Liste oder per **Bank-Import**; ein Saldo pro Konto und Tag, neuere ersetzen ältere.

**Konto verwalten:** Kontoname in der Liste anklicken (oder «Verwalten»).

| Was | Wie |
|---|---|
| Name, Art, Person, Währung, Notiz | Karte «Konto» → Speichern; beim Umbenennen wandern die Budget-Buchungen mit |
| Saldo korrigieren | in der Tabelle «Saldi» Datum oder Betrag ändern → Änderungen speichern |
| Saldo löschen | Kästchen ankreuzen → Ausgewählte löschen |
| Saldo nachtragen | letzte Zeile «neu» ausfüllen → Änderungen speichern |
| doppelte Konten | «Zusammenführen» ins richtige Konto: Saldi und Buchungen wandern mit (am selben Tag gilt das Zielkonto, gleiche Buchungen zählen einmal) |
| Konto geschlossen | «Als aufgelöst markieren»: Saldo 0 ab dem Datum, Verlauf bleibt, Konto steht eingeklappt unter «Aufgelöste Konten» |
| Konto löschen | auf der Kontoseite oder mehrere per Kästchen in der Liste – löscht Saldi und Buchungen |

**Bank-Import.** Kontoauszug im E-Banking als CSV exportieren (Raiffeisen, UBS, ZKB, PostFinance, Kantonalbanken,
Migros Bank, neon, Yuh u. a.) und unter «Vermögen → Bank-Import» hochladen oder als `bank*.csv` bzw. `konto*.csv` in den
Import-Ordner legen. Die App erkennt Kodierung, Trennzeichen, Vorspann-Zeilen, IBAN, Bank und die Spalten (Datum,
Saldo, Betrag oder Gutschrift/Belastung) und übernimmt den letzten Saldo jedes Monats. Der Kontoname entsteht
automatisch (z. B. «Raiffeisen …7890») oder wird angegeben. Fehlt die Saldo-Spalte, den heutigen Kontostand als
Endsaldo angeben; die App rechnet die Monatssaldi aus den Beträgen zurück. Hypotheken und Kredite zählen
negativ. Das freie Vermögen der Pensionsplanung (siehe oben) fliesst in den Kapitalverzehr im Ruhestand.

**camt.053 (ISO 20022).** Genauer als CSV ist der Export im Bankformat camt.053 (im E-Banking meist unter «Export»
bzw. «Kontoauszug als XML/camt», oft mehrere Tagesauszüge als ZIP). Die App liest XML und ZIP direkt (auch camt.052
und camt.054, alle Versionen): Buchungsdatum, Betrag mit Soll/Haben, Gegenpartei und Mitteilung pro Buchung,
Sammelaufträge aufgeteilt in Einzelzahlungen, vorgemerkte Buchungen nicht gezählt, doppelte Tagesauszüge nur einmal.
Die Monatssaldi kommen aus dem Schlusssaldo. Im Import-Ordner als `bank*.xml`, `konto*.zip` oder `camt*.zip`.

### Wertschriften pro Position

Mit dem E-Steuerauszug (XML) kommen die Titel jedes Depots mit Stückzahl, Kurs und Wert per 31.12. dazu; sonst eine
eigene Liste unter «Vermögen → Wertschriften» bzw. als `depot*.csv` im Import-Ordner
(`Datum;Depot;ISIN;Name;Kategorie;Währung;Menge;Kurs;Wert CHF`, Kategorie z. B. SHARE, FUND, BOND).

| Anzeige | Wie |
|---|---|
| Aufteilung | nach Anlageklasse (Aktien, Obligationen, Immobilien, Rohstoffe, Geldmarkt), Region und Währung; bei Fonds aus dem Namen geschätzt («World», «Emerging», «SPI», «Bond» …) |
| Rendite | Wertänderung plus Erträge gegenüber dem Vorjahres-Stichtag, nur bei gleicher Stückzahl |
| Kosten | laufende Fondskosten (TER) pro ISIN eintragen (`wertschriften.ter`); Einzeltitel ohne Fondskosten |
| Hinweise | Einzeltitel über 10 %, mehr als 60 % Fremdwährung oder Schweiz, Fonds ohne TER, Kosten über 0,6 % |

Mit Positionen rechnet der Anlage-Check mit der echten Aktienquote statt mit dem ganzen Depot. Kurse in Echtzeit
gibt es nicht – Stand ist der Stichtag des Imports.

## Budget und Cashflow

Der Bank-Import (Seite Budget, Vermögen oder Import-Ordner) speichert neben den Monatssaldi die einzelnen Buchungen;
ein erneuter Import desselben Auszugs fügt nichts doppelt ein. Am besten 12 Monate aller Konten importieren, über die
Einnahmen und Ausgaben laufen.

- **Kategorien** über Stichworte im Buchungstext: Lohn, Wohnen (Hypothek, Miete, Energie, Gebühren), Krankenkasse,
  Versicherungen, Steuern, Lebensmittel, Mobilität, Kinder und Betreuung, Gesundheit, Telekom und Abos, Einkäufe,
  Freizeit und Ferien, Bargeld, Kreditkarte, Spenden, Gebühren. Eigene Regeln (`budget.regeln`: Stichwort →
  Kategorie) gehen vor; häufige Buchungen ohne Kategorie lassen sich direkt zuordnen.
- **Umbuchungen** zwischen eigenen Konten (Stichwort oder gleicher Betrag mit Gegenbuchung auf einem anderen Konto
  innert 4 Tagen) zählen nicht. Einzahlungen in 3a, PK-Einkauf und Depot zählen als **Sparen**.
- **Auswertung** über die letzten vollständigen Monate (höchstens 12): Einnahmen, Ausgaben und Ersparnis pro Monat,
  Sparquote, Ausgaben nach Kategorie und Monat. Hinweise, wenn weniger oder mehr gespart wird als in der Planung
  (`personen[].sparen_monat`) oder die heutigen Ausgaben über dem Bedarf im Ruhestand liegen. «Als Sparpotenzial
  übernehmen» verteilt den gesparten Betrag nach Bruttolohn auf die Personen.
- Ampel: grün = gespart wie geplant, gelb = weniger als 90 % des Plans oder unter 6 Monaten Daten, rot = mehr
  ausgegeben als eingenommen.
- **Wiederkehrende Zahlungen:** gleiche Gegenpartei, fester Betrag und regelmässiger Abstand (wöchentlich bis
  jährlich; mindestens 4 wöchentliche, 3 monatliche bzw. vierteljährliche oder 2 halbjährliche bzw. jährliche
  Zahlungen). Liste mit Rhythmus, letztem Betrag, Betrag pro Jahr und nächster Belastung; Preisänderungen seit der
  letzten Zahlung sind markiert, passende Versicherungsverträge verknüpft. Einkäufe mit schwankenden Beträgen und
  Umbuchungen zählen nicht; Zahlungen, die seit mehr als zwei Perioden fehlen, gelten als beendet.
- **Vergleich mit Schweizer Haushalten:** Ausgaben pro Kategorie (Mittel pro Monat der importierten Monate) neben dem
  Mittel von zwei Vergleichsgruppen aus der Haushaltsbudgeterhebung des BFS (2020–2021): gleicher Haushaltstyp
  (allein bzw. Paar unter oder ab 65, Paar mit Kindern, Einelternhaushalt – aus Personen, Alter und Kindern) und gleiche
  Einkommensklasse (Fünftel des Bruttoeinkommens, aus `lohn_brutto`). Gelb ab 25 %, rot ab 50 % über dem Mittel beider
  Gruppen; Hinweise, wenn eine Kategorie über 30 % und mindestens CHF 100 über beiden Gruppen liegt (oder deutlich
  darunter – dann fehlen oft Buchungen). Dazu die Sparquote. Nicht verglichen: Kinder und Betreuung, Bargeld,
  Kreditkarte und Buchungen ohne Kategorie. Die BFS-Werte sind in der App eingebaut, es geht nichts ins Internet.
  Ohne Buchungen zeigt die Karte die Vergleichswerte trotzdem – mit dem, was die Planung schon kennt (Steuern,
  Krankenkassenprämien, Wohnkosten bei Wohneigentum, Sparquote aus dem Sparpotenzial).

  | App-Kategorie | BFS-Positionen |
  |---|---|
  | Wohnen | Wohnen und Energie |
  | Lebensmittel | Nahrungsmittel und alkoholfreie Getränke, alkoholische Getränke und Tabak |
  | Mobilität | Verkehr |
  | Freizeit und Ferien | Unterhaltung, Erholung und Kultur; Gast- und Beherbergungsstätten |
  | Einkäufe | Bekleidung und Schuhe; Wohnungseinrichtung und Haushaltsführung; andere Waren und Dienstleistungen |
  | Telekom und Abos | Nachrichtenübermittlung |
  | Krankenkasse | Prämien Grund- und Zusatzversicherung |
  | Steuern, Gesundheit, Versicherungen, Spenden, Gebühren | gleichnamige Positionen |


### Liquidität 12 Monate

Reiter unter Budget: der Kontostand der Bankkonten Monat für Monat über die nächsten 12 Monate.

- **Start:** heutige Saldi der Konten der Art «Bank» (unter Vermögen).
- **Laufend:** Einnahmen, laufende Ausgaben und Sparen aus den Buchungen (ab 3 Monaten mit Lohn) – Einnahmen pro
  Kalendermonat, wenn 12 Monate vorliegen, damit 13. Monatslohn und Bonus im richtigen Monat erscheinen. Ohne
  Buchungen gilt das Sparpotenzial der Einstellungen als Überschuss vor den grossen Posten.
- **Grosse Posten im Monat, in dem sie anfallen** (und aus dem Durchschnitt herausgenommen): offene Steuern laut
  «Steuern bezahlen» (auf einmal oder in Monatsraten), Rechnungen, die nicht monatlich kommen (aus den Buchungen
  erkannt), Versicherungsprämien ohne erkannte Buchung (jährlich im Monat des Vertragsbeginns), Verkehrssteuer
  (Januar angenommen), Vignette und MFK der Fahrzeuge, geplante PK-Einkäufe, 3a im Dezember (wenn die Buchungen
  keine Einzahlungen zeigen) und Lebensziele (mit `monat` im richtigen Monat, sonst Juli).
- **Ergebnis:** Diagramm mit Notreserve, Tiefpunkt, Tabelle pro Monat und der Betrag, der pro Monat für Steuern und
  grosse Rechnungen auf ein separates Konto gehört. Erinnerung, wenn der Stand in den nächsten drei Monaten unter
  null oder unter die halbe Notreserve fällt.

## Versicherungen

Policen als PDF (mehrere gleichzeitig) oder als CSV-Liste (`Versicherung;Anbieter;Betrag;Person;Summe;Notiz`). Die
Sparte wird aus Text bzw. Bezeichnung erkannt; jedes Feld lässt sich auf der Vertragsseite korrigieren.

- **Deckungscheck:** Grundversicherung pro Person und Kind, Privathaftpflicht, Hausrat, Gebäude (kantonal + privat
  ist üblich), Todesfallsumme gegenüber Hypothek und Kindern, Doppelversicherungen, Unfall in der Grundversicherung
  bei Angestellten, Franchise, Sparversicherungen, Erwerbsunfähigkeit
- **Kündigungstermine:** Grundversicherung bis 30. November auf 1. Januar, sonst auf Ablauf bzw. nach 3 Jahren
  (Art. 35a VVG). Kantonale Gebäudeversicherungen (z. B. BGV, GVZ, GVB, AGV) werden am Briefkopf erkannt und sind als
  obligatorisch und nicht kündbar vermerkt – für sie gibt es keinen Kündigungstermin
- **Krankenkasse: Franchise und Modell:** Pro Person und Kind Prämie pro Monat, Franchise, erwartete
  Gesundheitskosten (was die Grundversicherung bezahlt), Modell und Unfalldeckung eintragen (vorbelegt aus den
  KVG-Policen). Gesamtkosten = Prämie + Franchise + 10 % Selbstbehalt (höchstens 700, Kinder 350). Ohne eigene Offerten
  schätzt die App die Prämien anderer Franchisen mit dem gesetzlichen Höchstrabatt (70 % des Risikounterschieds,
  höchstens 50 % der Prämie). Ergebnis: optimale Franchise, Ersparnis, Kosten bei 0 bis 10'000 Franken
  Gesundheitskosten, ab welchen Kosten die tiefste Franchise lohnt, Hinweise zu Hausarzt/Telmed (`rabatt_modell`) und
  Unfall sistieren. Eigene Offerten unter `krankenkasse.personen[].angebote` (`{2500: 380.50}`). Wechsel bis 30. November.
- **Alle Kassen im Vergleich:** Mit «Prämien … vom BAG laden» holt die App die offiziellen Prämien aller Kassen
  (Datei Prämien_CH.csv von opendata.swiss, rund 25 MB; behalten werden nur die Prämien des Wohnkantons). Ohne
  Internet die Datei hochladen oder als `praemien*.csv` in den Import-Ordner legen. Pro Person: die fünf günstigsten
  Angebote über alle Modelle und Franchisen nach Gesamtkosten (Prämie + Franchise + Selbstbehalt bei den erwarteten
  Gesundheitskosten), das günstigste bei gleichem Modell und gleicher Franchise, die günstigste Variante bei der
  eigenen Kasse und die Ersparnis gegenüber heute. Prämienregion aus der KVG-Police oder unter Einstellungen
  (`krankenkasse.region`); Altersklasse (Kind, 19–25, ab 26) aus dem Geburtsdatum im Prämienjahr. Spalte
  «Höchstens» = Prämie + volle Franchise + maximaler Selbstbehalt. Liegt die erfasste Prämie über dem, was die
  Grundversicherung mit derselben Franchise laut BAG kostet (bei der eigenen Kasse bzw. höchstens), weist die App
  darauf hin (meist Zusatzversicherung eingerechnet) und vergleicht mit dem BAG-Wert. Ohne erwartete Gesundheitskosten
  sagt sie, wie viel mehr Franchise das günstigste Angebot im schlechtesten Fall kostet. Unter
  `krankenkasse.personen[]` reicht z. B. `kosten_jahr` – fehlende Angaben kommen aus der Police.
- **Krankenkassen-Policen:** Policen mit Grund- und Zusatzversicherung im gleichen PDF werden seitenweise gelesen
  (Monatsprämie, Modell, Franchise, Unfalldeckung und Unfallanteil, versicherte Person und Geburtsdatum,
  Versicherten-Nr., gültig ab, erste Anlaufstelle, Prämienregion); die Zusatzversicherung wird ein eigener Vertrag
  mit Produkten und Rabatten. Familienpolicen (eine KVG-Seite je Person) ergeben Verträge pro Person; die Person
  steht unter «Sie sind versichert für» bzw. «Versicherte Person». Jahresprämie aus «Total pro Fakturaperiode
  (jährlich)», Modell aus «Rabatt für das Modell …», Ablauf Ende Kalenderjahr, Kündigungsfrist 1 Monat (nach der
  Prämienmitteilung bis 30.11. auf Ende Jahr). Enthält ein PDF alte und neue Police derselben Person, zählt die mit dem
  jüngsten «Gültig ab». Verträge ohne Angabe zur Kündigungsfrist erhalten 3 Monate (üblich nach VVG). Die Grundversicherung geht beim Hochladen direkt in den Krankenkassen-Rechner (ein Kind
  unter anderem Namen wird dem einzigen Kind ohne Police zugeordnet). Die Karte zeigt alle Policen mit Grund- und
  Zusatzprämien sowie Empfehlungen: günstigeres Modell bei der gleichen Kasse, Frist 30.11., Unfalldeckung
  (8-Stunden-Regel), Modelle für Kinder, Zusatzversicherungen erst nach Zusage der neuen Kasse kündigen,
  Zahnversicherung für Kinder, Notfälle im Ausland.
- **Risiko Invalidität und Tod** pro Person: IV-Rente der AHV, PK und externe Policen gegenüber dem Lohn; Renten für
  Hinterbliebene und Todesfallkapital gegenüber dem Richtwert

**Invaliditätsleistungen pro Vertrag.** Auf der Vertragsseite unter «Leistungen bei Invalidität bzw.
Erwerbsunfähigkeit» (bei Erwerbsunfähigkeits-, Unfall-, Lebens- und Risikopolicen aufgeklappt): Rente pro Jahr,
Invaliditätskapital, Wartefrist, Rente bis Alter, Ursache (Krankheit und Unfall / nur Krankheit / nur Unfall),
Mindest-Invaliditätsgrad und Prämienbefreiung. Die App liest diese Angaben aus dem Vertragstext (Monatsrenten × 12,
Wartefrist in Tagen → Monate); beim Neu-Sichten werden auch bei von Hand bearbeiteten Verträgen leere Felder ergänzt,
eingetragene Werte bleiben. Die Renten laufender, einer Person zugeordneter Policen zählen in «Risiko Invalidität und
Tod» als «Extern», solange in den Einstellungen `risiko.iv_rente_extern` 0 ist; Hinweise bei Wartefrist über 24 Monaten
und bei reinen Unfallpolicen.

## Finanzplan

Jahr für Jahr von heute bis 95 (`finanzplan.bis_alter`) in heutigen Franken:

| Phase | Rechnung |
|---|---|
| bis zur Pensionierung | freies Vermögen × (1 + reale Rendite) + Sparpotenzial (`personen[].sparen_monat` × 12) − Veränderung der Kinderkosten gegenüber heute (Lebenslauf der Kinder); PK und 3a wachsen in ihren eigenen Modellen |
| Pensionierung | Kapital aus PK und 3a nach Kapitalbezugssteuer (gestaffelt) kommt dazu – wie bei der Pensionslücke |
| Ruhestand | Entnahme = Bedarf im Ruhestand − (AHV + PK-Renten ohne Teuerungsausgleich + Renten aus dem Ausland + Kinderrenten); der Bedarf versteht sich inkl. Steuern |

**Simulation (Monte Carlo):** 1000 Verläufe mit zufälligen Jahresrenditen (lognormal; Mittelwert = Rendite des
Risikoprofils aus dem Anlage-Check minus Teuerung; Schwankung nach Aktienquote: 16 % für Aktien, 4 % für den
sicheren Teil). Ergebnis: Anteil der Verläufe, in denen das Geld bis zum Endalter reicht (Ampel grün ab 90 %, gelb
ab 70 %), Bandbreite des Vermögens (10 %, Median, 90 %), in welchem Jahr das Geld in den schlechtesten 10 % ausgeht,
und der höchste Bedarf pro Jahr, der in 90 % der Verläufe reicht. Die Simulation ist reproduzierbar (fester
Zufallsstartwert) – Änderungen am Plan zeigen so ihre echte Wirkung.

**Lebensziele.** Unter «Lebensziele» Ziele mit Betrag (heutige Franken), Jahr und Wichtigkeit erfassen – z. B.
Weltreise, Auto, Ausbildung der Kinder (Konfiguration `ziele`). Der Finanzplan zieht sie im Zieljahr vom Vermögen ab;
die Karte zeigt die Sparrate pro Monat (Betrag ÷ Monate bis zum Ziel, ohne Zins), ob das freie Vermögen im mittleren
Verlauf reicht, und wie stark die Ziele die Chance senken, dass das Geld bis ins Alter reicht.

## Lebensereignisse

Was passiert, wenn …? Näherungen für die Planung mit den eigenen Daten – keine Rechts- oder
Sozialversicherungsauskunft.

**Stellenverlust** (pro Person mit Lohn), nach dem Arbeitslosenversicherungsgesetz:

| Grösse | Regel in der App |
|---|---|
| versicherter Verdienst | Bruttolohn, höchstens CHF 148'200 pro Jahr |
| Taggeld | 80 % mit Unterhaltspflicht für Kinder unter 25 oder bei einem Taggeld bis CHF 140, sonst 70 %; 21,7 Taggelder pro Monat; netto rund 6,4 % weniger (AHV/IV/EO, Unfall, BVG-Risiko) |
| Anzahl Taggelder | 200 bis 25 ohne Kinder, sonst 400 (18 Beitragsmonate), ab 55 Jahren 520; +120, wenn die Arbeitslosigkeit in den letzten 4 Jahren vor dem AHV-Alter beginnt |
| Wartetage | mit Kindern 0 bzw. 5 (über CHF 5'000), sonst 5 bis 20 je nach Verdienst |
| Lücke | Ausgaben des Haushalts (Budget, sonst Nettolöhne minus Sparpotenzial) − Lohn der anderen Person − Taggeld |
| Reserve | Saldo der Bankkonten; wie viele Monate sie die Lücke deckt (Ampel rot unter 6, gelb unter 12) |

Dazu: fehlende PK-Altersgutschriften bei voller Bezugsdauer, Hinweise zu RAV, Freizügigkeit und Krankentaggeld.

**Trennung bzw. Scheidung** (zwei Personen): Vermögen heute je Person (eigene Konten und 3a, gemeinsame Konten
hälftig, Liegenschaft nach `eigentum_anteil`). Verheiratet: Errungenschaftsbeteiligung – Eigengut bleibt
(`personen[].eigengut`), die Errungenschaft beider wird hälftig geteilt; PK: Hälfte der Differenz der während der Ehe
angesparten Guthaben (`pk.guthaben_heirat`). Konkubinat: jede Person behält ihr Vermögen, keine PK-Teilung. Dazu zwei
Haushalte: Nettolohn neben den typischen Kosten eines Einpersonenhaushalts (BFS) und ob jemand das Haus allein tragen
könnte. Unterhalt sowie Gerichts- und Anwaltskosten sind nicht gerechnet.

**Geld im Paar:** gemeinsame Kosten (Wohnen, Lebensmittel, Kinder, Versicherungen, Telekom aus dem Budget, sonst
das BFS-Mittel; fest unter `haushalt.gemeinsame_ausgaben_monat` oder auf der Seite eingeben) in drei Varianten: je die
Hälfte, im Verhältnis zum Einkommen, gleich viel frei für beide. Dazu die voraussichtliche Rente beider (AHV + PK) und
ein Hinweis, wenn die Person mit weniger Einkommen im Alter deutlich weniger hat – besonders im Konkubinat.

## Szenarien

**PK-Einkauf: Varianten im Vergleich.** Pro Person mit Einkaufspotenzial stehen nebeneinander: kein Einkauf, die
geplanten Einkäufe, alles dieses Jahr, gleichmässig auf 3, 5 und 10 Jahre und bis zum letzten möglichen Jahr (bei
Kapitalbezug 3 Jahre vorher). Pro Variante: Steuerersparnis (mit dem heutigen Einkommen pro Jahr – wegen der
Progression spart Verteilen mehr), Mehrsteuer beim Kapitalbezug, Zinsvorteil der PK gegenüber einer sicheren Anlage
(`anlage.zins_sicher`) bis zur Pensionierung, Netto, zusätzliche IV-Rente und gesparte Prämien der externen
IV-Versicherung, Total. Markiert: «steuerlich optimal» (höchste Steuerersparnis) und «bestes Total». Jede Variante
lässt sich als Simulation speichern oder übernehmen (ersetzt die geplanten Einkäufe der Person).

Invalidität pro Person (Karte «Invalidität: Reglement und Police»):

| Einstellung | Bedeutung |
|---|---|
| `pk.iv_basis` | `lohn` (Standard): Invalidenrente in % des versicherten Lohnes – ein Einkauf ändert sie nicht. `guthaben`: Rente aus dem projizierten Altersguthaben wie im BVG-Minimum – sie steigt um rund Einkauf × Umwandlungssatz (Kinderrenten 20 % davon) |
| `risiko.iv_ziel_prozent` | Ziel der IV-Deckung in % des Lohns (Standard 80) |
| `risiko.iv_praemie_extern` | Prämie der externen IV-Versicherung pro Jahr; leer = aus den Policen (Sparte Erwerbsunfähigkeit bzw. mit IV-Rente) |

Liegt die Deckung nach dem Einkauf über dem Ziel, kann die externe Rente um den Überschuss sinken; die Prämie sinkt
im Verhältnis, gezählt bis zum Ablauf der Police bzw. zur Pensionierung – nur der Teil, den der Einkauf zusätzlich
möglich macht. Vorbehalt: Die PK-Deckung gilt nur beim heutigen Arbeitgeber, eine private Police ist davon
unabhängig; eine spätere Erhöhung braucht meist eine neue Gesundheitsprüfung.

**PK-Einkauf optimieren.** Person, Budget (0 = ganzes Potenzial), Zeitraum, Mindest-Ersparnis pro Franken und
Schrittweite wählen. Die App legt Schritt für Schritt dort ein, wo der nächste Franken am meisten Steuern spart
(gleiches Einkommen in jedem Jahr angenommen) – so entsteht eine gleichmässige Verteilung. Einkäufe in den 3 Jahren
vor einem geplanten Kapitalbezug sind gesperrt; Schritte unter der Mindest-Ersparnis werden nicht eingeplant.

Das Ergebnis zeigt Einkauf und Ersparnis pro Jahr, die Ersparnis des letzten Frankens (Ampel: ≥ 30 % grün,
≥ 20 % gelb), den Vorteil gegenüber «alles in einem Jahr», den Netto-Vorteil (inkl. Zins bis 65, abzüglich der
zusätzlichen Kapitalbezugssteuer) und die Kurve der Grenz-Ersparnis. «Plan übernehmen» trägt die Einkäufe unter
`pk.einkauf_geplant` ein; ein erneuter Lauf rechnet nur noch mit dem verbleibenden Potenzial. Bereits geplante
Einkäufe stehen oben in der Karte und lassen sich einzeln oder alle entfernen. «Als Simulation speichern» legt den
Plan stattdessen als Simulation an, ohne die Einstellungen zu ändern.

### Simulationen

Reiter neben den Rechnern: benannte Varianten des Plans, die nur ausgewählte Annahmen ändern und nebeneinander
verglichen werden. Gespeichert werden nur die Änderungen – gerechnet wird immer auf den aktuellen Einstellungen.

| Annahme | Wirkung |
|---|---|
| Pensionierung mit (Alter), PK als Kapital %, 3a-Einzahlung, Sparen pro Monat, Bruttolohn | wie in den Einstellungen |
| Pensum % | Lohn und PK-Sparbeitrag im Verhältnis; Sparen pro Monat um das wegfallende Netto nach Steuern (weniger Pensum: mit eingesparter Betreuung wie im Teilzeit-Rechner), ausser Sparen ist selbst gesetzt |
| PK-Einkäufe | ersetzen die geplanten Einkäufe der Person («2027: 20000, 2028: 15000» oder «keine») |
| Bedarf im Ruhestand, Anlagerisiko, Teuerung | Haushalt und Annahmen |
| Zusätzliches Lebensziel | «Name; Jahr; Betrag», eines pro Zeile |

Der Vergleich zeigt pro Variante Pensionierung, Pensionslücke pro Jahr, freies Vermögen bei der Pensionierung
(mittlerer Verlauf, Unterschied zu heute farbig), Erfolgsquote, bis wann das Geld reicht, PK-Einkäufe und den
Vermögensverlauf als Diagramm. Simulationen lassen sich bearbeiten, kopieren, löschen und übernehmen – «Übernehmen»
schreibt die Änderungen in die Einstellungen.

![Amortisation und Hypothek](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/hypothek.svg)

**Frühpensionierung.** Vergleicht den Rücktritt des ganzen Haushalts mit 58 bis 65: Pensionskasse mit Guthaben bis
zum Rücktritt (Prognose der Kasse anteilig gekürzt) und einem pro Jahr vor 65 um `fruehpension.pk_kuerzung_uws`
Prozentpunkte tieferen Umwandlungssatz; AHV frühestens mit 63 (−6,8 % pro Jahr Vorbezug); bis 65 AHV-Beiträge als
Nichterwerbstätige (Schätzung aus Vermögen und Renten); Überbrückung bis zur AHV = Bedarf minus PK-Renten aus dem
Kapital; das Sparen endet mit dem Rücktritt; das restliche Kapital wird bis zum gleichen Lebensende verzehrt. Ergebnis:
Einkommen und Lücke pro Alter (Diagramm mit Bedarf) und das früheste Alter ohne Lücke.

**Hypothekar-Strategie.** Vergleicht für die Hypothek ab Fälligkeit (nach dem Amortisations-Szenario) SARON,
Festhypotheken und Mischungen bzw. Staffelungen über drei SARON-Szenarien (tief, basis, stress; Zielniveau und
Anstiegsjahre einstellbar). Die SARON-Hypothek kostet SARON + Marge; eine Festhypothek läuft zum heutigen Satz und
wird bei Ablauf zum SARON des Verlängerungsjahres plus der heutigen Laufzeitprämie verlängert. Ergebnis: Zinskosten
über den Horizont je Szenario, höchste Jahreskosten im Stress, Zinsbindung, Ampel nach Robustheit und eine Empfehlung
für maximale Sicherheit (tiefste Kosten im Stress). Dazu der «Preis der Sicherheit» gegenüber SARON, ein Richtwert für
eine Forward-Festhypothek und Hinweise zu Vorfälligkeit und Staffelung. Sätze lassen sich auf der Seite oder unter
`wohnen.strategie` (`saron`, `marge_saron`, `fest`, `szenarien`, `strategien`, `forward_aufschlag`) anpassen – eigene
Offerten eintragen.

**Marktzinsen.** Solange Wohneigentum aktiv ist, holt die App einmal am Tag beim SNB-Datenportal den SARON (täglich)
und die publizierten Hypothekarzinsen der Banken (Monatsmittel für Festhypotheken 1–15 Jahre, variable und
SARON-Hypothek); «Marktzinsen jetzt holen» geht jederzeit, `wohnen.strategie.marktzinsen: false` schaltet aus. Es
gehen keine eigenen Daten hinaus. Die Karte zeigt die aktuellen Sätze, die Entwicklung der letzten 24 Monate und vor
der Fälligkeit einen Hinweis, wenn sich die Festzinsen in drei Monaten um 0,2 Prozentpunkte oder mehr bewegt haben.

**Offerten.** Konkrete Angebote (Bank, Produkt, Zins, Datum) unter «Offerte erfassen» – Links zu Comparis, MoneyPark
und Hypotheke.ch helfen beim Suchen. Die Strategie rechnet mit dieser Rangfolge:

| Quelle | gilt |
|---|---|
| `wohnen.strategie.fest`, `saron`, `marge_saron` in den Einstellungen | immer zuerst – leeren, um Marktzinsen zu nutzen |
| eigene Offerte der letzten 90 Tage | wenn günstiger als das Marktmittel |
| SNB-Monatsmittel bzw. SARON des letzten Handelstags | sonst |
| Standardwerte der App | ohne Marktdaten |

Die Marge der SARON-Hypothek schätzt die App aus dem publizierten Mittel der SARON-Hypothek minus SARON.

**Verheiratet oder Konkubinat.** Braucht je Person eine Steuererklärung unter `steuern.personen`. Verglichen werden:

| Punkt | Annahme bei Heirat |
|---|---|
| Einkommenssteuern heute | Bund: Summe beider Einkommen, Verheiratetenabzug, Zweiverdienerabzug (50 % des tieferen Erwerbseinkommens, 8'600 bis 14'100), Versicherungsabzug Ehe, Elterntarif. Kanton: Summe mit Splitting-Divisor (`steuern.ehe_splitting_divisor`) auf dem Mittel der beiden Steuerkurven |
| AHV-Renten | Plafonierung beider Renten auf 150 % der Maximalrente |
| Kapitalbezüge | im gleichen Jahr zusammengerechnet |
| Hinterbliebene | AHV-Witwen-/Witwerrente und PK-Ehegattenrente statt nur Waisenrenten bzw. gemeldeter Lebenspartnerrente |

Dazu eine Gesamtbilanz (Steuern bis zur Pensionierung, AHV über die Ruhestandsjahre, Kapitalbezug einmalig; ohne
Teuerung und Zins) und die rechtlichen Unterschiede (Erbrecht, Pensionskasse, Güterrecht). Die Bilanz steht zweimal:
mit gemeinsamer Besteuerung bis zur Pensionierung und mit **Individualbesteuerung** ab
`kennzahlen.individualbesteuerung_ab` (Standard 2032; am 8. März 2026 angenommen, Kantone spätestens 2032). Ab dann
zählt bei den Einkommenssteuern kein Heiratsunterschied mehr; AHV-Plafond, Hinterbliebenenleistungen und Erbrecht
bleiben.

## Nachlass und Absicherung

Für jeden Todesfall (Person A stirbt, Person B stirbt) zeigt die Seite, was der überlebende Partner erhält:

| Zeile | Herkunft |
|---|---|
| Erbteil ohne / mit Testament | Konkubinat: ohne Testament nichts; mit Testament die frei verfügbare Quote (mit Kindern ½, sonst alles). Verheiratet: ½ bzw. ¾ mit Testament |
| Erbschaftssteuer | nach Wohnkanton (`nachlass.erbschaftssteuer` überschreibt); BL: Konkubinat ab 5 Jahren gemeinsamem Wohnsitz (`nachlass.zusammen_seit`) 15 % nach 30'000, sonst 30 % nach 10'000; Ehegatten befreit |
| AHV, Pensionskasse | Witwen-/Witwerrente bzw. Waisenrenten; PK-Lebenspartnerrente nur, wenn gemeldet |
| Todesfallkapital, 3a | aus Risiko-Angaben und Begünstigung |
| Liegenschaft | Anteil (Person → «Anteil an der Liegenschaft», sonst `nachlass.anteil_immobilie`) – was an die Erben auszuzahlen wäre, um die Liegenschaft zu behalten |

Die **Checkliste** pro Person (Testament, PK-Partnerschaft gemeldet, Begünstigung 3a und Policen, Vorsorgeauftrag,
Patientenverfügung, Konkubinatsvertrag, Regelung Liegenschaft, Willensvollstrecker, Todesfallschutz für den Partner,
Notfallordner) wird unter
`nachlass.checkliste` gespeichert. Ampel: rot im Konkubinat ohne Testamente, gelb bei offenen Punkten. Keine
Rechtsberatung – Testament und Vorsorgeauftrag handschriftlich bzw. notariell errichten.

### Konkubinat-Check

Für unverheiratete Paare zeigt der Reiter «Konkubinat», wo sie anders gestellt sind als ein Ehepaar und was davon
geregelt ist. Den Status leitet die App aus der Checkliste, der PK-Meldung (`personen[].risiko.partner_bei_pk_gemeldet`),
dem Beginn des gemeinsamen Haushalts (`nachlass.zusammen_seit`), den Nachlass-Fällen und dem Heiratsvergleich ab.
Abgehakt wird im Teil «Abhaken» des Konkubinat-Checks (dieselbe Checkliste wie unter Nachlass; die Nachlass-Seite
zeigt im Konkubinat nur den Stand mit einem Link dorthin):

| Bereich | Thema | Grün, wenn |
|---|---|---|
| Tod | Erbe | beide ein Testament bzw. einen Erbvertrag haben |
| Tod | Erbschaftssteuer | der gemeinsame Haushalt lange genug besteht (BL: 5 Jahre → 15 % statt 30 %) |
| Tod | Haus behalten | kein Ausgleich an die Erben nötig ist und die Regelung für die Liegenschaft abgehakt ist (rot, wenn der Ausgleich höher ist als Vorsorgekapital und Policen) |
| Tod | Pensionskasse | beide den Partner bei der PK gemeldet haben |
| Tod | Säule 3a | die Begünstigung festgelegt ist und 5 Jahre Haushalt oder ein gemeinsames Kind vorliegen |
| Tod | Renten und Todesfallschutz | Todesfallschutz und Begünstigte der Policen abgehakt sind; zeigt die Rentenlücke gegenüber einem Ehepaar |
| Urteilsunfähigkeit | Vertretung | Vorsorgeauftrag und Patientenverfügung für beide vorliegen |
| Trennung | Konkubinatsvertrag | ein Konkubinatsvertrag abgehakt ist |
| Kinder | Gemeinsame Kinder | nur Information: Anerkennung, gemeinsame Sorge, Unterhaltsvertrag |
| Steuern und AHV | Was das Konkubinat bringt | nur Information: Steuervorteil und ungekürzte AHV-Renten aus dem Heiratsvergleich |

### Fragebögen zum Nachlass

Zu jedem Punkt der Checkliste gibt es einen Fragebogen (Link «Fragebogen» in der Checkliste oder
`Nachlass → Fragebögen`): je Person bzw. für den Haushalt, mit Auswahlfeldern, Datum und Freitext. Mit * markierte
Angaben sind wichtig; sind sie ausgefüllt und die Kernfrage mit «ja» beantwortet, bietet die App an, den Punkt in der
Checkliste abzuhaken.

| Bereich | Inhalt |
|---|---|
| Testament / Erbvertrag | vorhanden, Form, Datum, wo das Original liegt, Kopie, wer was erhält, zuletzt geprüft |
| Pensionskasse | Kasse, Partner gemeldet, Datum, Bestätigung, Leistungen laut Reglement, Kontakt |
| Säule 3a | Konten, Begünstigte, schriftlich festgelegt |
| Risiko- und Lebensversicherungen | Policen, Begünstigte, bestätigt |
| Vorsorgeauftrag | vorhanden, Form, beauftragte Person, Ersatz, Bereiche, Infostar, Original |
| Patientenverfügung | vorhanden, Vertretung, hinterlegt bei, Organspende, Wünsche |
| Konkubinatsvertrag (nur Konkubinat) | vorhanden, Eigentum, Darlehen, Wohnen und Trennung, Original |
| Liegenschaft | Eigentumsform, Regelung im Todesfall, Finanzierung der Auszahlung, Tragbarkeit, Dokumente |
| Willensvollstrecker | bestimmt, Name, Kontakt, Ersatz, Honorar |
| Notfallordner | wer davon weiss, Zugänge (nur Ort/Verfahren, keine Passwörter), digitaler Nachlass, Bestattung |

Die ausgefüllten Antworten stehen im **Notfallordner** unter «Testament, Vorsorgeauftrag, Begünstigungen» und
damit auch in der Druckfassung. Gespeichert unter `nachlass.fragebogen` in `finanz.yaml` (bleibt im Home Assistant
und ist im Backup enthalten).

## Anlageberater

Sechs Profile: Konservativ, Steueroptimierer, Hypothekar- und Immobilienberater, Vorsorge- und Pensionsplaner,
Wachstum, Advocatus Diaboli; eigene unter `berater.profile` (`id`, `name`, `anweisung`). Der Auftrag kombiniert das
Profil mit eurer Situationsbeschreibung (`berater.situation`), den Fakten aus der Planung (Personen, Vorsorge,
Vermögen, Liegenschaft, Amortisations-Szenario, Steuern und Steuerhistorie, Ruhestand, Versicherungen) und eurer
Frage. Mit KI geht er an die KI-Aufgabe von Home Assistant; ohne KI lässt er sich kopieren und die Antwort wieder
einfügen. Alle Beratungen bleiben gespeichert. Die Berater sind KI-Profile, keine zugelassenen Anlageberater.

## Erinnerungen

![Jahreslauf](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/prozess-jahr.svg)

«Heute» → Alle Bereiche zeigt anstehende Aufgaben mit Ampel (rot ≤ 7 Tage oder überfällig, gelb ≤ 30 Tage) und dem Knopf
«erledigt», der die Aufgabe bis zur nächsten Periode ausblendet; «Heute» zeigt davon die nächsten 30 Tage (höchstens
fünf):

| Erinnerung | Zeitraum | Fällig |
|---|---|---|
| 3a einzahlen (pro Person mit Lohn) | ab 15. Oktober | 20. Dezember |
| Geplanter PK-Einkauf dieses Jahres | ab 1. September | 10. Dezember |
| Krankenkasse vergleichen (mit Hinweis, die BAG-Prämien des Folgejahres zu laden, bzw. der Ersparnis laut Kassenvergleich) | 20. September bis 30. November | 30. November |
| Kündigungsfristen der Verträge | 60 Tage vorher | Fristende |
| Steuererklärung | 2 Monate vor der ordentlichen Frist | Frist des Wohnkantons bzw. gewährte Erstreckung (siehe unten) |
| PK-Einkauf prüfen (aus dem Optimierer, wenn kein Einkauf geplant) | ab 1. September | 10. Dezember |
| 3a-Lücke des Vorjahres nachzahlen (aus den Steuerdokumenten) | ab 1. September | 20. Dezember |
| Liegenschaftsunterhalt planen (bis zum Wegfall des Eigenmietwerts) | ab 1. Oktober, bis 2028 | 31. Dezember |
| Weiteres 3a-Konto eröffnen (weniger als 3 Konten) | ab 15. Oktober | 20. Dezember |
| Neue Vorsorgeausweise hochladen | Februar bis April | 31. März |
| Kennzahlen prüfen | Januar | 31. Januar |
| Hypothek vorbereiten (mit aktuellen Richtzinsen und ihrer Entwicklung) | 36 Monate vor Fälligkeit | 12 Monate vor Fälligkeit |
| E-Steuerauszüge des Vorjahres einlesen (solange keiner erfasst ist) | 15. Januar bis 31. März | 28. Februar |
| Abo bzw. wiederkehrende Zahlung teurer geworden (≥ 5 %) | 45 Tage nach der Zahlung | 30 Tage danach |
| Grössere jährliche oder halbjährliche Zahlung (ab CHF 500) | 30 Tage vorher | erwartetes Datum |
| Finanzplan ist knapp (Geld reicht in unter 70 % der Verläufe) | laufend | 31. Dezember |
| Notfallordner und Verfügungen prüfen | November und Dezember | 31. Dezember |
| Vor- und Nachname trennen (voller Name im Vornamenfeld) | bis erledigt | sofort |
| Phasenwechsel der Kinder: Kita-Platz, Kindergarten, Lehrstellensuche, Gymnasium, Studium (mit den neuen Kosten) | 60 Tage vorher | 6 bzw. 12 Monate vor Beginn |
| MFK eines Fahrzeugs (nach 5, dann 3, danach alle 2 Jahre) | 90 Tage vorher | Monat der Prüfung |
| Leasingende eines Fahrzeugs | 6 Monate vorher | Ende des Leasings |
| Autobahnvignette des neuen Jahres (mit Fahrzeugen) | Dezember | 31. Januar |
| vZEV-Jahresabrechnung für die Steuererklärung (mit Solaranlage) | Januar bis März | 31. März |
| Überfällige vZEV-Rechnungen der Mieter (aus der vZEV-App) | solange überfällig | sofort |
| Steuern bezahlen (offener Betrag laut Rechnung oder Schätzung) | 45 Tage vorher bis 60 Tage danach | Fälligkeit (BL: 30. September; Bund: 31. März des Folgejahres) |
| Kontostand knapp (Liquiditätsplan: unter null oder unter der halben Notreserve) | in den nächsten 3 Monaten | Monat des Engpasses |
| Saldi nachführen | wenn die letzten Saldi über einen Monat alt sind | – |
| Monats-Check (offene Punkte der Checkliste) | jeden Monat | 10. des Monats |
| Jahresabschluss des Vorjahres (offene Punkte der Checkliste) | Januar bis April | 31. März |
| Verpfändete Policen: Fragen an die Bank (prämienfrei stellen, Rückkaufswert, Begünstigung, Todesfallschutz nach der Auflösung) | 42 Monate vor Fälligkeit der Hypothek | Fälligkeit |

**Frist der Steuererklärung.** Die App kennt die ordentliche Frist und die spätestmögliche Erstreckung aller
26 Kantone (Stand Steuerjahr 2025) und nimmt den Kanton aus `haushalt.kanton`. Wo die Frist auf dem Formular steht
oder die Quellen abweichen, weist sie darauf hin. Eine abweichende Frist laut Formular unter Einstellungen →
Erinnerungen als «Frist Steuererklärung» (MM-TT) eintragen, eine gewährte Erstreckung als «Fristerstreckung bis».
Die Karte «Frist Steuererklärung» unter Steuern zeigt den Stand mit Ampel (rot ≤ 14 Tage, gelb ≤ 60 Tage).

Eigene Erinnerungen unter `erinnerungen.eigene`:

```yaml
erinnerungen:
  eigene:
    - {titel: Depot ausgleichen, datum: "06-30", wiederholung: jaehrlich, vorlauf: 14, text: "Gewichtung prüfen"}
    - {titel: Miete Einliegerwohnung prüfen, datum: "01", wiederholung: monatlich, vorlauf: 3}
    - {titel: Notar, datum: "2027-02-15", text: "Testament besprechen"}
```

**Benachrichtigung aufs Handy:** unter Einstellungen → Erinnerungen `benachrichtigung` setzen – einen Notify-Dienst
(z. B. `notify.mobile_app_iphone`) oder `persistent` für eine Meldung in Home Assistant. Die App prüft stündlich und
sendet je Erinnerung höchstens zwei Meldungen: beim Erscheinen und bei Fälligkeit.

## Sensoren in Home Assistant

Die App liefert ihre Kennzahlen als Sensoren an Home Assistant – für Dashboards, Verlauf und Automationen
(Präfix unter Einstellungen → Sensoren, Standard `finanz`):

| Sensor | Inhalt |
|---|---|
| `sensor.finanz_nettovermoegen`, `_freies_vermoegen` (frei verfügbar), `_gebundene_vorsorge` (3a, 3b), `_liquiditaet` | CHF; Aufteilung nach Art als Attribut |
| `sensor.finanz_saldi_alter` | Tage seit den letzten Saldi |
| `sensor.finanz_einkommen_ruhestand`, `_pensionsluecke`, `_ersatzquote` | Ruhestand (AHV, PK, Kapitalverzehr, Lücke im Mittel und nach 20 Jahren, Teuerung als Attribute) |
| `sensor.finanz_fruehestes_pensionsalter` | frühestes Alter ohne Lücke; Einkommen je Alter als Attribut |
| `sensor.finanz_steuern_jahr`, `_grenzsteuersatz` | Steuern heute; pro Person als Attribut |
| `sensor.finanz_steuererklaerung_frist` | Datum der nächsten Frist (Kanton, Erstreckung) |
| `sensor.finanz_amortisation_verfuegbar` | bei Fälligkeit verfügbar; Ziel und Fälligkeit als Attribute |
| `sensor.finanz_versicherungspraemien`, `_krankenkasse_ersparnis` | Prämien; optimale Franchise je Person |
| `sensor.finanz_ungenutzt` | Geld ohne Zweck auf Konten; Mehrertrag und Krypto-Anteil |
| `sensor.finanz_ausgaben_monat`, `gespart_monat`, `sparquote` | Budget aus den Kontoauszügen; Einnahmen, Kategorien, Plan als Attribute |
| `sensor.finanz_ampel` | `gruen` / `gelb` / `rot`; Bereiche und Texte als Attribute |
| `sensor.finanz_handeln` | Anzahl roter Bereiche |
| `sensor.finanz_erinnerungen`, `_naechste_frist` | anstehende Erinnerungen; nächste mit Titel und Tagen |

Die Werte werden beim Start, alle 15 Minuten und nach jeder Änderung geschrieben. Über die REST-API gesetzte Zustände
überstehen keinen Neustart von Home Assistant; sie erscheinen danach spätestens nach 15 Minuten wieder. Unter
Einstellungen → Sensoren stehen Status, alle Werte und Beispiele für eine Dashboard-Karte und eine Automation.

## Jahresbericht

Die App speichert jeden Monat automatisch einen Stand (beim ersten Hintergrundlauf im Monat; «Stand jetzt speichern»
ersetzt den Stand des laufenden Monats): Nettovermögen, freies Vermögen, Konten, Wertschriften und Krypto, Schulden,
Pensionskasse, Säule 3a, Einkommen im Ruhestand, Pensionslücke (Mittel), Steuern, Budget (gespart, Sparquote,
Ausgaben) und alle Ampeln.

Die Seite **Jahresbericht** vergleicht das gewählte Jahr (laufendes Jahr: heutige Werte) mit dem letzten Stand des
Vorjahres. Gibt es für das Vorjahr keinen Stand, wird das Nettovermögen aus den Saldi per Jahresende berechnet; haben
nicht alle Konten einen Saldo per 31.12., steht ein Hinweis und der Vergleich des Nettovermögens entfällt.
«Das Wichtigste» fasst die grossen Veränderungen und Ampelwechsel in Sätzen zusammen; dazu Verlauf des
Nettovermögens, Ampeln mit Vorjahr und die Massnahmen der nächsten 12 Monate (Ampeln mit Handlungsbedarf,
Erinnerungen). «Drucken» erzeugt eine Fassung ohne Menü.

## Konten in Fremdwährung

Jedes Konto hat eine Währung – alle 58, die Revolut oder Wise als Guthaben führen (CHF, EUR, USD, GBP und z. B. AED,
AUD, CAD, CZK, DKK, HKD, HUF, JPY, NOK, PLN, SEK, SGD, THB, TRY, ZAR …; in der Kontenliste unter «Vermögen» umstellbar, beim Erfassen,
im CSV als Spalte `Währung` und beim Bank-Import automatisch erkannt). Saldi bleiben in der Kontowährung gespeichert;
alle Auswertungen rechnen in Franken.

| Einstellung | Bedeutung |
|---|---|
| `waehrungen.kurse` | Franken pro Einheit, z. B. `{EUR: 0.92, USD: 0.80}`; ohne Angabe EUR 0.92 (Stand 09.11.2026) |
| `waehrungen.automatisch` | `true` = einmal pro Tag den Referenzkurs der EZB holen (frankfurter.dev; Internet nötig, es werden keine eigenen Daten gesendet) |
| `personen[].zuzug.rente_ausland_waehrung` | Währung der Rente aus dem Ausland, z. B. EUR laut Renteninformation |

Tageskurse der EZB gibt es für AUD, CAD, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR,
NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD und ZAR; BGN und XOF rechnet die App über den festen Kurs zum Euro.
Für alle übrigen (z. B. AED, SAR, QAR, KES) den Kurs unter `waehrungen.kurse` eintragen. Ohne Kurs rechnet die App 1:1
und zeigt einen Hinweis. Der Verlauf rechnet frühere Saldi mit dem heutigen Kurs. Der
Anlage-Check zeigt den Anteil in Fremdwährung (ab 10 % mit Hinweis auf das Währungsrisiko); die Steuer-Checkliste
erinnert an die Umrechnung zum Kurs der ESTV-Kursliste per 31.12.

## Liegenschaft: Wert und Erneuerung

Auf der Seite **Wohnen** (bzw. `wohnen.liegenschaft`):

| Feld | Bedeutung |
|---|---|
| `art` | `haus` oder `wohnung` (Stockwerkeigentum: nur eigene Teile wie Küche, Bad, Böden; Dach, Fassade, Heizung über den Erneuerungsfonds der Gemeinschaft) |
| `marktwert`, `marktwert_datum`, `wertentwicklung` | Schätzung (Bank, Schätzer) und angenommene Entwicklung pro Jahr seither; 0 = Kaufpreis |
| `neuwert` | Gebäudeversicherungswert – Basis der Richtwerte (0 = 60 % des Kaufpreises) |
| `baujahr` | Startjahr der Bauteile ohne eigene Angabe |
| `fonds_bestand`, `fonds_sparen_monat` | bereits angespart bzw. geplant pro Monat |
| `bauteile[]` | `name`, `letzte` (Jahr der letzten Erneuerung), `lebensdauer`, `kosten` – leer = Richtwerte |

Richtwerte (Lebensdauer, Kosten als Anteil am Neuwert): Heizung 20 J./4 %, Boiler 15/1 %, Dach 40/6 %, Fassade 30/5 %,
Fenster 30/5 %, Küche 20/4 %, Bad 30/4 %, Elektro 35/2 %, Leitungen 40/3 %, Böden 25/3 %, Malerarbeiten 15/2 %,
Geräte 15/1 % – in Anlehnung an die paritätische Lebensdauertabelle; eigene Werte und Offerten haben Vorrang.

Die App zeigt den heutigen Wert und die Belehnung darauf, die Erneuerungen der nächsten 30 Jahre (überfällige im
laufenden Jahr), ob sie steuerlich noch abziehbar sind (bis zum Jahr vor dem Wegfall des Eigenmietwerts) und den
empfohlenen Erneuerungsfonds pro Monat: das Höhere aus Kosten ÷ Lebensdauer und dem Betrag, mit dem der Fonds über
30 Jahre nie ins Minus fällt. «Wert als Saldo übernehmen» setzt den Saldo des Immobilien-Kontos. Erinnerung rund ein
Jahr vor jeder Erneuerung.

## Kinder

Auf der Seite **Kinder** (bzw. `haushalt.kinder[]`) pro Kind erfassen:

| Feld | Bedeutung |
|---|---|
| `name`, `nachname`, `geburtsdatum` | Vorname für die App; Nachname leer = wie der Elternteil (für Verfügungen); ältere Einträge mit `geburtsjahr` gelten weiter (Jahresmitte) |
| `eltern` | `gemeinsam` oder Name einer Person (Kind aus einer früheren Beziehung) |
| `obhut` | Konkubinat: Person mit Elterntarif und Kinderabzug; leer = höheres Einkommen |
| `gutschrift` | Konkubinat: AHV-Erziehungsgutschrift `hälftig` oder ganz bei einer Person (Ehe immer hälftig) |
| `ausbildung_bis` | unterhaltsberechtigt bis zu diesem Alter (18, in Ausbildung höchstens 25) |
| `betreuung_jahr`, `betreuung_bis` | ältere Form: Kita, Tagesstruktur o. Ä. pro Jahr und bis zu welchem Alter – der Lebenslauf übernimmt die Beträge in die Phasen bis zu diesem Alter und ersetzt sie beim Speichern |
| `zulage_monat` | Kinder- bzw. Ausbildungszulage; 0 = Mindestansatz 215 bzw. 268 |
| `sparen_monat`, `sparen_ziel`, `sparen_alter`, `sparen_anlage`, `sparen_rendite` | Sparen für das Kind: Betrag pro Monat, Ziel (leer = Vorschlag), Zielalter (18), `konto` oder `fonds` (leer = nach Horizont), Rendite in % (leer = Standard) |

Wirkung:

- **Steuern:** Kinderabzug und Elterntarif nur für Kinder bis 18 bzw. bis zum Ende der Ausbildung. Im Konkubinat
  zählt das Kind bei der Person mit der Obhut; erfasste Kinder gehen `steuern.personen[].kinder` vor. Die Zeitachse
  schätzt die Steuerwirkung pro Jahr: Kinderabzug Bund (`kennzahlen.bund_kinderabzug`, 6'800) und Kanton
  (`kennzahlen.kanton_kinderabzug`, aus der Wegleitung eintragen) mit dem Grenzsteuersatz, Elterntarif (263) und
  Drittbetreuung bis 14 Jahre (höchstens 25'800). Ab dem Jahr nach dem letzten Kinderabzug steigen die Steuern.
- **AHV:** Erziehungsgutschriften für Jahre mit Kindern unter 16 – verheiratet hälftig, im Konkubinat nach
  `gutschrift`, nur für eigene bzw. gemeinsame Kinder und Jahre in der Schweiz. Kinderrenten zur Altersrente (40 %
  pro Kind) fliessen in die Pensionslücke ein, solange ein Kind unterhaltsberechtigt ist.
- **PK:** Pensionierten-Kinderrente pro Kind ab der Pensionierung, solange das Kind unterhaltsberechtigt ist
  (bis 18 bzw. in Ausbildung bis 25): Wert laut Vorsorgeausweis (wird beim Hochladen erkannt) bzw. Einstellung
  `pk.kinderrente_ausweis`, sonst 20 % der Altersrente (BVG-Minimum). Nominal fix wie die PK-Rente.
- **Risiko:** IV-Kinderrenten und Waisenrenten pro Person nur für ihre unterhaltsberechtigten Kinder;
  Todesfall-Richtwert 100'000 pro unterhaltsberechtigtes Kind.
- **Nachlass:** Pflichtteil nur für Nachkommen der verstorbenen Person.
- **Krankenkasse:** Kinder erscheinen automatisch; Kinderfranchisen bis 18, ab 19 Erwachsenenfranchisen.
- **Erinnerungen:** Ausbildungszulage mit 16, Ausbildungsbestätigung mit 18, Krankenkasse mit 19, Ende von
  Kinderabzug und Zulagen; Phasenwechsel (siehe Lebenslauf); Kindersparen mit 18 übergeben, 5 Jahre vor dem Ziel
  den Fonds umschichten.

### Sparen für die Kinder

Karte auf der Seite Kinder, pro Kind:

- **Bestand:** Konten der Art «Kindersparen» mit dem Kind als Person (unter Vermögen; in der Personenauswahl mit
  «(Kind)»). Sie zählen zum Nettovermögen und erscheinen unter «Vermögen pro Person» beim Kind, aber nicht in der
  Notreserve, im Liquiditätsplan oder im freien Vermögen der Eltern.
- **Ziel:** eigener Betrag oder Vorschlag aus dem Lebenslauf: Schulgeld, Material und Studiengebühren ab der
  Sekundarstufe II, bei auswärts Studieren die Mehrkosten fürs Wohnen, plus CHF 5'000 Start (Führerausweis,
  Mietkaution).
- **Rechnung:** Wert am Zielalter mit monatlichem Zinseszins (Konto: Kontozins, mindestens 0,5 %; Fonds: mittlere
  Rendite aus dem Anlage-Check), Lücke, nötiger Betrag pro Monat und Anteil an der Kinderzulage. Ab 10 Jahren
  Horizont schlägt die App einen Fonds-Sparplan vor, unter 5 Jahren das Konto.
- **Wirkung:** Unter Sparen & Anlegen zählt der Sparplan zum Schritt «zweckgebunden», ohne Buchungen im
  Liquiditätsplan als Abfluss; Ampel «Kinder» gelb, wenn ein Ziel nicht erreicht wird.
- **Recht und Steuern:** Konto auf den Namen des Kindes gehört dem Kind (Eltern verwalten bis 18, Vermögen selbst
  nur mit Bewilligung der Kindesschutzbehörde verwenden, ZGB Art. 318–320); auf den Namen der Eltern bleibt es
  Elternvermögen. Vermögen und Erträge minderjähriger Kinder versteuern die Eltern (DBG Art. 9 Abs. 2).

### Lebenslauf der Kinder

Pro Kind zeigt die Seite **Kinder** die Phasen von der Geburt bis zur Selbständigkeit als Zeitachse (alle Kinder
untereinander, rote Linie = heute), die Kosten pro Jahr über alle Kinder und je Kind eine Tabelle mit eigenen
Kosten und Vergleichswerten pro Phase.

| Phase | Beginn und Dauer |
|---|---|
| Kleinkind | Geburt bis Kita bzw. Kindergarten |
| Kita / Tagesfamilie | ab `kita_ab_monate` (Standard 4 Monate), nur mit `kita_tage` > 0 |
| Kindergarten | 1. August des Jahres, in dem das Kind bis 31. Juli 4 wird (`einschulung` verschiebt um Jahre); 2 Jahre |
| Primarschule, Sekundarstufe I | 6 bzw. 3 Jahre |
| nach der Sek I (`weg`) | Berufslehre 3, Gymnasium 4 oder Fachmittelschule 3 Jahre (`sek2_jahre` für eine andere Dauer) |
| danach (`danach`) | keine, Studium Uni/ETH 5 Jahre (Bachelor und Master) oder Fachhochschule 3 Jahre (`tertiaer_jahre`); `auswaerts` = nicht bei den Eltern |

Pro Phase zwei Beträge pro Monat (`phasen.<phase>.betreuung` bzw. `.leben`; leer = Vergleichswert):

| Betrag | Vergleichswert |
|---|---|
| Betreuung & Ausbildung | Kita zu Vollkosten rund CHF 127 pro Tag × `kita_tage` × 50 Wochen (INFRAS 2023; mit Subvention je nach Einkommen ab rund 12–25 pro Tag); Tagesstruktur `mittagstisch_tage` × 32 und `nachmittag_std` × 11.65 über 38 Schulwochen; Volksschule sonst gratis (Lager höchstens 10–16 pro Tag); Gymnasium/FMS 80 (rund 3'000 in vier Jahren plus Laptop); Lehre 40 (Schätzung); Studium/FH 290 (Semestergebühr rund 850, Material 100–200) |
| Lebenshaltung | Zürcher Kinderkosten-Tabelle 2024 ohne Wohnen und Krankenkasse: 1–4 Jahre 665 / 475 / 430, 5–12 Jahre 800 / 680 / 660, 13–18 Jahre 1'145 / 1'035 / 1'035 (Einzelkind / eines von 2 / eines von 3 und mehr); auch danach, solange das Kind bei den Eltern wohnt; auswärts studieren 1'600 (Lebenskostenbudget Universität Basel 2026) |

Wohnen und Krankenkasse fehlen absichtlich – sie stecken in Miete bzw. Hypothek und in den Prämien. Die Lehre zeigt
den üblichen Lehrlingslohn (rund 600 / 800 / 1'000 pro Monat) als Hinweis; wer mit dem Lohn eigene Auslagen deckt,
trägt tiefere eigene Beträge ein.

Wirkung:

- **Steuern:** Eigene Betreuungsbeträge bis zur Sekundarstufe I zählen als Drittbetreuung (Abzug bis 14 Jahre).
  Vergleichswerte zählen dafür nicht.
- **Finanzplan:** Die Veränderung der Kinderkosten gegenüber heute verändert das Sparpotenzial (z. B. mehr nach der
  Kita, weniger während des Studiums); Kinderkosten nach der Pensionierung kommen zum Bedarf dazu.
  `finanzplan.kinderkosten: false` schaltet das aus.
- **Hinweise:** Ausbildungsende laut Lebenslauf weicht von «Unterhaltsberechtigt bis» ab; Betreuung deutlich über dem
  Vergleich (Subvention prüfen); Lebenshaltung deutlich anders als der Vergleich; Kostenänderung beim nächsten
  Phasenwechsel innerhalb eines Jahres.
- **Erinnerungen:** Kita-Platz 6 Monate vor dem Start, Kindergarten 6 Monate vorher, Lehrstellensuche 12 Monate vor
  Lehrbeginn, Übertritt Gymnasium und Studienbeginn 6 Monate vorher – jeweils mit den neuen Kosten pro Monat.

Quellen: [Zürcher Kinderkosten-Tabelle 2024](https://www.zh.ch/content/dam/zhweb/bilder-dokumente/themen/familie/sorgerecht-unterhalt/kinderkosten_2024.pdf),
[Kita- und Tagesstruktur-Kosten (familienleben.ch nach INFRAS)](https://www.familienleben.ch/kind/kindergarten-kinderkrippen/die-kosten-fuer-kita-und-kindergarten-in-der-schweiz-und-moegliche-reduktionen-eine-uebersicht-9643),
[Elternbeiträge an Lager (Kanton Basel-Landschaft)](https://kanton.baselland.ch/bildungs-kultur-und-sportdirektion/bildung-handbuch/organisation-schulbetrieb/finanzen/schulreisen-schullager-projekt-und-kurswochen/pdf-1/20260127_def-merkblatt-schulreisen-lager-projektwochen.pdf),
[Kosten Gymnasium (Kantonsschule Solothurn)](https://ksso.so.ch/fileadmin/ksso/02Bildungsangebot/gymnasium/Gym_1_Elternorientierung_2026_aktualisiert_vfinal.pdf),
[Lehrlingslohn (Raiffeisen)](https://www.raiffeisen.ch/rch/de/wissen/lebensphasen/erster-lehrlingslohn.html),
[Lebenskostenbudget Studium (Universität Basel)](https://www.unibas.ch/dam/jcr:f5650a4d-6e2e-4c06-bf98-aa8128ef5d11/FRM_gh_Lebenskostenbudget_aktuelle_Version_D_20260101.2026-01-21-10-58-14.pdf),
[Stichtag und Eintrittsalter (EDK)](https://edk.ch/de/bildungssystem-ch/obligatorium/primarstufe).

## Teilzeit und Kinderbetreuung

Unter **Szenarien**: Person, neues Pensum, Zeitraum und – optional – die eingesparten Betreuungskosten (leer =
Betreuungskosten der Kinder × Anteil der Reduktion). Pensum und Bruttolohn stehen unter Einstellungen bei der Person
(`personen[].pensum`).

| Grösse | Rechnung |
|---|---|
| Nettolohn | Bruttolohn × Reduktion, abzüglich Sozialabzüge (`kennzahlen.sozialabzug`, 6,4 %) und PK-Arbeitnehmeranteil |
| PK-Sparbeiträge | mit Sparbeitrag laut Ausweis proportional zum Pensum; sonst BVG-Minimum (voller Koordinationsabzug, Eintrittsschwelle) |
| Steuern | Ersparnis auf dem tieferen Nettolohn, abzüglich des wegfallenden Betreuungsabzugs |
| Saldo pro Jahr | − Nettolohn + Steuern + Betreuung; «ein Arbeitstag bringt» = Saldo pro aufgegebenen Arbeitstag (220 pro 100 %) |
| AHV | tieferes Durchschnittseinkommen über die Beitragsjahre; Haushalt mit Plafond (verheiratet) |
| PK | fehlende Sparbeiträge mit Zins bis zur Pensionierung, Rente mit Umwandlungssatz |

Gleiche aufeinanderfolgende Jahre werden zusammengefasst. Hinweise zu BVG-Eintrittsschwelle (unter 22'680 entfällt die
PK), Koordinationsabzug, Splitting bzw. Konkubinat und Risikoschutz.

## E-Steuerauszug der Bank

Viele Banken stellen einmal im Jahr einen **E-Steuerauszug** nach dem Standard eCH-0196 aus: Konten, Wertschriften,
Schulden, Erträge und Verrechnungssteuer per 31.12. Unter **Steuern → E-Steuerauszug der Bank** einlesen (oder als
`steuerauszug*.xml` bzw. `.pdf` in den Import-Ordner legen).

| Datei | Was die App übernimmt |
|---|---|
| XML (eCH-0196), direkt oder als Anhang im PDF | jedes Konto, Depot und jede Schuld mit Saldo per 31.12. ins Vermögen (Name wie beim Kontoauszug-Import, z. B. «Raiffeisen …1234»; Hypotheken als Hypothek), dazu die Totale |
| nur PDF | Totale aus dem Text: Steuerwert, Bruttoertrag A (mit VST) und B (ohne VST), Verrechnungssteueranspruch, Schulden, Schuldzinsen, Spesen |

Die Totale erscheinen in der Checkliste der Steuererklärung. Die Barcodes auf den letzten Seiten des PDFs liest die
App nicht (im App-Image fehlt ein Barcode-Leser) – darum ist die XML-Datei der vollständigste Weg. Ein erneutes
Einlesen derselben Bank und desselben Jahres ersetzt den früheren Auszug.

## Steuererklärung vorbereiten

Reiter «Steuererklärung» auf der Seite Steuern.

Die Seite **Steuererklärung** erstellt pro Steuerjahr (ab Oktober das laufende, sonst das Vorjahr) eine Checkliste aus
den Daten der App. Jeder Punkt ist markiert als «aus der App» (Wert vorhanden), «Beleg» (Dokument bereitlegen) oder
«fehlt» (Wert wäre zu erwarten, z. B. Saldo per 31.12. eines Kontos).

| Gruppe | Inhalt |
|---|---|
| Formales | Frist des Wohnkantons, Konkubinat (zwei Erklärungen), Quellensteuer, Kinder per 31.12. (Ausbildungsbestätigung ab 18) |
| Einkommen | Lohnausweise bzw. Rentenbescheinigungen, Zins- und Wertschriftenerträge |
| Abzüge | Säule 3a, PK-Einkäufe im Jahr, Kinderbetreuung, Prämien, Krankheitskosten, Spenden (Budget), Berufskosten |
| Liegenschaft | Eigenmietwert, Hypothekarzinsen (Budget oder Schätzung), Unterhalt |
| Vermögen per 31.12. | jedes Konto mit dem Saldo am nächsten zum 31.12. (höchstens 31 Tage daneben), Lebensversicherungen (Rückkaufswert), Wertschriften- und Guthabenverzeichnis aus dem E-Steuerauszug (Steuerwert, Erträge A/B, Verrechnungssteuer, Schulden und Schuldzinsen) |
| Vorjahr | Werte der letzten Veranlagung aus den Steuerdokumenten |

Abgehakte Punkte werden pro Jahr gespeichert. Ampel «Steuererklärung» in den 5 Monaten vor der Frist (rot in den
letzten 14 Tagen mit offenen Punkten).

## Verfügungen

**Namen:** In der App steht überall der Vorname (`personen[].name`). Verfügungen, Verträge, Briefe und der
Notfallordner schreiben Vor- und Nachname aus (`personen[].nachname`, bei Kindern `nachname` oder der des Elternteils).
Steht unter Einstellungen noch ein voller Name im Vornamenfeld, bietet die App «Namen aufteilen» an. Wird eine Person
umbenannt, führt die App Konten, Verträge, Dokumente, Verfügungen und Checklisten auf den neuen Namen nach.

Die Seite **Verfügungen** führt mit Fragen und Optionen zu einem Entwurf. Die App kennt Zivilstand, Kinder (eigene und
gemeinsame), Partner und Liegenschaft und füllt Vorgaben wie Geburtsdatum oder Vertretungsperson vor.

| Dokument | Fragen und Optionen | Form |
|---|---|---|
| Testament (je Person) | Ziel: Partner maximal begünstigen · Ehegatte Nutzniessung + ½ zu Eigentum (Art. 473 ZGB, mit gemeinsamen Kindern) · Kinder gesetzlich · eigene Quoten; Ersatzerben, Liegenschaft (Übernahme unter Anrechnung oder Wohnrecht), Vermächtnisse, Willensvollstrecker, Widerruf | vollständig von Hand, Ort, Datum, Unterschrift – oder Notar |
| Vorsorgeauftrag (je Person) | beauftragte Person, Ersatz, Bereiche (Personen-, Vermögenssorge, Rechtsverkehr), Liegenschaft verkaufen/belasten, Post und digitale Konten, Entschädigung, Anweisungen | von Hand oder Notar; Hinterlegung im Infostar eintragen |
| Patientenverfügung (je Person) | Vertretung, Ersatz, Ziel in aussichtsloser Lage, Wiederbelebung, Ernährung und Beatmung, Schmerztherapie, Organspende, Sterbeort, Seelsorge | schriftlich, datiert, unterschrieben; regelmässig bestätigen |
| Konkubinatsvertrag (nur Konkubinat) | Hausrat, Haushaltskosten, Liegenschaft, Darlehen, Ausgleich Kinderbetreuung, Trennung, gegenseitige Absicherung | schriftlich, beide unterschreiben |
| Begünstigung Säule 3a (je Person) | Stiftung, Konto, begünstigte Person, Voraussetzung (Ehe, 5 Jahre Lebensgemeinschaft, gemeinsame Kinder, Unterstützung), Anteil | Brief an jede Stiftung, Bestätigung verlangen |
| Ehevertrag (nur Ehe) | Güterstand bzw. Zuweisung des Vorschlags an den überlebenden Ehegatten (nur beim Tod), Eigengut, Geschäftsvermögen (Art. 199 ZGB), Liegenschaft | öffentliche Beurkundung (Notar) |
| Erbvertrag | gegenseitige Einsetzung oder Erbverzicht, Schlusserben, Verzichtende und Abfindung, Wiederverheiratung | öffentliche Beurkundung mit zwei Zeugen |
| Darlehen in der Familie | Geber, Nehmer, Betrag, Auszahlung, Zweck, Zins, Rückzahlung, Behandlung beim Tod des Gebers | schriftlich, beide unterschreiben |
| Schenkung bzw. Erbvorbezug | Gegenstand, Übergabe, Anrechnung beim Erbe und zu welchem Wert, Rückfall (Art. 247 OR), Auflagen | schriftlich; Liegenschaften beim Notar |

**Testament – wer erhält was?** Die Tabelle zeigt für jeden Erben den gesetzlichen Erbteil, den Pflichtteil und den
Anteil laut Entwurf, mit Betrag aus dem geschätzten Nachlass. Grundlage Erbrecht seit 2023: Ehegatte ½ neben
Nachkommen bzw. ¾ neben dem elterlichen Stamm; Pflichtteile Nachkommen und Ehegatte je ½ des gesetzlichen Erbteils,
Eltern keinen; Konkubinatspartner erben nur mit Testament. Verletzte Pflichtteile, Quoten ungleich 100 % und die
Erbschaftssteuer im Konkubinat werden angezeigt.

Der Entwurf lässt sich kopieren oder drucken (nur der Text) und im Nachlass-Fragebogen als «in Arbeit» vermerken.
Platzhalter in [eckigen Klammern] beim Abschreiben ersetzen. Die Entwürfe ersetzen keine Rechtsberatung – bei
Liegenschaften, Patchwork-Familien und grossen Vermögen notariell prüfen lassen.

## Notfallordner

Die Seite **Notfallordner** fasst zusammen, was Angehörige brauchen: Personen und Kinder, erste Schritte im Todesfall
(Zivilstandsamt, Testament einreichen, Banken, Hinterlassenenleistungen; im Konkubinat Ansprüche aktiv anmelden),
Konten mit letztem Saldo, Vorsorgeausweise und Leistungen im Todesfall, Versicherungen, Liegenschaft und offene Punkte
der Nachlass-Checkliste. Selbst erfasst (`notfall`): wichtige Kontakte (Rolle, Name, Telefon, Notiz), Ablageorte
(Testament, Vorsorgeauftrag, Passwort-Manager, Schlüssel …) und Hinweise. «Drucken» erzeugt eine Fassung ohne Menü
und Formulare (auch als PDF). Der Ordner enthält vertrauliche Angaben – ausgedruckt sicher aufbewahren.

Die **Meldeliste** sagt den Angehörigen, wen sie nach einem Todesfall benachrichtigen müssen – mit Namen aus deinen
Daten: Wohngemeinde, AHV-Ausgleichskasse, Arbeitgeber, Pensionskasse, 3a- und 3b-Anbieter, jedes Konto und jede
Hypothek, jede Versicherung.

## Zuzug in die Schweiz

Pro Person unter **Einstellungen** (bzw. `personen[].zuzug`) erfassen, wer wann in die Schweiz gezogen ist. Leer =
schon immer bzw. vor dem 21. Altersjahr in der Schweiz. Ein Datum in der Zukunft plant einen Zuzug.

| Feld | Wirkung |
|---|---|
| `datum` | AHV-Beitragsjahre höchstens ab Zuzug bis 65 (ohne IK-Auszug lückenlos ab Zuzug geschätzt); Erziehungsgutschriften und 3a-Nachzahlungen nur für Jahre in der Schweiz; Fristen nach dem Zuzug |
| `land` | Hinweis auf eine eigene Rente aus EU/EFTA-Staaten (Freizügigkeitsabkommen) bzw. auf Sozialversicherungsabkommen |
| `bewilligung` | B oder L (ohne Ehepartner mit Schweizer Bürgerrecht oder C): Quellensteuer – Abzüge für 3a und PK-Einkauf nur mit nachträglicher ordentlicher Veranlagung (Antrag bis 31. März; ab 120'000 Lohn obligatorisch) |
| `pk_eintritt`, `pk_vorher_ch` | Wer nie in einer Schweizer Kasse war: in den ersten 5 Jahren nach dem Eintritt höchstens 20 % des versicherten Lohns (`pk.versicherter_lohn`, sonst Bruttolohn) Einkauf pro Jahr (BVV 2 Art. 60b) – gilt im Optimierer |
| `rente_ausland_jahr`, `rente_ausland_ab` | Altersrente aus dem Ausland in heutigen Franken ab Bezugsalter in der Pensionslücke |
| `nov_beantragt` | Erinnerung zur ordentlichen Veranlagung entfällt |

Erinnerungen nach dem Zuzug: Anmeldung bei der Gemeinde (14 Tage), Krankenkasse (3 Monate, rückwirkend), Vorsorge aus
dem Ausland klären (3 Monate), Führerausweis und Fahrzeug (12 Monate). Die Karte «Zuzug in die Schweiz» unter Vorsorge
zeigt Jahre in der Schweiz, mögliche AHV-Jahre, Einkaufsgrenze, Quellensteuer und Rente aus dem Ausland.

## Nicht verheiratet (Konkubinat)

`haushalt.zivilstand: ledig` und unter `steuern.personen` je eine Steuererklärung erfassen (`person`,
`steuerbar_bund`, `steuerbar_kanton`, `staatssteuer`, `gemeindesteuer` bzw. `steuer_kanton_gemeinde`,
`grenzsteuersatz_kanton`, `kinder`). Dann gilt:

- getrennte Steuern; die Person mit `kinder: 1` erhält Elterntarif und Verheiratetentarif beim Bund
- Kapitalbezüge pro Person
- AHV ohne Plafonierung, aber auch ohne Witwen-/Witwerrente für den Partner
- PK-Lebenspartnerrente nur, wenn die Partnerschaft der Kasse gemeldet ist (`risiko.partner_bei_pk_gemeldet`)
- Hinweise zu Begünstigung und Erbschaftssteuer
- Steuern bezahlen: eigenes Steuerkonto pro Person (Rechnungen, Zahlungen, Guthaben)
- Vermögen pro Person; Amortisation: jede Person gleich viel aus eigenem Geld (Vergleich bei Fälligkeit)

Steuerdokumente legen fehlende Einträge unter `steuern.personen` bei der Übernahme selbst an.

## Ampeln

Grün = in Ordnung, gelb = prüfen, rot = handeln, grau = keine Daten. «Heute» zeigt die gelben und roten Bereiche
(höchstens fünf), der Teil «Alle Bereiche» alle als Kacheln (dringendste zuerst, mit Link); Ampeln stehen auch bei Kennzahlen, im Deckungscheck, bei Kündigungsterminen,
Risiko-Tabellen, Amortisation, PK-Einkauf, Szenarien, Dokumenten und Beratungen.

| Bereich | Grün | Gelb | Rot |
|---|---|---|---|
| Ruhestand | keine Lücke | Lücke bis 10 % des Bedarfs (Durchschnitt über die Entnahmejahre) | grössere Lücke |
| Finanzplan | Geld reicht in ≥ 90 % der Verläufe bis zum Endalter | ≥ 70 % | darunter |
| Liquidität | Konten ≥ Reserve | ≥ halbe Reserve | darunter |
| Tragbarkeit | ≤ 33 % | bis 38 % | darüber |
| Amortisation | Ziel erreicht | ≥ 80 % des Ziels | darunter |
| Steuern | 3a ausgeschöpft | 3a offen oder PK-Einkauf bei Grenzsatz ≥ 30 % prüfen | – |
| Steuerdokumente | aktuell, ohne Korrekturen | Korrektur der Veranlagung oder älter als 2 Jahre | – |
| Versicherungsschutz | vollständig | etwas zu prüfen | obligatorische/empfohlene Deckung fehlt |
| Kündigungsfristen | > 45 Tage | ≤ 45 Tage | ≤ 14 Tage |
| Invalidität | ≥ 70 % des Lohns | ≥ 55 % | darunter |
| Todesfall | Kapital ≥ Richtwert | ≥ 50 % oder Partnerrente nicht gemeldet | darunter |
| Krankenkasse | Franchisen passen | Optimierung spart ≥ 200 pro Jahr | – |
| Budget | gespart wie geplant | unter 90 % des Plans oder unter 6 Monaten Daten | mehr ausgegeben als eingenommen |
| Anlage | Aufteilung passt | über 20'000 ohne Zweck auf Konten oder Krypto über dem Richtwert | – |
| Sparen | Reihenfolge erfüllt | Notreserve oder teure Schulden offen bzw. Sparpotenzial reicht für Reserve, Schulden, 3a und Ziele nicht | – |
| Kinder | Lebenslauf passt | Ausbildungsende im Lebenslauf weicht von «Unterhaltsberechtigt bis» ab | – |
| Fahrzeuge | alles erfasst | MFK in 60 Tagen, Leasingende in 6 Monaten oder Versicherung fehlt | – |
| Solar & vZEV | Werte und Investition erfasst | Werte der vZEV-App oder Investition fehlen | Rechnungen der Mieter überfällig |
| Nachlass | Checkliste erledigt | Punkte offen | Konkubinat ohne Testament beider Personen |
| Steuererklärung | alle Punkte bereit | Punkte offen (in den 5 Monaten vor der Frist) | Punkte offen, Frist in 14 Tagen |
| Einstellungen | alle Werte plausibel | Werte prüfen | wichtige Werte fehlen oder sind unmöglich |
| Datenqualität | alle Werte geprüft | Werte aus Dokumenten oder Abgleichen unbestätigt bzw. veraltet | Widersprüche oder Beispielwerte der Vorlage |
| Liegenschaft | Fonds deckt die nächsten Erneuerungen | Fonds deckt die nächsten 2 Jahre nicht oder weniger gespart als empfohlen | überfällige Bauteile ohne genügend Fonds |
| Erinnerungen | nichts in den nächsten 30 Tagen | etwas innert 30 Tagen | etwas innert 7 Tagen oder überfällig |
| Daten | Saldi ≤ 45 Tage, keine TODO | bis 120 Tage oder TODO offen | älter |

## Plausibilität der Einstellungen

Jedes Feld unter **Einstellungen** hat eine Ampel: **grün** = vorhanden und plausibel, **gelb** = wahrscheinlich
falsch, veraltet oder fehlend (der Grund steht unter dem Feld; gerechnet wird trotzdem), **rot** = ein wichtiger Wert
fehlt oder ist unmöglich, **grau** = optional bzw. leer (Standard). Oben stehen die Anzahl je Farbe und die Liste
«Zu prüfen» mit Sprung zum Feld; die Übersicht zeigt die Ampel «Einstellungen».

| Beispiele | Ampel |
|---|---|
| Geburtsdatum fehlt oder ungültig, Pensionierungsalter ausserhalb 58–70, mehr AHV-Beitragsjahre als ab 21 möglich | rot |
| PK-Guthaben fehlt trotz Lohn über der BVG-Eintrittsschwelle, 3a-Beitrag über dem Maximum, Bedarf im Ruhestand fehlt, Kanton unbekannt | rot |
| Vorsorgeausweis älter als ein Jahr, Sparbeitrag fehlt (BVG-Minimum angenommen), Ausweis-Rente ÷ Kapital unplausibel | gelb |
| Jahreslohn unter 12'000 (Monatslohn?), kein 3a-Beitrag, Partner im Konkubinat nicht bei der PK gemeldet | gelb |
| Steuerwerte fehlen (verheiratet) bzw. pro Person im Konkubinat, Fälligkeit der Hypothek vorbei | rot bzw. grau, gelb |

## Vorschläge für die Weiterentwicklung

**Einstellungen → Vorschläge** zeigt, wo die App mit deinen Daten an Grenzen stösst – als Liste, die du anonymisiert an die
Entwicklung weitergeben kannst.

**Selbst abgehakt:** Die App merkt sich die offenen Vorschläge (Dokumente, kantonale Werte, Einstellungen). Kommt einer
nicht mehr vor, steht er unter «Erledigt» – «durch Update auf 0.31.0», wenn die Version seit dem letzten Auftreten
gewechselt hat (z. B. liest die neue Version ein Feld jetzt so, wie du es von Hand korrigiert hast), sonst «durch deine
Änderung». Taucht er wieder auf, ist er wieder offen. Was die aktuelle Version erledigt hat, steht auch im Text zum
Weitergeben.

| Quelle | Beispiel | Wichtigkeit |
|---|---|---|
| von Hand korrigierte Dokumente | «Hausrat (Mobiliar): «Prämie pro Jahr» falsch erkannt» | hoch |
| PDFs ohne Text (auch OCR erfolglos) | «Policen ohne Text – auch die Texterkennung (OCR) fand nichts» | hoch |
| Fehler im Protokoll seit dem Update (installierte Version; ohne Startzeile 30 Tage) | «ERROR: Seite ‹…› fehlgeschlagen – KeyError in seiten.py:wohnen» | hoch |
| nicht erkannte Felder, Arten, Sparten | «Veranlagung Kanton BL: «Direkte Bundessteuer» nicht erkannt» | mittel |
| Warnungen im Protokoll seit dem Update | gruppiert mit Anzahl | mittel |
| fehlende kantonale Werte | «Kanton ZG: Unterhaltspauschale Staatssteuer nicht hinterlegt» | mittel/tief |
| Einstellungen mit roter Ampel | nur Feldname, ohne Wert | tief |
| eigene Ideen | freier Text | mittel |

**Anonymisiert** werden Namen (Personen, Kinder, Kontakte, Arbeitgeber), Orte und Adressen, Policen- und
Kontonummern, Dateinamen, E-Mail, Telefon, IBAN, AHV-Nummer, Datumsangaben und Beträge (‹…›, ‹Datum›, ‹Betrag›).
Anbieter und Versicherer (z. B. «Mobiliar») und der Kanton bleiben stehen, weil die Erkennung je Anbieter und
Kanton angepasst wird.

**Usability:** Einmal am Tag (und auf Knopfdruck «Jetzt prüfen») zeigt die App alle Seiten mit deinen Daten an und
prüft sie automatisch. Pro Seite 100 Punkte minus Abzüge:

| Prüfung | Abzug |
|---|---|
| Seite sehr lang (mehr als 8 Karten) bzw. sehr viel Text | 2 pro Karte (höchstens 12) bzw. 4–8 |
| Tabelle mit mehr als 5 Spalten ohne Kartenansicht (scrollt auf dem Handy seitlich) | 6 |
| Sehr lange Kartenliste auf dem Handy (mehr als 240 Zellen) bzw. Tabelle mit mehr als 40 Zeilen | 6 bzw. 4 |
| Sehr grosses Formular (50 Felder und mehr mit einem Knopf) | 4 |
| Eingabefelder ohne Beschriftung | 2 pro Feld (höchstens 10) |
| Mehr als 6 Kennzahlen in einer Reihe, Diagramme ohne Beschreibung | 4 bzw. 2 pro Fall |
| Ladezeit über 1 / 2 / 5 Sekunden (auch aus den Leistungsmessungen) | 5 / 10 / 20 |
| Seite lässt sich nicht anzeigen | 40 |

Zugeklappte Teile zählen nicht; Notfallordner und Jahresbericht sind zum Drucken gedacht und dürfen lang sein.

Der Gesamtscore ist das Mittel aller Seiten minus Abzüge für die **Darstellung**: Kontrast der Farben (Text, grauer
Text, Links, Ampelfarben, Text auf Knöpfen) in Hell und Dunkel nach WCAG, mindestens 4.5:1. Die gefundenen Punkte
stehen in der Liste (Bereich «Usability») und mit dem Score pro Seite im Text zum Weitergeben – sie enthalten nur
Seitennamen und Mengen. Formulare ab 8 Feldern blenden bei Änderungen unten eine Leiste «Ungespeicherte Änderungen –
Speichern» ein.

**UX:** Usability fragt, ob man die App gut bedienen kann (automatisch geprüft). UX fragt, wie die App als Ganzes
erlebt wird – Nutzen, Vertrauen, ob die Daten gepflegt bleiben. Der UX-Score (0–100) setzt sich zusammen aus:

| Teil | Gewicht | Grundlage |
|---|---|---|
| Befragung | 40 % | Kurzbefragung alle 90 Tage: UEQ-S (8 Gegensatzpaare von −3 bis +3: Bedienung = pragmatische, Erleben = hedonische Qualität; über +0,8 positiv, unter −0,8 negativ) plus «Ich vertraue den Zahlen» und «Die App hilft bei Entscheiden» (1–5) |
| Verhalten | 40 % | letzte 90 Tage, angelehnt an das HEART-Modell: Wochen mit Nutzung, Anteil geöffneter Seiten, Formulare ohne Eingabefehler, Aktualität der Daten (Saldi der Bankkonten bis 35 Tage, PK-Ausweis bis 15 Monate, Erinnerungen nicht länger als 30 Tage offen) |
| Usability | 20 % | automatischer Score der aktuellen Version |

Fehlt ein Teil, zählen die übrigen im gleichen Verhältnis. Die Karte zeigt die Teilwerte, den Verlauf und Hinweise
(z. B. Seiten, die nie geöffnet werden, Formulare mit vielen Eingabefehlern, veraltete Saldi, tiefes Vertrauen); sie
stehen auch in der Liste (Bereich «UX»). Aufgezeichnet werden nur Seitenname, Zeit und ob ein Formular einen
Eingabefehler hatte – in der eigenen Datenbank, Einträge älter als 400 Tage werden gelöscht. Ausschalten mit
`ux.aufzeichnen: false`. Wenn die Befragung fällig ist, kommt eine Erinnerung – auch 14 Tage nach grösseren
Änderungen an der Bedienung, damit der Score die neue Fassung misst.

**Weitergeben** geschieht nie automatisch: Den Text unten kannst du prüfen, kopieren, als `.md` herunterladen oder
mit «Als GitHub-Issue öffnen» auf GitHub vorbefüllt öffnen (abgeschickt wird erst mit «Submit»; Issues sind
öffentlich). Was du nicht weitergeben willst, blendest du aus; Weitergegebenes markierst du als gemeldet – beides
kommt nicht mehr in den Text und lässt sich wieder einblenden.

Probleme mit demselben Dokument stehen in **einer Zeile** mit allen betroffenen Feldern, z. B. «Hausrat (Mobiliar):
«Prämie pro Jahr», «Kündigungsfrist (Monate)» falsch erkannt».

**Anonymisierte Textauszüge** (Häkchen unter «Weitergeben», standardmässig aus) helfen, die Erkennung zu verbessern,
ohne die PDFs zu schicken. Pro betroffenem Dokument kommen nur die Zeilen rund um die betroffenen Felder in den Text
(bei nicht erkannter Sparte oder Art der Briefkopf), höchstens 40 Zeilen und 20 Dokumente; gleiche Vorlagen (z. B.
die Steuererklärung beider Personen) nur einmal. Zuoberst stehen Zeilen «# Korrektur …» mit der Richtung der
Korrektur ohne Beträge: kleine Ganzzahlen (Monate) als «erkannt 1, richtig 3», Beträge als Verhältnis («richtig ≈
erkannt × 12»), Daten als Abstand in Jahren. Die Seite zeigt, wie viele Auszüge angehängt sind und warum einer fehlt.
Steuerbeträge, die von Hand zu einer Steuererklärung erfasst wurden, gelten nicht als Erkennungsfehler (sie stehen
nur in Veranlagung bzw. Rechnung):

| Was | Wie |
|---|---|
| Ziffern | jede durch 9 ersetzt: «CHF 9'999.99», «99.99.9999» – das Format bleibt erkennbar |
| Namen, Orte, Policen- und Kontonummern aus deinen Daten | ‹…› |
| Zeilen mit Anrede (Herr, Frau), Postleitzahl und Ort, Strasse und Hausnummer, IBAN, AHV-Nummer, E-Mail | weggelassen |
| Zeilen mit Personalien (Geburtsdatum, Nationalität, versicherte Person) und Gesundheitsangaben (Vorbehalte, Erkrankungen, Verletzungen) | weggelassen |

Lies den Text trotzdem durch, bevor du ihn weitergibst – Namen, die nirgends in der App stehen, kann sie nicht kennen.

**Leistung.** Die App misst laufend, pro Version:

| Was | Beispiel |
|---|---|
| Ladezeit jeder Seite und Aktion | «finanzplan» Ø 166 ms, längster 210 ms |
| Rechenzeit der grossen Berechnungen | Finanzplan, Ampeln, Erinnerungen, Pensionslücke, Kassenvergleich, Abos, Texterkennung, Neu-Sichten |
| Hintergrundaufgaben | Kurse, Zinsen und Monatsstand; Sensoren schreiben |
| System und Daten | Kerne, Last, freier Arbeitsspeicher, Speicher der App, Grösse von Datenbank und Dokumenten, Anzahl Datensätze |

Die Karte «Leistung» zeigt alles mit Ampel und dem Mittel der Vorversion. Daraus entstehen Vorschläge im Bereich
«Leistung»: Seiten oder Aktionen ab 1,5 s im Mittel, Berechnungen ab 0,8 s, alles, was gegenüber der Vorversion
deutlich langsamer wurde, Texterkennung über einer Minute pro Dokument, Datenbank über 100 MB, knapper
Arbeitsspeicher oder hohe Last. Die Messwerte (nur Zeiten und Mengen, keine Inhalte) stehen im Text zum Weitergeben.

**Zwischenspeicher.** Ampeln, Erinnerungen, Finanzplan, Steuererklärung, Pensionslücke, Vertragsliste und Vorschläge laufen
auf fast jeder Seite und im Hintergrund. Ihre Ergebnisse verwendet die App wieder, bis sich etwas ändert: jede
gespeicherte Änderung an Datenbank oder Konfiguration (auch aus dem Hintergrund) gilt sofort, spätestens nach 10
Minuten wird ohnehin neu gerechnet. Aufrufe mit und ohne heutiges Datum teilen sich einen Eintrag. Die Karte
«Leistung» zeigt den Anteil der Treffer. Die Sensoren werden parallel an Home Assistant gesendet (höchstens vier
gleichzeitig); antwortet Home Assistant mit 502–504 (z. B. beim Neustart), versucht die App es zweimal nach und warnt
erst, wenn auch der nächste Durchlauf scheitert.

**Neu sichten** liest den Text eines Dokuments nur noch neu, wenn bisher keiner gespeichert ist (z. B. bei Scans);
sonst läuft nur die Erkennung mit dem gespeicherten Text – das PDF ändert sich ja nicht.

## Dokumente verwalten und löschen

Unter **Dokumente** (Gruppe App) stehen alle hochgeladenen Policen, Vorsorge- und Steuerdokumente sowie die Buchungen pro
Konto in einer Liste: Bereich, Art, Person, Datum, Dateigrösse und ein Link zum Original. Oben zeigen Kennzahlen die
Anzahl Dokumente mit Datei, den belegten Speicher, Duplikate und Dokumente ohne lesbaren Text (gescannt); mit den
Reitern lässt sich nach Bereich filtern.

| Aktion | So geht's |
|---|---|
| ein Dokument löschen | «Löschen» in seiner Zeile |
| mehrere löschen | Kästchen ankreuzen (Kästchen im Tabellenkopf wählt alle) → «Ausgewählte löschen» |
| alle eines Bereichs bzw. alle | Reiter wählen → «Alle … löschen» |
| Duplikate entfernen | «Duplikate löschen» – behalten wird jeweils das älteste Dokument |

Dieselben Knöpfe (einzeln und Auswahl) gibt es direkt in den Listen bei Versicherungen, Vorsorge und Steuern.
Gelöscht werden der Eintrag und die Originaldatei; eine Datei, die noch von einem anderen Eintrag genutzt wird (z. B.
Grund- und Zusatzversicherung aus derselben Police), bleibt erhalten. Bereits in die Einstellungen übernommene Werte
bleiben bestehen. Löschen lässt sich nicht rückgängig machen – vorher ggf. eine Sicherung erstellen.

**Duplikate:** Wird eine Datei hochgeladen (oder in den Import-Ordner gelegt), die inhaltlich schon vorhanden ist,
liest die App sie nicht erneut ein und meldet «Bereits hochgeladen».

## Dokumente neu sichten

Die Originale aller hochgeladenen Policen, Vorsorge- und Steuerdokumente liegen im Datenordner. Nach jedem
App-Update liest die App sie einmal im Hintergrund mit der neuen Erkennung neu; unter Einstellungen → «Dokumente neu
sichten» (oder mit dem Knopf bei den Listen) geht das jederzeit.

| Fall | Verhalten |
|---|---|
| automatisch erkannte Werte | werden mit den neu erkannten ersetzt |
| von Hand oder per KI bearbeitet | Werte bleiben, nur der Text wird erneuert – ausser «auch bearbeitete Dokumente» ist gewählt |
| Vorsorge- oder Steuerdokument bereits übernommen, Werte geändert | wieder «noch nicht übernommen» – neue Werte prüfen und übernehmen |
| Krankenkassen-Police | geänderte Werte gehen in den Krankenkassen-Rechner; eine neu erkannte Zusatzversicherung wird eigener Vertrag |
| Person bei Vorsorge- und Steuerdokumenten | bleibt wie gewählt |
| Buchungen (Budget) | werden mit den aktuellen Regeln neu kategorisiert |
| Originaldatei fehlt (z. B. aus einer Liste erfasst) | bleibt unverändert |

Das Ergebnis (geprüft, geändert, neu, belassen) steht auf der Karte – mit einer Tabelle aller geänderten Werte
(Dokument, Feld, vorher, neu) – und im Protokoll; nach einem Update mit
Änderungen erscheint 14 Tage lang ein Hinweis auf «Heute» (Kennzahlen & Hinweise).

## Uploads und Dateigrösse

Home Assistant leitet pro Anfrage höchstens 16 MB an die App weiter. Wählt man mehrere Dateien, schickt der Browser
sie einzeln (Fortschritt im Statusfenster, am Schluss eine gemeinsame Meldung). Eine einzelne Datei über 16 MB lässt
sich nicht hochladen – solche Dateien in den Import-Ordner kopieren (siehe unten) oder als PDF verkleinern.

Gescannte PDFs (nur Bilder, kein Text) liest die App mit Texterkennung (OCR, tesseract) – einmal beim Hochladen
bzw. beim ersten Neu-Sichten; danach wird der erkannte Text wiederverwendet. Standard: Deutsch, die ersten 6 Seiten,
mit niedrigster Priorität und höchstens zwei Seiten parallel, damit Home Assistant flüssig bleibt (auf dem
Raspberry Pi etwa 10–30 Sekunden pro Seite). Französische oder italienische
Dokumente: im YAML-Editor `ocr: sprachen: deu+fra` (bzw. `+ita`) – jede Sprache kostet Zeit; `ocr: max_seiten`
begrenzt die Seiten.

Neu sichten läuft im Hintergrund, die App bleibt bedienbar; oben auf jeder Seite steht der Fortschritt
(«7 von 25 – gerade: …»).

Jedes hochgeladene Dokument zeigt eine Ampel für den ausgelesenen Text: **rot** = kein Text gefunden (auch die
Texterkennung fand nichts – Werte von Hand eintragen, mit KI auslesen oder besser scannen), **gelb** = sehr
wenig Text, **grün** = Text vorhanden. In der Vertragsliste der Versicherungen führt «PDF öffnen» direkt zum Original;
grau heisst dort: aus einer Liste erfasst, ohne Dokument.

## Persönliche Daten und Import-Ordner

![Dokumentverarbeitung](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/dokumente.svg)

Persönliche Daten gehören **nicht** ins GitHub-Repository. Kopiere sie (Samba, File editor oder Studio Code Server)
in den Import-Ordner der App: `/addon_configs/<…>_finanz/import/` (in der App `/config/import/`). Die App liest ihn
beim Start und mit «Einstellungen → Import-Ordner jetzt einlesen» ein und verschiebt erledigte Dateien nach
`import/erledigt/`.

| Datei | Wirkung |
|---|---|
| `finanz.yaml` | ersetzt die Konfiguration (vorherige Fassung als `finanz.yaml.bak`) |
| `vermoegen*.csv` | Konten und Saldi (`Datum;Konto;Saldo;Art;Person`) |
| `bank*.csv`, `konto*.csv` (auch `.xml`/`.zip` im Format camt.053, `camt*.zip`) | Kontoauszug aus dem E-Banking (Monatssaldi und Buchungen) |
| `versicherungen*.csv` | Versicherungsliste (`Versicherung;Anbieter;Betrag;Person;Summe;Notiz`) |
| `versicherung*.pdf`, `police*.pdf` | Versicherungsvertrag analysieren |
| `depot*.csv` | Wertschriften-Positionen (`Datum;Depot;ISIN;Name;Kategorie;Währung;Menge;Kurs;Wert CHF`) |
| `praemien*.csv` | Prämien aller Krankenkassen (Prämien_CH.csv des BAG) |
| `steuerauszug*.xml`, `steuerauszug*.pdf` | E-Steuerauszug der Bank (eCH-0196): Saldi per 31.12. ins Vermögen, Totale in die Steuererklärung |
| `steuer*.pdf`, `veranlagung*.pdf` | Steuerdokument analysieren |
| übrige `*.pdf` | Vorsorgedokument (Vorsorgeausweis, 3a-, 3b-, IK-Auszug) analysieren |

## Datenqualität und Annahmen

**Woher kommt die Zahl?** Die wichtigsten Kennzahlen (Heute → Kennzahlen & Hinweise: Nettovermögen, Einkommen im Ruhestand,
Pensionslücke, Steuern, 3a-Ersparnis) haben ein kleines «i»: aufgeklappt steht, wie die Zahl gerechnet wird und aus
welchen Werten – jeweils mit Herkunft, Stand und Status. Ein «!» statt «i» heisst: mindestens ein Wert ist noch ein
Beispielwert der Vorlage, die Zahl stimmt so nicht.

**Herkunft:** Jedes Speichern der Einstellungen notiert, welche Werte sich geändert haben und woher sie kommen –
«von Hand» (Formular, gilt als bestätigt), ein Dokument (z. B. «Vorsorgeausweis Pensionskasse ASGA 2026-01-01»), ein
automatischer Abgleich, ein Import oder eine übernommene Simulation. Werte aus der Zeit vor der Aufzeichnung (vor
0.55) haben die Herkunft «unbekannt».

**Seite Datenqualität** (Reiter unter Einstellungen):

| Status | Bedeutung |
|---|---|
| Beispielwert der Vorlage | persönlicher Wert (Lohn, PK, Steuern, Liegenschaft …) noch wie in der Vorlage – zuerst ersetzen |
| zu prüfen | aus einem Dokument, Abgleich oder Import und noch nicht bestätigt |
| veraltet? | jährlich wechselnder Wert (Lohn, PK, 3a, Steuern), seit 15 Monaten nicht geändert oder bestätigt |
| Herkunft unbekannt | vor der Aufzeichnung gesetzt |
| bestätigt / von Hand | geprüft |
| Standardwert | Annahme der App (z. B. Teuerung), siehe Annahmen |

Oben stehen nur Werte, die Aufmerksamkeit brauchen (inkl. Plausibilitätsprüfung); die übrigen sind aufklappbar.
Bestätigen einzeln per Häkchen oder «Alle unauffälligen bestätigen».

**Widersprüche:** Die App prüft, wo sie dieselbe Grösse doppelt kennt – Einstellungen gegenüber dem neuesten
Vorsorgeausweis, 3a-Auszug, IK-Auszug und der neuesten Veranlagung bzw. Steuererklärung (ausser der Wert wurde
danach von Hand gesetzt oder bestätigt), Hypothek unter Wohnen gegenüber den Hypothek-Konten, Lohn gegenüber den
Lohneingängen der Buchungen, steuerbares Einkommen gegenüber dem Lohn und das Nettovermögen gegenüber der Summe der
Konten. Ampel «Datenqualität» rot bei Widersprüchen oder Beispielwerten.

**Seite Annahmen:** Teuerung, Lohnentwicklung, Anlagerisiko (mit den Renditen und Schwankungen dahinter), Zinsen,
Bedarf, Kapitalverzehr, Endalter des Finanzplans sowie PK-Zins und Umwandlungssatz pro Person – mit Standard,
Begründung und wo sie wirken, direkt änderbar; darunter die gesetzlichen Werte des Jahres.

## Konfiguration

Alles steht in `finanz.yaml`; fehlende Schlüssel ergänzt die App aus der Vorlage. Bearbeiten über das Formular
oder **Einstellungen → Daten & Import → Experte**.

| Abschnitt | Inhalt |
|---|---|
| `haushalt` | Name, Zivilstand (`verheiratet`/`ledig`), Kanton, `kinder[]` (siehe [Kinder](#kinder) und [Lebenslauf](#lebenslauf-der-kinder)), Bedarf im Ruhestand, Kapitalverzehr |
| `personen[]` | `name` (Vorname, Anzeige in der App), `nachname` (für Verfügungen und Schreiben), Geburtsdatum, Pensionierungsalter, Bruttolohn, Sparpotenzial; `ahv`, `pk` (inkl. Ausweis-Prognose, versicherter Lohn, Einkäufe, Kapitalbezug), `risiko`, `saeule3a` (mit 3a-Konten unter Vermögen nachgeführt: `guthaben`, `konten`, `anteile`), `zuzug` |
| `steuern` | Haushaltswerte (verheiratet) oder `personen[]` (Konkubinat): `staatssteuer` und `gemeindesteuer` laut Veranlagung, `gemeindesteuerfuss` (% der Staatssteuer), `steuer_kanton_gemeinde` (Total = Summe; ist nur das Total bekannt, teilt die App es mit dem Steuerfuss auf), steuerbares Vermögen und Vermögenssteuer, Kapitalbezugssätze Kanton, Splitting für den Heiratsvergleich |
| `wohnen` | Wert, Eigenmittel, Zins, Eigenmietwert (Staat, ganze Liegenschaft), `eigenmietwert_bund`, `vermietet_anteil`, `zimmer`, `zimmer_ungenutzt`, `selbstnutzung_seit`, Mieteinnahmen, Fälligkeit, Amortisationsziel und -maximum, Reserve, `nicht_antasten`, `verpfaendet` (Name mit der Person, z. B. «3a Mobiliar Anna»), `steuer_bezug_verpfaendet`, `verpfaendet_aufloesen` (`faelligkeit`/`pension`), `vergleich_zins`, `vergleich_ertrag`, `strategie`, `liegenschaft` |
| `erinnerungen` | `benachrichtigung`, `steuererklaerung_frist` (leer = Kanton), `fristerstreckung`, `eigene` |
| `krankenkasse` | `personen[]` (Prämie, Franchise, Kosten, Modell, Unfall, Angebote), `rabatt_modell`, `unfall_anteil`, `region` (Prämienregion; leer = aus der Police) |
| `anlage` | `risiko`, `zins_konto`, `zins_sicher`, `krypto_max` |
| `fruehpension` | `pk_kuerzung_uws` |
| `waehrungen` | `kurse`, `automatisch` |
| `notfall` | `kontakte[]`, `ablage`, `notizen` (Seite Notfallordner) |
| `nachlass` | `zusammen_seit`, `anteil_immobilie`, `erbschaftssteuer` (überschreibt den Kanton), `checkliste`, `fragebogen` (Antworten der Fragebögen) |
| `verfuegungen` | Antworten der Entwürfe pro Art und Person bzw. Haushalt (siehe [Verfügungen](#verfügungen)) |
| `sensoren` | `aktiv`, `praefix` |
| `ki` | `aktiv`, `entity` |
| `berater` | `situation`, eigene `profile` |
| `annahmen` | Lohnentwicklung (real), `teuerung`, Rendite |
| `budget` | `regeln` (Stichwort → Kategorie) |
| `wertschriften` | `ter` (laufende Fondskosten in % pro ISIN) |
| `ziele` | Lebensziele: `name`, `betrag`, `jahr`, `art` (muss/wunsch); der Ersatz von Fahrzeugen kommt automatisch dazu |
| `finanzplan` | `bis_alter` (Standard 95), `kinderkosten` (`false` = Kinderkosten nicht einrechnen) |
| `fahrzeuge` | pro Auto Name, Antrieb, Halter/in, Erstzulassung, Kauf, Wert, Kilometer, Verbrauch, Gewicht, Kosten, Leasing, Ersatz (siehe [Fahrzeuge](#fahrzeuge)) |
| `ux` | `aufzeichnen` (Standard `true`): Seitenaufrufe und Formulare für den UX-Score lokal aufzeichnen (siehe [Vorschläge](#vorschläge-für-die-weiterentwicklung)) |
| `steuerzahlung` | Bezug der Steuern: `faellig_kanton`, `faellig_gemeinde` (MM-TT), `verguetungszins`, `verzugszins`, `raten` (einmal/monatlich), `gemeinde_separat` (Aufteilung über `steuern.gemeindesteuerfuss`; siehe [Steuern bezahlen](#steuern-bezahlen)) |
| `solar` | Solaranlage und vZEV: Investition, Förderung, Komponenten, Stromkosten, Präfix der vZEV-Sensoren, Jahreswerte von Hand; `werte_vzev` füllt die App (siehe [Solar und vZEV](#solaranlage-und-vzev)) |
| `ocr` | `sprachen` (Standard `deu`, z. B. `deu+fra`), `max_seiten` (Standard 6) |
| `kennzahlen` | AHV, BVG, 3a, Bundessteuertarif und Abzüge, Tragbarkeit, Kinderabzüge, `vermoegen_promille`, `individualbesteuerung_ab` (Stand 2026) |

Die Kennzahlen werden in der Regel alle zwei Jahre (AHV/BVG) bzw. jährlich (3a, Steuertarif, Abzüge) angepasst
und lassen sich im YAML-Editor überschreiben.

## Rechenmodell

Alle Beträge in heutigen Franken. **Teuerung** (`annahmen.teuerung`, Standard 1 % pro Jahr; 0 = ohne): Prognosen,
die nominal sind (Altersguthaben laut Vorsorgeausweis bzw. Hochrechnung, 3a, Kapitalbezugssteuer), werden bis zur
Pensionierung mit der Teuerung abgezinst. Der Kapitalverzehr rechnet mit der realen Rendite (Entnahmerendite minus
Teuerung). PK-Renten werden meist nicht angepasst und verlieren im Ruhestand jedes Jahr Kaufkraft; die AHV folgt dem
Mischindex (Mittel aus Preisen und Löhnen) und wächst real um die Hälfte der realen Lohnentwicklung. Die
Pensionslücke steht deshalb für den Beginn, im Durchschnitt über die Entnahmejahre und nach 20 Jahren; die Ampel
nimmt den Durchschnitt.

**AHV.** Monatliche Vollrente nach Rentenskala 44 als stetige Formel (bis 15'120: Minimalrente, bis 45'360: 74 %
der Minimalrente + 13/600 des Einkommens, darüber 104 % + 8/600, höchstens Maximalrente). Teilrente = Vollrente ×
Beitragsjahre ÷ 44. Beitragsjahre = bisherige + künftige bis 65 (bei Frühpensionierung als Nichterwerbstätige weiter
bezahlt). Verheiratete: Einkommen beider gemittelt (Splitting), Erziehungsgutschriften (3 × jährliche Minimalrente
pro Jahr mit Kind unter 16) hälftig; Summe höchstens 150 % der Maximalrente. Vorbezug −6,8 % pro Jahr, Aufschub
nach Tabelle. 13 Monatsrenten pro Jahr. IV-Rente ≈ Altersrente ohne 13. Rente, Kinderrenten 40 %, Witwen-/Witwerrente
80 %. Mit einer Rentenvorausberechnung der Ausgleichskasse pro Person unter Einstellungen `ahv.rente_monat_ausweis`
(Altersrente pro Monat mit 65, ohne 13. Rente) bzw. `ahv.iv_rente_monat` (Invalidenrente pro Monat) eintragen – oder
das PDF hochladen, die App übernimmt die Altersrente. Dann rechnet die App damit statt mit der Schätzung (Vorbezug,
Aufschub und Plafond Ehepaar gelten weiter); auf der Seite Vorsorge steht «laut Vorausberechnung».

**Pensionskasse.** Jährlich: Guthaben × (1 + Zins) + Sparbeitrag + Einkauf. Sparbeitrag laut Ausweis, sonst
BVG-Minimum (koordinierter Lohn × Altersgutschrift 7/10/15/18 %). Mit Ausweis-Prognose: Alterskapital und
Umwandlungssatz der Kasse, geplante Einkäufe mit Zins dazu. Rente = Guthaben ohne Kapitalanteil × Umwandlungssatz.

**Säule 3a.** Guthaben × (1 + Rendite) + Beitrag bis zur Pensionierung.

**Pensionslücke.** Einkommen ab dem Jahr, in dem alle pensioniert sind = AHV + PK-Renten + Kapitalverzehr
(Annuität aus 3a, PK-Kapital und freiem Vermögen nach Kapitalbezugssteuer über die eingestellten Jahre und
Rendite). Der Bedarf versteht sich inkl. Steuern.

**Steuern.** Direkte Bundessteuer exakt nach Tarif (Verheirateten- bzw. Elterntarif mit CHF 263 pro Kind oder
Grundtarif, Höchstsatz 11,5 %). Staats- und Gemeindesteuer als Kurve durch die letzte Veranlagung:
Steuer(x) = Steuer_ref × (x ÷ Einkommen_ref)^e, mit e so gewählt, dass beim Referenzeinkommen genau der
Grenzsteuersatz gilt – grosse Abzüge sinken so progressiv statt linear. Kapitalleistungen: Bund ein Fünftel des
Tarifs, Kanton mit effektivem Satz aus `steuern.kapitalbezug_kanton` (Schätzwerte – mit dem kantonalen Rechner
ersetzen). Gestaffelt: ein 3a-Konto pro Jahr, das letzte im Pensionsjahr, frühestens ab 60.

**Wohnen.** Tragbarkeit = (Hypothek × 5 % + Unterhalt/Nebenkosten + Amortisation der 2. Hypothek über 66,7 % in
höchstens 15 Jahren bzw. bis zur Pensionierung) ÷ (Bruttoeinkommen + 80 % der Mieteinnahmen), höchstens 33 %.
Belehnung höchstens 80 %, mindestens 10 % Eigenmittel ohne PK. Wegfall Eigenmietwert: heute versteuerter Saldo
(Eigenmietwert − Schuldzinsen − 20 % Unterhaltspauschale) × Grenzsteuersatz.

**Erkennung von Dokumenten.** Lokal mit Mustern aus der Textebene des PDFs (erste 40 Seiten); gescannte PDFs ohne
Text zuerst per Texterkennung (siehe [Uploads und Texterkennung](#uploads-und-dateigrösse)). Kontoauszüge im Format
camt.053 und E-Steuerauszüge als XML (eCH-0196) werden direkt aus den Datenfeldern gelesen. Nicht erkannte Werte von
Hand eintragen oder per KI auslesen.

## KI (optional)

In Home Assistant eine KI-Integration mit KI-Aufgabe einrichten (z. B. OpenAI, Anthropic, Google), dann unter
Einstellungen «KI-Aufgabe nutzen» auf ja und optional die Entität setzen. Genutzt für Berater sowie zum Auslesen von
Verträgen, Vorsorge- und Steuerdokumenten. Dabei verlassen Dokumenttext bzw. Planungsdaten Home Assistant in
Richtung des gewählten KI-Anbieters.

## Daten, Sicherung und Sicherheit

![Architektur](https://raw.githubusercontent.com/khu1985/finanz-ha/main/docs/architektur.svg)

| Datei / Ordner | Inhalt |
|---|---|
| `finanz.yaml` | Konfiguration; frühere Fassung als `finanz.yaml.bak` |
| `finanz.sqlite` | Konten, Saldi, Buchungen, Verträge, Vorsorge- und Steuerdokumente, E-Steuerauszüge, Wertschriften-Positionen, Krankenkassen-Prämien des Kantons, Monatsstände, Kurse, Beratungen, erledigte und gesendete Erinnerungen, Status und Verlauf der Vorschläge, Leistungsmessungen pro Version |
| `versicherungen/`, `vorsorge/`, `steuern/` | hochgeladene PDFs |
| `import/` | Import-Ordner, erledigte Dateien unter `import/erledigt/` |
| `finanz.log` | Protokoll (rotiert bei 1 MB) |

Alles liegt im Konfigurationsordner der App und ist im Home-Assistant-Backup enthalten. Ohne KI braucht die App
kein Internet; nur die Wechselkurse der EZB (optional, täglich), die Hypothekarzinsen der SNB (bei Wohneigentum,
täglich) und die Krankenkassen-Prämien des BAG (auf Knopfdruck) werden geholt – dabei gehen keine eigenen Daten hinaus. Sie läuft nur über Ingress (kein offener Port) und mit eigenem AppArmor-Profil (`apparmor.txt`) –
zusammen Sicherheitsbewertung 8. `homeassistant_api` wird nur für die optionale KI-Aufgabe und die
Benachrichtigungen und Sensoren genutzt.

Im Home Assistant beantwortet die App nur Anfragen des Ingress-Proxys (172.30.32.2); andere Apps im internen Netz
erhalten «403 – Nur über Home Assistant erreichbar». Lokal zum Entwickeln (ohne `SUPERVISOR_TOKEN`) ist sie offen.

Empfehlungen:

- Backups verschlüsselt lassen und den Schlüssel getrennt aufbewahren – sie enthalten alle Dokumente im Klartext.
- Zwei-Faktor-Anmeldung für alle Admin-Konten; die App sehen nur Admins.
- Samba/File editor nur bei Bedarf und mit starkem Passwort; `import/erledigt/` ab und zu leeren.
- KI nur mit einem Anbieter, dem man Policen und Steuerdokumente anvertraut (oder lokal, z. B. Ollama).
- Fernzugriff über Nabu Casa oder VPN, keine Portweiterleitung.

## Fehlersuche

- **App startet nicht:** App-Protokoll in Home Assistant ansehen; bei «Permission denied» betrifft es meist das
  AppArmor-Profil – bitte melden.
- **Seite zeigt «Fehler»:** meist ein Wert im falschen Format (z. B. Text statt Zahl, Datum nicht `JJJJ-MM-TT`).
  Details im Protokoll der App; Konfiguration im YAML-Editor korrigieren oder `finanz.yaml.bak` zurückholen.
- **Dokument erkennt nichts:** «Ausgelesener Text» auf der Dokumentseite prüfen. Ist er leer, fand auch die
  Texterkennung nichts (unscharfer oder schräger Scan) – neu scannen (300 dpi, gerade) und nochmals hochladen.
- **Bank-Import meldet «Keine Kopfzeile»:** Den Auszug als camt.053 (XML/ZIP) oder CSV exportieren, nicht als PDF
  oder Excel; eine CSV-Kopfzeile muss eine Datums- und eine Betrags- oder Saldo-Spalte enthalten.
- **E-Steuerauszug liefert nur Totale:** Aus dem PDF liest die App nur die Summen. Für Konten und Depots die XML-Datei
  der Bank einlesen (falls angeboten).
- **Keine Benachrichtigung:** Namen des Notify-Dienstes in Home Assistant unter Entwicklerwerkzeuge → Aktionen prüfen;
  Fehler stehen im Protokoll.
- **Import-Ordner liest nichts:** Dateinamen prüfen (siehe Tabelle); fehlerhafte Dateien bleiben im Ordner, der
  Grund steht im Protokoll.
- **Vorabversion testen:** `https://github.com/khu1985/finanz-ha#tests` als Repository hinzufügen.
