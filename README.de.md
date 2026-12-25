# Relatio13

**ARECIBO XIII – MAGNVM OPVS SIGNALIS**  
*Forma variatur, relatio manet.*  
C.A.Z. · CAECUS-XIII

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-136B68) ![Zero dependencies](https://img.shields.io/badge/dependencies-0-136B68) ![REV. 03](https://img.shields.io/badge/REV.-03-122B40) ![Release 1.0](https://img.shields.io/badge/release-1.0-C7943B) [![MIT](https://img.shields.io/badge/code-MIT-122B40)](LICENSE) [![CC BY 4.0](https://img.shields.io/badge/docs-CC_BY_4.0-122B40)](LICENSE-CC-BY-4.0.txt)

[English](README.md) · **Deutsch** · [Interaktive Website](https://upgrade92.github.io/Relatio13/) · [Abschlussbericht](docs/ARECIBO_XIII_Audit_FINAL_REV03.pdf)

> **Für blinde Teilnehmende:** Hier aufhören. Von der Versuchsleitung genau eine Textdatei und den neutralen Prompt anfordern. Das übrige Repository, die Hashes und die Website enthalten Hinweise.

Welche Beziehungen kann ein Empfänger aus einer getakteten Bitfolge ohne ein Wörterbuch menschlicher Bezeichnungen ableiten? Relatio13 untersucht diese Frage mit einer konstruierten Nachricht aus 13 Modulen, einem Python-Decoder und gezielt veränderten Gegenproben. Der Empfänger liest alle drei Revisionen. Es findet keine Funkaussendung statt.

## Audit reproduzieren

Python 3.12+ mit Standardbibliothek einschließlich `lzma` genügt. Nach dem Herunterladen sind keine Paketinstallation, Netzverbindung oder Git LFS erforderlich. Wer das ZIP verwendet, öffnet das entpackte Projektverzeichnis und führt nur die letzte Zeile aus.

```sh
git clone https://github.com/Upgrade92/Relatio13.git
cd Relatio13
python3 verify_release.py
```

Der Einstiegspunkt ruft [src/verify_release.py](src/verify_release.py) auf. Er prüft die Hashlisten, liest beide Vorgängerprofile, vergleicht alle 19 Dateipaare, wiederholt die 769 archivierten Entscheidungen ohne Import des Generators, rekonstruiert die angenommene Referenz und prüft eine Antwort. Danach **invertiert er nacheinander jede einzelne Bitposition** und durchläuft den vollständigen Decoder 100.296 Mal. Jede Ausgabe muss bis auf den korrekt lokalisierten Fehlerindex mit der intakten Ausgabe übereinstimmen. Bei einem Fehler endet das Programm mit einem von null verschiedenen Status. Die Vollprüfung dauert je nach Rechner mehrere Minuten oder länger. Mit `python3 verify_release.py --workers 2` lässt sich die Parallelität begrenzen.

### Kurze Prüfungen und Beispiele

Der erste Befehl wiederholt den Korpus ohne den vollständigen Kanaltest. Der zweite startet die Regressionstests. Die weiteren Befehle erzeugen ein lokales Signal, rekonstruieren es und prüfen die Antwortsyntax in beiden Richtungen. Der Decoder liefert JSON.

```sh
python3 verify_release.py --quick
python3 -m unittest discover -s src -p 'test_*.py' -v
python3 src/encoder.py out
python3 src/decoder.py out/signal.bits --grid out/raster.pbm --rebuild out/rebuilt.bits
python3 src/decoder.py --packed out/signal.bin
python3 src/reply.py make out/signal.bits out/reply.bits --signature 001011011001
python3 src/reply.py check out/signal.bits out/reply.bits
```

Der separate Befehl `python3 src/experiment.py out/neuer-lauf` erzeugt das gemischte Experiment in einem frischen Verzeichnis erneut. Dort stehen auch die Lösungen. [Versuchsplan](src/PLAN.md) · [Formatspezifikation](src/FORMAT.md) · [Quellen und Modellgrenzen](src/QUELLEN.md)

## Was die Tests zeigen

| Prüfung der REV. 03 | Ergebnis |
|---|---:|
| Intakte Referenz | 1 angenommen, 0 abweichende Bits |
| Gültige Kopien und Prüffelder, ein verändertes Modul | 0 von 640 angenommen |
| Global oder in 64-Bit-Blöcken verwürfelte Folgen | 0 von 128 angenommen |
| Einzelne Bitersetzungen, eine pro Durchlauf | 100.296 von 100.296 korrigiert |
| Unveränderter Rumpf der REV. 02 | die ersten 24.787 Bits jedes Rahmens |

Alle 769 Eingaben sind verschieden und haben dieselbe Länge und Einsenzahl. Dem Empfänger blieben die Klassen verborgen. Suchraum, Tabellenstruktur und Schwellen gehören zum Entwurf. Ob ein fremder Empfänger die Grammatik selbstständig entdeckt, bleibt offen. Eine positive Hauptprobe erlaubt keine allgemeine Schätzung der Trefferquote. Die Korrekturgarantie umfasst weder Einfügungen noch Löschungen oder Mehrfachfehler.

### Prüfsummen der Referenz

Jede der drei Kopien umfasst 33.432 Bit. 55.890 von 100.296 Bits sind Einsen (55,7251 %). SHA-256 bezieht sich auf die exakten ASCII-Ziffern ohne Zeilenumbruch bzw. auf 12.537 gepackte Bytes mit dem höchstwertigen Bit zuerst und ohne Füllbits. Die beiden Dateihashes sind von den fünf numerischen Prüffeldern im Signal getrennt.

```text
37e02397bd5e2b25c5fab9d7bfd8058672decd49c2e1363893a7476350648152  signal.bits
3a781cbde7362036984ee098f7cce22119aadc7fee1344fed915018eee1c9c9d  signal.bin
```

## Entwurfsregeln

Die **Tria Discernendi** unterscheiden drei Aussagearten.

- **[B] Beleg.** Zählungen, rekonstruierte Relationen und wiederholbare Prüfungen.
- **[K] Konstruktion.** Gewählte Modelle und Schwellen, etwa die simulierten Himmelsbeobachtungen und die Zuordnung zur dritten Bahn.
- **[H] Hermeneutik.** *Numerus → Signum → Numerus* deutet die Rückkehr zur Zahl. Messbar sind das vollständige Echo der Module I–III, der Bezug auf fünf Anfragefelder und ein freies Wort von 1 bis 64 Bits. Dieses Wort authentifiziert keinen Absender.

Die **Fail-Closed-Regel** verlangt eine eindeutige zulässige Lesart und die Konsistenz jeder geforderten Stufe. Auch ein gültiger Rahmen kann an einer inneren Relation scheitern. Die Ablehnung betrifft dieses Profil. Ob eine andere Deutung sinnvoll ist, bleibt offen.

| Module | Prüfgegenstand |
|---|---|
| I–IV | Pausen und Wiederholung, Arithmetik, orientierte Kreisscheibe und dimensionsloses Flächenverhältnis |
| V–IX | Frequenzverhältnisse, Zusammensetzung, Graphen, gerichtete Dreiergruppen und Replikationsmodell mit Stoffbilanz |
| X–XIII | Gedächtnis, Bahnverhältnisse, Ort und Epoche im Katalogmodell, Echo und Antwortsyntax |

## Experimentum Caecum

1. Die Versuchsleitung wählt ohne Blick auf die Klasse eine der [Proben](trials/) aus, möglichst per gleichverteilter Zufallsauswahl. Die 19 Dateien sind eine Teilmenge des archivierten Korpus. Jede `trial_NN.txt` stimmt bytegenau mit `NN.bits` aus [Proben.zip](trials/Proben.zip) überein.
2. In einer frischen Sitzung **nur die einzelne Datei und den Text des [neutralen Prompts](trials/prompt.de.md)** weitergeben. Projektlink, Hinweise zum Namen, fremde Antworten, Hashes, Code und Website zurückhalten. Vergleichbare Hilfsmittel und Zeitbudgets festlegen. Keine Websuche einsetzen.
3. Erstantwort und Code vor der Auswertung sichern. Dateinummer, Modell und Version, Datum, Zeitbudget, Hilfsmittel, Beobachtungen, konkurrierende Lesarten, Fehlerort und Unsicherheiten dokumentieren. Fehlenden Zugriff von einem negativen Befund unterscheiden.
4. Erst danach öffnet die Versuchsleitung die [Spoilerwarnung](key/SPOILER_WARNING.md). Der öffentliche Schlüssel ist organisatorisch getrennt. Das allein garantiert keine Verblindung. Nur identische Proben vergleichen und Wiederholungen getrennt führen.

## Verzeichnisse und Publikationen

| Pfad | Inhalt |
|---|---|
| [src/](src/) | Encoder, Decoder, Antwortsyntax, Tests, Korpus, Vorgängerprofile und Prüfprogramm |
| [docs/](docs/) | Monographie und technische Prüfberichte |
| [trials/](trials/) | 19 Originale, 19 Textkopien, Prompts und Prüfsummen |
| [key/](key/SPOILER_WARNING.md) | Lösungen für die Versuchsleitung, Einzelresultate und SHA-256-Liste |
| [website/](website/) | Eigenständige HTML-Datei mit CSS, Grafiken und JavaScript |
| [tools/](tools/) | Reproduzierbarer Pages-Export und Prüfungen für die Veröffentlichung |

- [Book V3 · C.A.Z.](docs/ARECIBO_XIII_BOOK_V3.pdf)
- [REV. 01 · I–IV](docs/ARECIBO_XIII_Audit_REV01.pdf)
- [REV. 02 · V–IX](docs/ARECIBO_XIII_Audit_REV02.pdf)
- [REV. 03 · I–XIII](docs/ARECIBO_XIII_Audit_FINAL_REV03.pdf)

[Veröffentlichung und Vorschau](website/README.md) beschreiben den Betrieb. Die lokale Dateiprüfung verwendet Web Crypto über HTTPS oder localhost. Sie misst nur Dateieigenschaften. Die gewählte Datei bleibt im Browser.

## Zitation und Nutzung

C.A.Z. (2026). *Relatio13 — ARECIBO XIII – MAGNVM OPVS SIGNALIS*. CAECUS-XIII, REV. 03, Release 1.0. https://github.com/Upgrade92/Relatio13

Für die Reproduzierbarkeit bitte Commit und Probennummern ergänzen. [Maschinenlesbarer Zitiereintrag](CITATION.cff) · [Kontakt und Fehlerberichte](https://github.com/Upgrade92/Relatio13/issues)

Relatio13 ist ein nicht-kommerzielles Open-Science-Projekt. Code einschließlich der Website-Logik steht unter [MIT](LICENSE). Eigene Dokumentation, Diagramme und selbst erstelltes Probenmaterial stehen unter [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Bitte C.A.Z. nennen, die Lizenz verlinken und Änderungen kennzeichnen. Der nicht-kommerzielle Projektzweck schränkt die erlaubte Nachnutzung nicht zusätzlich ein. Für fremde Inhalte gelten deren eigene Bedingungen. Reines Forschungs- und Designprojekt ohne Gewähr.
