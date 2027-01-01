# fmaur.ch – lokaler Entwurf

[GitHub und Hostfactory einrichten](FREIGABE.md)

In VS Code diesen Ordner öffnen. Im PowerShell-Terminal mit Python 3.11 oder neuer

    python build.py
    python check.py
    python -m unittest
    Start-Process .\dist\index.html

Es sind keine Zusatzpakete nötig. Nur selbst geprüfte GPX-Dateien mit trkseg und trkpt verwenden.
Die Streckenzeichnung zeigt die Form der Route ohne Kartenhintergrund. Zeitstempel und Rohdaten
werden nicht in die Seite kopiert. Start und Ende können trotzdem erkennbar sein.

## Eine Tour pflegen

1. Einen Unterordner von touren kopieren und einen eindeutigen Namen wie 2026-07-12-rigi geben.
   Der Name wird Teil der Adresse. Nach der Veröffentlichung beibehalten.
2. In tour.json Titel, Datum (JJJJ-MM-TT), Kennzahlen und Schwierigkeit ersetzen.
   Für art sind Wanderung (T1–T6), Schneeschuhtour (WT1–WT6) und Hochtour
   (L, WS, ZS, S, SS, AS, EX mit optionalem + oder -) vorgesehen.
   Das optionale titel.jpg durch ein optimiertes Bild ohne private Metadaten ersetzen
   oder weglassen. Es wird unverändert in die Website kopiert.
   Die Werte sind redaktionelle Angaben. Sie werden nicht aus der Strecke berechnet.
3. In bericht.txt den Text mit Leerzeilen zwischen Absätzen erfassen.
4. track.gpx durch den geprüften Export ersetzen. Private Endpunkte vorher entfernen.
5. Neu bauen und Übersicht sowie Detailseite kontrollieren. Jeder Tourenordner erscheint.
   Unfertige Einträge ausserhalb von touren aufbewahren. dist ist generiert, nie dort editieren.
   Der lokale Build entfernt alte Ausgaben nach Umbenennungen nicht. Für Releases frisch aus Git bauen.

## Vor dem Wechsel

- Im alten Repository startet main.yml bei Push auf jeden Branch. Vor dem ersten Push die
  alte Action in GitHub deaktivieren und laufende Jobs prüfen. Den bisherigen Webroot
  inklusive versteckter Dateien separat sichern, Wiederherstellung lokal prüfen.
- Den Stand von v0 als Ausgangspunkt behalten. v1 in einem Arbeitsbranch als neue
  Projektstruktur übernehmen. Alte Dateien, Originalbilder und Workflows vom Build trennen.
  Bei öffentlichem Repository sind auch versionierte GPX-Dateien und alte Commits öffentlich.
  Vorher Sichtbarkeit prüfen. Für private Rohdaten ein privates Quellrepository verwenden.
- Berichtsauszüge der drei Touren vervollständigen und Daten mit den Aufzeichnungen
  abgleichen. Travers enthält Pilatus-Inhalte, Grimsel verweist auf Brülisau.
  Beide benötigen eigene verifizierte Daten. Alte eindeutige tour-UUID.html-Adressen
  auf die neuen Seiten weiterleiten. Die geteilte Adresse gehört laut HTML zu Brülisau.
- Pull Requests ohne Hosting-Zugang bauen. Tests für Links, Seitenzahl, GPX, erwartete
  Dateien und Gesamtgrösse automatisieren. Vorschau auf Mobilgerät und Desktop prüfen.
- Veröffentlichung nur manuell über workflow_dispatch auf main mit zusätzlicher
  Branch-Prüfung im Job. GitHub Environment production auf main beschränken, soweit
  im Tarif verfügbar. Workflowänderungen gesondert prüfen. contents nur lesend,
  externe Actions auf vollständigen Commit festlegen. Zugang nur im Upload-Schritt.
- In Hostfactory freien Speicher, HTTPS, FTPS-Servernamen laut Zertifikat, Port,
  Benutzerrechte und Zielpfad bestätigen. FTPS mit Zertifikatsprüfung erzwingen.
  Ein eigenes möglichst eng begrenztes Konto verwenden. Bisheriges Passwort wechseln.
  Zuerst eine harmlose Testdatei in einem separaten Verzeichnis übertragen und prüfen.
- Nur den Inhalt des frisch erzeugten dist übertragen. Kein pauschales Löschen im Webroot.
  Alte Dateien anhand einer Bestandsliste gezielt bereinigen. Startseite zuletzt übertragen.
  Danach HTTPS, Navigation, alte Links und Tracks prüfen. Bei Fehlern gesicherten Stand
  zurückspielen und nur neu hinzugekommene Release-Dateien gezielt entfernen.

## Spätere Erweiterungen

Fotos lokal aus privaten Originalen in WebP mit 480 und 1600 Pixel Breite exportieren,
Orientierung vorher anwenden, EXIF entfernen, Bildrechte und Standort prüfen. Alttexte
pro Bild pflegen. Kleine Bilder in der Übersicht, grosse erst bei Bedarf laden.
Speicher vor jedem Release messen. Für die Übersichtskarte zuerst pro Tour einen
geprüften öffentlichen Kartenpunkt festlegen. Kartenanbieter, Nutzungsbedingungen
und Quellenangaben vor Integration prüfen. Die Tourenliste bleibt unabhängig davon nutzbar.
