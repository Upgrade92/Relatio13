# CAECUS-XIII · Release 1.0 · REV. 03

Python-Referenzimplementierung zur dreizehnstufigen Architektur von C.A.Z. Alle Programme laufen offline mit der Standardbibliothek. Getestet mit CPython 3.12.16. Der Empfänger verwendet keine sprachlichen Elemente als Eingangswörter und lädt weder den Sender noch ein Referenzsignal oder einen Katalog.

**[B]** dokumentiert gemessene Ergebnisse, Daten oder Rechnungen. **[K]** kennzeichnet das gewählte Modell. **[H]** bezeichnet die metaphorische Lesart. Die Dateien unter `legacy` beschreiben die früheren Module. `QUELLEN.md` führt die numerischen Referenzen, ihre Herkunft und ihre Grenzen auf.

## Schnellstart

In Relatio13 gelten die folgenden Befehle im Verzeichnis `src/`. Die Vollprüfung startet außerdem den Einzelfehlertest. Mit `--quick` entfällt dieser letzte Schritt. Die Pfade der archivierten Proben und der Auswertung wurden für die Veröffentlichung getrennt.

Im entpackten Projektverzeichnis ausführen. Für unveränderte Prüfnachweise zuerst das Archiv verifizieren. Es genügt eine Python-Installation, keine Paketinstallation.

```sh
python3 verify_release.py
python3 encoder.py out
python3 decoder.py out/signal.bits --grid out/raster.pbm --rebuild out/rekonstruktion.bits
python3 decoder.py --packed out/signal.bin
python3 reply.py make out/signal.bits out/antwort.bits --signature 001011011001
python3 reply.py check out/signal.bits out/antwort.bits
python3 -m unittest -v
```

`verify_release.py` überprüft die Dateihashes, dekodiert alle 769 archivierten Hauptfälle ohne Neuaufbau durch den Sender und vergleicht die protokollierten Entscheidungen. Die Integritätsliste kommt im selben Paket und dient der Erkennung von Änderungen. Sie ist kein Herkunftsnachweis.

Für Reproduktionen frische Ausgabeordner verwenden. Die letzte Prüfung kann je nach Rechner mehrere Minuten dauern.

```sh
python3 encoder.py out01 --legacy
python3 encoder.py out02 --rev02
python3 experiment.py wiederholung
python3 export_trials.py alle_proben
python3 locus_check.py
python3 channel_test.py --workers 4 --output kanal.json
```

`export_trials.py` erzeugt vor dem Export alle Eingaben aus den Seeds neu und vergleicht ihre Hashes. Der Zielordner muss neu sein und braucht etwa 77 MB. Die bereits gespeicherten Folgen liegen zusätzlich in `run/trials.bits.xz`. Je Zeile steht genau ein Stream in Testreihenfolge. Das abschließende LF ist nur ein Trenner. Die Daten lassen sich mit `lzma.open` lesen. Der Empfänger kann per `--batch` je eine ungepackte Bitfolge pro Zeile aus stdin lesen. Eine einzelne Datei darf keinerlei Leerzeichen oder Zeilenumbrüche enthalten. Bei einer Einzelprüfung bedeutet Status 0 eine eindeutige Annahme und 1 die Ablehnung.

## Unveränderter Kanal und frühere Fassungen

[B] 100.296 Bit, 55.890 Einsen, 44.406 Nullen und 55,72505384 % Einsendichte. Drei vollständige Kopien zu je 33.432 Takten. Die ungepackte Bitfolge hat 100.296 Textbytes und die gepackte Form 12.537 Bytes, jeweils höchstwertiges Bit zuerst und ohne Füllbits. Die Rahmen von REV. 01 und 02 haben 9.624 bzw. 24.960 Bits. Die erzeugten früheren Referenzdateien und ihre Dekodierergebnisse stimmen mit den eingefrorenen Fassungen überein. Ältere Programme verstehen die längeren Profile nicht. Der neue Decoder liest alle drei.

| Inhalt | Positionen im normierten Einzelrahmen, Beginn ab eins |
|---|---:|
| I–IV wie in REV. 01 | 1–9.470 |
| V–IX wie in REV. 02 | 9.475–24.787 |
| X | 24.792–26.076 |
| XI | 26.081–28.673 |
| XII | 28.678–32.221 |
| XIII | 32.226–33.256 |
| Integritätszeile | 33.260–33.427 |
| Schlusspause | 33.428–33.432 |

[K] Zwischen den Ebenen Ziffer, Wort, Zeile, Modul und Kopie stehen Pausen von 1 bis 5 Takten. Der Rumpf enthält alle 13 Module mit ihren Zwischenpausen. Die folgenden fünf Zahlen werden vollständig neu berechnet. Selbstbezug wird dadurch vermieden, dass die Prüfzeile unmittelbar hinter dem geprüften Rumpf steht. Auch sie und die Schlusspause werden dreifach übertragen.

[B] Der Prüfvektor aus Modulzahl, Kopienzahl, Rumpflänge, Einsenzahl und Summe der einsbasierten Positionen aller Einsen ist `[13, 3, 33256, 18531, 305330059]`. Der Algorithmus für die Hamming-Distanz, der Mehrheitsentscheid und das Einzelfehlerbudget sind unverändert. Die Garantie betrifft eine einzige Bitersetzung im gesamten Fenster. Taktgewinnung aus analogen Daten, beliebige Ausschnitte, Einfügungen, Löschungen und Mehrfachfehler sind nicht abgedeckt.

## X · Mens

[K] Die vier IDs der letzten IX-Einheiten werden zu beobachtbaren Eingangskontexten. Jede der zehn Runden enthält jeden Kontext genau einmal. Eine Zeile trägt `Eingabe, bisherige Nullen, bisherige Einsen, Aktion, Gegenbit, Rückmeldung`. Der Empfänger vergleicht die beiden Zähler mit der bis zu diesem Zeitpunkt gesehenen Geschichte. Die Aktion ist eine kommunizierte Vorhersage. Erst danach wird die neue Rückmeldung gezählt. Das Gegenbit muss mit der Aktion genau eine Eins bilden.

[K] Die ersten 32 Fälle prüfen alle 16 reinen Funktionen von vier Eingaben auf einen Bitwert und sechs Gedächtnisregeln. Zur Auswahl stehen kumulative Mehrheit, erste und letzte Rückmeldung mit jeweils zwei Anfangs- oder Gleichstandswerten. Genau die Mehrheit mit Gleichstand zugunsten null muss passen. Die letzten acht Aktionen werden aus der fortgeschriebenen Geschichte vorhergesagt. Die Regel für die Rückmeldung wechselt nach Runde drei. Der Decoder bekommt den Wechselzeitpunkt nicht als Parameter.

[B] Die beste statische Funktion weicht bei acht der ersten 32 Aktionen ab. Die letzten acht vorhergesagten Bits lauten `11000011` und stimmen mit den Rückmeldungen überein. Die Zahl der korrekten Aktionen je Runde ist 2, 4, 4, 0, 0, 0, 2, 4, 4, 4. Die Aufgabe unterscheidet ausgewählte Verhaltensregeln. Sie beweist weder Bewusstsein noch das Vorliegen eines bestimmten inneren Mechanismus.

## XI · Terra

[K] Eine Tafel stellt acht Bahnen in aufsteigender Halbachse dar. Die fünf Zahlen je Bahn sind Halbachse a, Umlaufzeit T, Masse m, mittlerer Radius r und relative Dichte. Alle Werte sind Verhältnisse zur Referenz, multipliziert mit Q = 1.000.000. Die Dichte wird konsistent aus den quantisierten Angaben als gerundeter Wert von `m × Q³ / r³` kodiert. Unter 16 Paaren positiver Exponenten von 1 bis 4 darf nur `(T/Q)² ≈ (a/Q)³` mit höchstens 0,2 % relativer Abweichung bestehen.

[K] Die eindeutige fünffache Einheitszeile muss Platz drei belegen. Vier getrennte Masken mit genau einem gesetzten Feld verknüpfen die Ladungszahlen aus VI, die Bilanz des Isomeriepaars aus VII, die sechs Häufigkeiten aus VIII und die sieben Einheitenzahlen aus IX. Die tatsächliche Referenz wird aus allen vier Inhalten sowie der Lage geprüft. Der Programmcode enthält die Regel für den dritten Platz. Der Decoder kennt keine Planetennamen.

[B] Das größte Kepler-Residuum liegt bei 0,12426 %. Der dritte Bezugspunkt ist durch Konstruktion hervorgehoben. Die Felder VI–IX liefern keine unabhängig beobachteten Biosignaturen.

## XII · Locus

[K] Fünf räumliche Referenzpunkte, fünf Richtungen, relative Perioden, deren erste Ableitung und ein zusätzlicher Referenzvektor bilden die Adresstafel. Das absolute astronomische Datum und die Namen stehen nur in der Dokumentation und im Quellenmaterial. Die Adressrechnung benötigt bekannte räumliche Anker. Richtungen und Perioden allein bestimmen keinen absoluten Ort.

### Räumliche Konstruktion

Die Referenzpositionen entstehen aus einem historischen Katalog. Punkt 1 ist der Ursprung, der Abstand von 1 zu 2 die Längeneinheit. Die erste Achse zeigt nach 2, die zweite liegt in der Ebene 1–2–3 und zeigt zur Seite von 3. Die dritte wird so orientiert, dass Punkt 4 eine positive dritte Komponente hat. Punkt 5 bestimmt keine Achse. Jede Koordinate und Richtungskomponente wird mit Q multipliziert und als zwei nichtnegative Zahlen kodiert. Ihr Wert ist die Differenz der beiden Zahlen geteilt durch Q. Mindestens eines der Felder muss null sein.

Für jeden Punkt `p_i` ist `u_i` die normierte Richtung vom Sender zu diesem Punkt. Nur die ersten vier Quellen gehen in die Anpassung ein. Mit `A_i = I − u_i u_iᵀ` löst der Empfänger das lineare System

```text
(Σ A_i) x = Σ A_i p_i
```

Anschließend wird die **gerichtete** Sichtlinie verglichen. Auch der Gegenstrahl auf derselben Geraden ist ein Fehler. Die Norm der Differenz beider Einheitsvektoren muss unter oder bei 25/Q liegen. Die fünfte Quelle und der Vektor zum Bildfeld des Kugelsternhaufens dienen als getrennte Gegenproben. Singuläre und beinahe singuläre Lösungen werden abgewiesen.

### Zeitrechnung

`U` ist die Periode der ersten Quelle am Modellursprung. `F = 10¹⁵` skaliert Periodenverhältnisse. Der Kopf enthält Q, F, die Zahl C der U-Perioden pro Referenzumlauf und die entsprechende Frequenzzählung für die innerste Bahn. Der letzte Wert prüft den Relativmaßstab gegen XI. Die zugehörigen Eingaben je Zeile sind `b_i = round(F × P_i(0)/U)`, `d_i = round(F × Q × Pdot_i)` und die simulierte Beobachtung `y_i`. Die Zeiteinheit ist eine Referenzpulsperiode. Das gemeinsame Intervall Δ und die Epoche in Umläufen ergeben sich aus

```text
Δ = Q × Σ d_i (y_i − b_i) / Σ d_i²
Epoche = Δ / C
Vorhersage = b_i + d_i × Δ / Q
```

Die Periodenrechnung ist rational. Die Vorhersage muss auf höchstens zwei Einheiten der Skala F mit jeder übertragenen Beobachtung übereinstimmen. Auch hier nehmen nur die vier Lernquellen an der Anpassung teil.

[B] Rekonstruiert werden `(−0,500415067, 0,452829891, 0,192464293)` und 5,250000001 Umläufe. Der Abstand zum simulierten Ort beträgt 0,000001416 Basislängen. Für die fünfte Quelle beträgt der Richtungsfehler 0,2522 Millionstel und der Periodenfehler 0,2385 Zählschritte. Der Zielvektor ist `(0,60335745, 0,55647209, 0,57122553)`. Die rotierende Zusatzprobe hält nacheinander jede Quelle bei der Anpassung zurück. Ihr Koordinatensystem bleibt dabei dasselbe.

[K] Die konstruierten Sichtungen und der Katalog sind voneinander abhängig. Alle Fehlerangaben beschreiben die Rekonstruktion im quantisierten Modell. Das ist keine unabhängige Messung des galaktischen Standorts und keine Bestätigung der realen historischen Epoche. Einzelheiten und bekannte Grenzen stehen in `QUELLEN.md`.

## XIII · Signum und lokale Antwort

[K] Die erste Zeile enthält Durchmesser und Wellenlänge als Größen relativ zum Radius aus XI, skaliert mit 10¹². Es folgen der vollständig gekürzte Bruch D/λ, Quotient und Rest. Die gerundeten Längen müssen mit dem Bruch vereinbar sein. Der geometrische Referenzwert ist 51.850.000.000 / 21.413.747 ≈ 2.421,341767.

Die zweite Zeile zeigt die fünf Prüfwerte für die ersten drei Module. Drei weitere Zeilen geben Modul-ID, Start, Ende, Einsenzahl und lokalen Positionswert an. Jeder vollständige Echoabschnitt wird damit unabhängig geprüft. Die nächste Zeile `[1, 2, 3, 5, 1, 64]` definiert die Reihenfolge der Echoabschnitte, die Zahl der zu übernehmenden Prüffelder und die minimale und maximale Breite der freien Signatur. Zwei Beispiele verwenden die letzten 8 bzw. 16 Aktionsbits aus X. Breite, Zahl, Einsen und Positionswert bleiben überprüfbar.

Die eigenständige lokale Antwort enthält die ersten 6.545 Bits des normierten Anfragerahmens und damit I, II und III vollständig. Der vierte Antwortblock enthält die fünf Prüffelder der Anfrage, danach Signaturlänge und den Zahlenwert der Signatur. Die explizite Länge erhält führende Nullen. Der Antwortblock hat eine eigene abschließende Fünferprüfung. Pausen und Kopien bleiben gleich. `reply.py check` verifiziert die Antwort immer gegen die konkrete Anfrage. Der normale Nachrichtendecoder akzeptiert die Antwort nicht als altes Profil I–IV.

[B] Die Beispielantwort trägt `001011011001` und umfasst 20.709 Bits. Sie wurde lokal erzeugt und geprüft. Die Signatur ist ein frei ausfüllbarer Bitstring. Das Protokoll bietet keine kryptografische Authentifizierung. Es wurde keine Nachricht ausgesendet.

[H] *Numerus → Signum → Numerus* bezeichnet die zyklische Lesart. Technisch überprüfbar sind das vollständige Echo und die erneute Anwendung der Zahl- und Integritätsregeln.

## Was validiert wurde

[B] Die Programme rekonstruieren die gesamte Referenz aus den geprüften Strukturparametern und den im Ergebnis erhaltenen Zahlentabellen. Das ist ein verlustfreier Rückbau mit Nutzdaten. Der Abgleich über 100.296 einzelne Bitinversionen führte immer zum ursprünglichen Dekodierergebnis mit genau einem richtigen Korrekturindex. Alle 768 Negativfälle scheiterten an der vorgesehenen Stufe. Die vollständige Stichprobe und alle Ergebnisse sind archiviert.

[K] Der Empfänger kennt die Modellfamilie, Position und Form der Tafeln, die Gleichheits- und Operatorstruktur, Suchräume, Rundungsregeln und Schwellen. Die Zahlwortbelegung und konkreten Signaldaten werden geprüft. Die Zuordnung der Testklassen blieb dem Empfänger verborgen. Die Prüfungen zeigen keine voraussetzungsfreie, autonome Entdeckung der Grammatik. Bei einer positiven Hauptreferenz und gezielt konstruierten Gegenbeispielen ist keine allgemeine Trefferquote ableitbar.

| Datei | Inhalt |
|---|---|
| `PLAN.md` | Lokale Vorabfestlegung und externe Versuchsanweisung |
| `run/signal.bits` und `run/signal.bin` | Ungepacktes Signal und gepackte Referenz |
| `run/decoded.json` und `run/reconstructed.bits` | Rekonstruktion und bitgleicher Rückbau |
| `run/response.bits` und `run/response.json` | Lokales Antwortbeispiel |
| `run/freeze.json` und `run/trials.bits.xz` | Prüfsummen und sämtliche 769 Testfenster |
| `run/observations.jsonl` und `../key/scores.csv` | Rohentscheidungen und aufgelöste Einzelresultate |
| `run/summary.json` und `run/channel.json` | Hauptauswertung und vollständiger Einzelfehlertest |
| `run/rotation.json` und `run/unittest.txt` | Rotierender Quellenausschluss und Regressionen |
| `../trials/Proben.zip` | Neutrale Dateien für unabhängige Versuche |
| `../key/key.json` | Lösungsschlüssel ausschließlich für die Versuchsleitung |

Für einen echten externen Versuch je Team oder isolierter KI-Sitzung nur eine zufällig zugewiesene Datei aus dem neutralen Paket verwenden. Die anderen Proben können Vergleichshinweise enthalten. Keine der Begleitdateien oder dieses Archiv an die Testteilnehmer geben.
