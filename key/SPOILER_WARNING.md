# Spoilers · For evaluators only

**Stop here if you will take part in an unaided test.** This public directory contains the answer key. The source, audit reports, reference files and hashes can also reveal the answer. A public key can separate roles but cannot enforce blindness.

1. Choose one number from 01 through 19 per isolated session. Give the participant only the matching plain text file and a neutral prompt. Record the chosen filename independently.
2. Save the original response, including code, tool access, duration, model version and uncertainty, before opening the key. Record file access failures separately.
3. From this directory, run `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS`. These checks detect changes against the manifest. For provenance, record the repository commit separately.
4. The key uses original filenames. Map `trial_NN.txt` to `NN.bits` **by number**. Each record in [key.json](key.json) gives the SHA-256 of the original bytes, the 1-based position in the 769-case run and the expected class. The same row of [scores.csv](scores.csv) records the first failing stage and the reason. The label `reference` denotes the intact case.
5. Score a diagnosis only when the submitted analysis locates the relation and supports it with evidence. A guessed label is weak evidence. Separate uncertainty from rejection. A technically inaccessible file is unscored. For the internal scoring plan see [PLAN.md](../src/PLAN.md).

## Nur für die Versuchsleitung

**Vor der eigenen blinden Auswertung hier abbrechen.** Dieses Verzeichnis ist öffentlich. Auch Quellcode, Auditberichte, Referenzdaten und Hashes können die Lösung verraten. Die Trennung ist organisatorisch.

1. Pro isolierter Sitzung eine Datei und den neutralen Prompt weitergeben. Den Dateinamen separat vermerken.
2. Erstantwort, Code, Hilfsmittel, Dauer, Modellversion und Unsicherheiten vor dem Öffnen des Schlüssels sichern. Fehlenden Zugriff gesondert erfassen.
3. In diesem Verzeichnis `sha256sum -c SHA256SUMS` oder `shasum -a 256 -c SHA256SUMS` ausführen. Für die Herkunft zusätzlich den Commit festhalten.
4. Die Nummer verbindet `trial_NN.txt` mit `NN.bits`. [key.json](key.json) enthält den Hash der unveränderten Bytes, die bei eins beginnende Position im Hauptlauf und die Klasse. Die zugehörige Zeile in [scores.csv](scores.csv) enthält Prüfstufe und Grund. `reference` bezeichnet den intakten Fall.
5. Eine Diagnose braucht einen nachvollziehbaren Beleg für die betroffene Relation. Ein offenes Urteil von einer Ablehnung unterscheiden. Bei fehlendem technischem Zugriff keine Punktewertung vornehmen. Zum internen Versuchsplan siehe [PLAN.md](../src/PLAN.md).
