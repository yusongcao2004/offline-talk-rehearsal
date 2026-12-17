# Offline talk rehearsal

[English](README.md) · [简体中文](README.zh-CN.md) · Deutsch

Ich probe einen 90-Sekunden-Vortrag über einen Modellwagen mit drei Folien und einem passenden PDF. Ich öffne `slides.html` im Browser und behalte `click-script.md` auf meinem eigenen Bildschirm. Mit den Buttons oder den Pfeiltasten wechsle ich die Folien. Meine Cues sind HOLD bis 0:20, ROLL bis 0:55 und PARK bis 1:20. Wenn die Präsentation bei ROLL hängt, öffne ich Seite 2 von `backup.pdf` und mache dort weiter. Der Plan lässt zehn Sekunden für den Wechsel.

## Den Plan prüfen

Die Befehle unten führe ich im Ordner des Repositorys aus. Der Checker braucht Python 3.9 oder neuer und `pdftotext` von Poppler im PATH. Er nutzt keine zusätzlichen Python-Pakete.

```sh
python3 check_talk.py
```

Mit den mitgelieferten Dateien bekomme ich drei Folien, 80 geplante Sekunden und 10 Sekunden Reserve. Wenn ich den Vortrag bearbeite, nummeriere ich die `section`-Elemente mit `data-slide` ab 1 und gebe jeder Folie einen nicht leeren `h2`-Titel. Denselben Titel setze ich als auswählbaren Text in eine eigene Zeile auf der entsprechenden PDF-Seite. Der Checker zählt die Seiten und sucht auf jeder nach der Titelzeile. Die Zeichnungen prüfe ich mit bloßem Auge.

In `timing.tsv` behalte ich den Header und trage der Reihe nach eine tab-getrennte Zeile pro Folie ein. Die zweite Spalte enthält eine positive ganze Zahl von Sekunden. Mit `--budget` gefolgt von einer positiven ganzen Zahl von Sekunden kann ich ein anderes Limit setzen.

Im Beispiel unten gebe ich Folie 2 absichtlich 15 Sekunden mehr. Ich erwarte Exit-Status 1 und die Meldung `FAIL: planned 95s exceeds budget 90s by 5s`.

```sh
python3 check_talk.py --timing examples/over-budget.tsv
```

## Den Wechsel proben

In `rehearsal.md` halte ich fest, was Zuschauer bei zwei Bildschirmen und beim Teilen eines einzelnen Fensters sehen. Ich stoppe die Zeit für den Wechsel zum PDF, während die Vortragsuhr weiterläuft. Für die letzte Übung öffne ich nur das PDF und halte den Vortrag anhand seiner drei Seiten.

## Tests ausführen

```sh
tests/run.sh
```

Die Offline-Tests führe ich mit einer POSIX-Shell und denselben Prüfwerkzeugen aus. Mit `PYTHON` kann ich den Interpreter wählen. Ist Node.js 16 oder neuer im PATH, simuliert die Suite zusätzlich Button-Klicks und Pfeiltasten. Sie nutzt keine Node-Pakete.
