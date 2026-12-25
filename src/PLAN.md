# CAECUS-XIII · 1.0 · Lokaler Prüfplan

[K] Die Referenz und das Modell sind aus der Entwicklung bekannt. Dieser Plan beschreibt eine Verblindung der Eingabeklassen während der Programmprüfung. Die Festlegung ist lokal und keine öffentliche Präregistrierung.

| Fälle | Zahl | Erste erwartete Entscheidung |
|---|---:|---|
| Referenz | 1 | genau eine vollständige Annahme |
| global permutiert | 64 | Kopien |
| je 64 Takte permutiert | 64 | Kopien |
| X · starre Reaktion auf die Eingabe, jeweils fünf Fälle für alle 16 Tabellen | 80 | X |
| X · vertauschte Gedächtniszähler | 80 | X |
| XI · vertauschte Perioden bei unveränderten großen Halbachsen | 80 | XI |
| XI · falsche planetare Zuordnung früherer Relationen | 80 | XI |
| XII · falsche Uhren unter den vier Lernquellen | 40 | XII |
| XII · falsche Uhr allein bei der fünften Quelle | 40 | XII |
| XII · verdrehte oder gespiegelte Einheitsrichtungen | 80 | XII |
| XIII · unvollständige Echobereiche | 80 | XIII |
| XIII · veränderte Antwortschablone | 80 | XIII |

[K] Jede der 769 verschiedenen Eingaben hat die Länge und Einsenzahl der Referenz. Die 640 inhaltlich veränderten Folgen müssen je genau eine geänderte Modultafel, drei identische Kopien und eine gültige neue Prüfzeile haben. Für die Gleichheit der Bitdichte werden Varianten nur nach Struktur, Hamming-Gewicht, Länge und Eindeutigkeit ausgewählt. Keine Auswahl nach einer Entscheidung des Empfängers. Jede Probe wird vor Auswertung gehasht.

## Vorab festgelegte Regeln

- Eingang ist jeweils ein vollständiges getaktetes Fenster. Abarbeitung ohne Dateinamen und Labels über stdin in einem separaten, isolierten Python-Prozess mit einer Kopie des Decoders. Erst alle Antworten protokollieren, dann den Klassenschlüssel zuordnen.
- 32 Lern- und acht Prüfentscheidungen im Modul X. Kumulative Mehrheit mit Gleichstand zugunsten null muss die einzige passende Regel sein. Alle acht Schlussentscheidungen müssen das Feedback treffen.
- Die radiale Reihenfolge der acht Bahnen, die gemeinsame Einheitszeile an Position drei und vier Rückverweise sind verbindlich. Für die Kepler-Relation gilt eine relative Grenze von 0,2 %. Massen und Radien müssen die kodierte Dichte reproduzieren.
- Nur Quellen eins bis vier bestimmen Orts- und Zeitlösung. Die fünfte Quelle und das zusätzliche Richtungsziel sind Prüfwerte. Die maximale Differenz zweier Einheitsvektoren ist 25 Millionstel. Zeitfehler dürfen höchstens zwei Einheiten der übertragenen Periodenskala betragen. Keine Änderung der Grenzen nach dem Lauf.
- Alle 13 Module, das geometrische Verhältnis, drei vollständige Echobereiche, die Antwortform und die fünf Integritätsfelder müssen stimmen. Die JSON-Rekonstruktion muss bitgleich sein, die Position im Modell bis auf 0,00001 Basislängen und die Epoche bis auf 0,000001 Bezugsumläufe. Keine Korrektur an der intakten Hauptprobe.
- Erfolg verlangt eine richtige Annahme und 640 + 128 Ablehnungen an der vorgesehenen Stufe. Die Prüfung aller Positionen mit je einer Bitinversion, die Prüfung der Vorgänger und die lokalen Antworttests werden separat ausgewiesen.

## Ausführung

CPython 3.12.16, Vorgänger-Seed 1705, Reihenfolge innerhalb der Lernrunden 3005 zur Byteausrichtung, Kontrollseed 31337 und Mischseed 130003. SHA-256 der Programme, des Prüfplans und der Eingabefenster werden vor dem Empfängerlauf gespeichert. Zeiten umfassen Kommunikation und beim ersten Fall auch den Programmstart.

## Externer Folgetest

Für unabhängige Teams oder isolierte KI-Sitzungen genau eine neutral benannte Datei je Versuch verteilen. Keine anderen Proben, Ansichten, Quellen, Sollwerte oder Titel mitgeben. Die Proben enthalten eine intakte Referenz und je zwei Beispiele der neun fachlichen Fehlergruppen. Die externe Prüfung ist vorbereitet und wurde nicht durchgeführt. Vor dem Öffnen des Schlüssels Arbeitszeit, Hilfen, verworfene Lesarten, erkannte Strukturen, Fehlerort und Unsicherheiten festhalten. Pro korrekt erklärtem Modul ein Punkt. Bei beschädigten Folgen korrekte Stufen bis zum Fehler und Lokalisation separat zählen. Eine angenommene Referenz muss zusätzlich durch den bitgleichen Rückbau und eine gültige lokale Antwort belegt werden.
