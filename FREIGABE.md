# Kontrollierte Veröffentlichung von fmaur.ch

## Einmalig vor dem ersten Push

1. In GitHub unter Actions den alten Workflow „Deploy website on push“ öffnen.
   Über das Menü mit drei Punkten „Disable workflow“ wählen. Laufende und wartende
   Deployments separat abbrechen. Nie wieder aus v0 veröffentlichen.
2. Bei Hostfactory das bisherige Passwort für githubactions wechseln oder den alten
   Zugang deaktivieren, sofern er nur dafür verwendet wurde. Das alte Repository-Secret
   FTP_PASSWORD unter Settings → Secrets and variables → Actions entfernen.
3. Das Repository ist öffentlich. Vor dem Push die GPX-Dateien und Berichte prüfen.
   Auch die bisherige Git-Historie enthält Originalfotos und Tracks. Ein Löschen im
   neuen Commit entfernt ältere Versionen nicht.
4. In VS Code nur C:\Git\alpBlog\v1 öffnen. Der Branch redesign basiert auf d9a01dc.
   Die als gelöscht markierten alten Dateien sind Teil der Ablösung im neuen Branch.
   Das bisherige Projekt bleibt in v0. Im Terminal schrittweise ausführen.

       git fetch origin
       git log --oneline HEAD..origin/main
       python build.py
       python check.py
       python -m unittest
       git status --short

   Bei neueren main-Commits zuerst die Änderungen abgleichen. Danach nur die geprüften
   Dateien aufnehmen. Alte getrackte Dateien werden mit git add -u zur Löschung vorgemerkt.

       git add -u
       git add .github/workflows .gitignore AGENTS.md README.md FREIGABE.md build.py check.py publish.py test_publish.py style.css touren
       git diff --cached --stat
       git diff --cached -- .github/workflows
       git commit -m "Statische Website mit geprüfter manueller Veröffentlichung"
       git push -u origin redesign

   push.default=nothing verhindert ein einfaches git push in diesem lokalen Repository.
   Explizite Pushes und grafische Git-Clients sind weiterhin möglich.
5. Auf GitHub einen Pull Request von redesign nach main anlegen. Kontrollieren, dass
   main.yml entfernt wird, die beiden neuen Workflows prüfen und die Prüfungen abwarten.
   Erst dann zusammenführen. Der manuelle Workflow erscheint nach Aufnahme in main.
   Bei einer Änderung von main vor Abschluss die Prüfung wiederholen.

## Hosting

1. Im Hostfactory-Kundenbereich das Hosting von fmaur.ch öffnen. Den Webroot inklusive
   versteckter Dateien lokal sichern, die Sicherung prüfen und freien Speicher kontrollieren.
2. Unter FTP-Zugängen möglichst ein eigenes Konto nur für den Webroot einrichten.
   Falls kein weiterer Benutzer möglich ist, den bisherigen dedizierten Zugang mit
   neuem Passwort verwenden. Explizites FTPS (AUTH TLS) und passiven Modus prüfen.
   Den zum Zertifikat passenden Servernamen und Port aus den Verbindungsdaten nehmen.
   Bei Unsicherheit Hostfactory nach diesen Angaben fragen. Kein unverschlüsseltes FTP.
3. Mit einem FTPS-Client nach Anmeldung den Ordner mit der bestehenden index.html
   bestimmen. Typisch sind httpdocs oder / bei direkt eingeschränktem Konto.
   Der Verbindungstest erwartet eine vorhandene index.html. Er prüft keine Schreibrechte.

## GitHub

1. Settings → Actions → General. GitHub-eigene Actions erlauben. Bei Workflow permissions
   Lesezugriff wählen. Schreibzugriff für Pull Requests ist unnötig.
2. Settings → Environments → New environment → production. Unter Deployment branches
   and tags „Selected branches and tags“ wählen. Nur die Branch-Regel main anlegen,
   keine Tag-Regel. Administrator-Bypass nach Möglichkeit abschalten.
3. Unter Environment variables FTPS_HOST (ohne Protokoll), FTPS_PORT (üblicherweise 21)
   und FTPS_DIR (Pfad aus dem FTP-Login) setzen. Unter Environment secrets FTPS_USER
   und FTPS_PASSWORD anlegen. Keine Repository-Secrets für den neuen Zugang verwenden.
4. Optional Settings → Rules → Rulesets für main. Pull Requests verlangen, nach dem
   ersten Prüflauf den Statuscheck check verlangen, Force-Pushes und Löschen sperren.
   Allein arbeitend keine fremde PR-Zustimmung voraussetzen. Bei mehreren Personen
   production zusätzlich mit Required reviewers absichern und den eigenen Account
   als Reviewer auswählen. Für eigene Freigaben Prevent self-review ausgeschaltet lassen.
   Die Texteingabe im Workflow allein beschränkt die Veröffentlichung nicht auf eine Person.

## Jeder Release

1. Actions → Hostfactory · manuell → Run workflow → main → Verbindung testen.
   Im Protokoll Zielordner kontrollieren. Bei einem Fehler keine TLS-Prüfung deaktivieren.
2. Erst nach inhaltlicher Freigabe, Sicherung und Kontrolle des aktuellen main-Commits
   einen neuen Lauf starten. „Veröffentlichen“ wählen und fmaur.ch eintragen.
   Bei eingerichteter Freigabe über Review deployments bestätigen.
3. Der Upload überschreibt gleichnamige Dateien, zuletzt die Startseite. Er ist nicht
   atomar. Es werden keine alten Dateien gelöscht. Diese bleiben eventuell öffentlich.
   Nach dem Wechsel alte URLs prüfen und veraltete Dateien einzeln bereinigen.
4. Bei einem Abbruch den Webroot aus der Sicherung per FTPS wiederherstellen und
   neu hinzugekommene Release-Dateien gezielt entfernen. Für einen neuen Versuch
   immer Run workflow verwenden. Re-run jobs überspringt den Veröffentlichungsjob.
