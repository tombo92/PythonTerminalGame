# PythonTerminalGame – Hinweise für Claude Code

Textspiel für die Konsole (Python, nur `requirements.txt`). Der Homeserver startet `DeepIntoTheForest` als Unterprozess und zeigt die Ausgabe im Browser (`modules/ditf` dort).

## Git
- Default-Branch ist `master`. Nie direkt darauf pushen. Immer Branch und Pull Request, Merge nur durch Tom.
- Ein Merge auf `master` erhöht `VERSION`, baut die Windows-Datei und veröffentlicht ein Release.

## Tests
- `pytest tests/ -v` (Python 3.11 wie in der CI)
- Ein- und Ausgabe laufen über die Konsole: `input()` und `print()` beibehalten, sonst bricht die Anzeige im Homeserver.
