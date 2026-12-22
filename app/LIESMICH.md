# Ordnergenerator

Erzeugt zufällige Ordner und Dateien mit Fantasienamen wie `x_doppelter_Syncstapel`
oder `temp_Syncentwurf_v3_final`, gefüllt mit Unsinnstexten.

## Installieren
`Ordnergenerator-Setup-1.1.0.exe` starten und den Schritten folgen.
Python wird **nicht** benötigt. Deinstallieren über *Einstellungen → Apps*.

## Starten
- Über das Startmenü (oder das Desktop-Symbol) **Ordnergenerator** öffnen.
  Zielordner wählen, Grundwort (z. B. `Sync`), Anzahl Ordner und Tiefe einstellen,
  dann auf „Ordner erzeugen“ klicken.
- **Sprache:** Standard ist Englisch. Unten rechts im Menü *Language/Sprache*
  auf Deutsch umstellen; die Wahl wird gespeichert.
- Ohne Fenster: `Ordnergenerator.exe "C:\Pfad\zum\Ziel" --wort Sync --ordner 6 --tiefe 5 --lang de`
  (mit `--seed 42` kommt jedes Mal dasselbe Ergebnis heraus).

## Sicherheit
- Es wird nur **neu angelegt**, nie etwas überschrieben oder gelöscht.
  Gibt es einen Namen schon, wird `(2)`, `(3)` … angehängt.
