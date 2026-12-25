# Historische Formatspezifikation · REV. 01

Auszug aus der ursprünglichen Dokumentation. Befehle und Speicherorte für diese Version stehen in der übergeordneten README.

## 2 · Bitgenaue Spezifikation [K]

### I · Kanal und Grenzen

Die Funktion `word` setzt jede logische Ziffer in einen aktiven Impuls um. Dauer und Zwischenraum werden in Takten gemessen. In der Referenz wird die 0 durch einen aktiven Takt, die 1 durch zwei aktive Takte dargestellt. Die niedrigste Pausenklasse liegt zwischen Ziffern desselben Wortes. Zwischen zwei Objekten steht jeweils genau die für diese Ebene vorgesehene Pause. Kürzere Trennpausen werden dort nicht addiert.

| Rang | Dauer im Referenzstrom | Funktion |
|---|---:|---|
| 1 | 1 | Ziffern desselben Wortes trennen |
| 2 | 2 | Wörter derselben Zeile trennen |
| 3 | 3 | Zeilen trennen, auch vor der Prüfzeile |
| 4 | 4 | Module trennen |
| 5 | 5 | Rahmen einschließlich letzter Kopie abschließen |

Die Klassen sind `g, 2g, 3g, 4g, 5g`. Der Decoder bestimmt `g` von 1 bis 4. Beide aktiven Dauern sind verschieden und liegen zwischen 1 und 8. Das erste Bit im normierten Rahmen ist aktiv. Der Rhythmus der vier Basiszeilen steht in Pulswörtern als `A^i B^i (AB)^i` mit `i = 1, 2, 3, 4`. Die Buchstaben bezeichnen im Bericht die zwei beobachteten Pulsformen. Die dritte Spalte überprüft die Wiederholung der beiden ersten Grundformen. Die Längenfolge wird in den Ecken von III wiederverwendet.

Ein Rahmen enthält den Rumpf aus I, II, III und IV, eine Zeilenpause, die Prüfzeile und die längste Pause. Seine Kopien stehen direkt hintereinander. Rumpf, Prüfzeile und letzte Pause einschließlich aller Marker werden durch dieselbe Wiederholung geschützt. Das Profil erlaubt 3, 5, 7 oder 9 Kopien, höchstens 2.000.000 empfangene Bits und insgesamt höchstens eine abweichende Bitposition. Für jede teilende Kopienzahl wird positionsweise die Mehrheit der ersten drei Kopien ermittelt und die Hamming-Distanz über **alle** Kopien aufsummiert. Bei höchstens einer Abweichung ist diese Mehrheit exakt. Ein größerer Abstand schließt die Hypothese aus. Zeitrichtung und Polarität werden jeweils in beiden Varianten geprüft. Genau eine vollständige Lösung muss bestehen.

Verlust, Einfügung und weitere Ersetzungen haben keine Korrekturgarantie. Zwei identische Fehler in zwei der drei Kopien können lokal eine falsche Mehrheit bilden. Die Struktur- und Inhaltsprüfungen reduzieren in solchen Fällen Fehlannahmen. Ein gültiges alternatives Codewort bleibt grundsätzlich möglich.

### II · Zahl und Operation

Neun Zeilen tragen links 0 bis 8 gleiche Zählwörter, dann das wiederkehrende Gleichheitswort, dann die kanonische Zahl. Die Null hat links kein Zählwort. Alle vier Kombinationen aus Ziffernzuordnung und Stellenreihenfolge werden erprobt. Eine mehrstellige Zahl hat an der höchstwertigen Stelle eine Eins. Die beiden Operatorwörter von 2 bis 16 Ziffern sind unter der erschlossenen Ordnung keine kanonischen Zahlen. Zahlenwörter sind auf 64 Stellen begrenzt.

Die 25 Gleichungen decken alle geordneten Paare von 0 bis 4 genau einmal ab. Der Empfänger vergleicht auf den 16 Paaren mit beiden Werten unter 4 die Regeln Summe, Produkt, Betrag der Differenz, beide gerichteten Differenzen, Minimum, Maximum, XOR, ODER, UND und die beiden Projektionen. Genau eine Regel muss passen und als Voraussetzung für III die Addition liefern. Die neun Gleichungen mit mindestens einer 4 werden danach geprüft. Es sind zurückgehaltene Gleichungen innerhalb desselben Signals.

[B] Die Zeile für 2 + 3 = 5 besteht aus den folgenden fünf Wörtern. Die vollständige Verbindung lautet `1101001011010011011001011001101011`.

| Funktion | 2 | Addition | 3 | Gleichheit | 5 |
|---|---|---|---|---|---|
| Ziffernfolge | 10 | 010 | 11 | 01 | 101 |
| Aktive Impulsdauern | 2, 1 | 1, 2, 1 | 2, 2 | 1, 2 | 2, 1, 2 |
| Rohbits ohne Wortpause | 1101 | 101101 | 11011 | 1011 | 1101011 |

### III · Geometrie

Genau ein Wort enthält alle Rasterziffern. Maßgeblich ist die Zahl der Impulse nach dem Entfernen der Pausen. Zwei verschiedene Primzahlen von 11 bis 251 müssen das Rechteck aufspannen. Die getesteten Größen sind beide Zeilenlängen, gerader oder alternierender Zeilenlauf, horizontale und vertikale Spiegelung und Transposition. Die 32 Kandidaten werden vollständig geprüft. Der Empfänger liest den Radius aus der mittleren Zeile und prüft die mittlere Spalte. Er verlangt für **jede** innere Zelle genau den Wahrheitswert von `dx² + dy² ≤ r²`. Die Quadrate entstehen aus aufeinanderfolgenden ungeraden Summanden. Die Zellen sind im Modell quadratisch.

Der äußere Ring ist getrennt messbar. Die horizontalen Läufe oben links, oben rechts, unten links und unten rechts haben die aus I gewonnenen Längen 1, 2, 3, 4. Ein zusätzliches gesetztes Feld liegt in der zweiten Zeile ganz links. Alle übrigen Randfelder müssen leer sein. Im Referenzbild sind 1.257 Innenpunkte und 11 Orientierungsmarken gesetzt.

[B] Ohne die Zusatzmarke erzeugen gleichgerichtete und alternierende Zeilen dieselbe Folge. Beide Randzeilen haben einen geraden Index ab null und die inneren Zeilen sind spiegelsymmetrisch. Der Regressionstest weist diese Gleichheit direkt nach. Kanonische Orientierung meint ausschließlich die Bezugslage im Protokoll. Eine absolute Raumrichtung folgt daraus nicht.

### IV · Dimensionslose Messrelation

Die erste Skala verwendet den Radius und die tatsächliche Punktzahl aus III. Die restlichen Skalen sind Rechenbeispiele für jeweils verdoppelten Radius. Der zulässige Bereich umfasst 3 bis 12 Skalen bis Radius 65.536. In der Referenzzeile steht `r D L U N = D + D + D + m`. Die Zahl der D-Summanden ergibt den ganzzahligen Quotienten und `0 ≤ m < D` den Rest. Der Empfänger prüft alle 24 möglichen Spaltenzuordnungen der ersten vier Felder über alle Zeilen gemeinsam.

- `D = r²` ist die Fläche des Vergleichsquadrats.
- `T` zählt ganzzahlige Paare mit x, y ≥ 1 und x² + y² ≤ D in einem Quadranten.
- `N = 4T + 4r + 1` zählt die Gitterpunkte der geschlossenen Kreisscheibe. Die Achsen und der Mittelpunkt werden genau einmal erfasst.
- `L = 4T` zählt vollständige Einheitsquadrate anhand ihres entferntesten Eckpunkts.
- `U = 4(T + 2r + 1)` zählt berührte Einheitsquadrate anhand ihres nächsten Eckpunkts einschließlich bloßer Berührungen.

Unter dem euklidischen Modell liegt der kontinuierliche Quotient der Kreisfläche zur Fläche des Radiusquadrats in jedem Intervall `[L/D, U/D]`. Der Schnitt aller Intervalle ist die belastbare Eingrenzung. `N/D` ist nur eine Punktschätzung. Der Sender verwendet ganzzahlige Quadratwurzeln, der Empfänger zählt den Rand mit einer unabhängigen Treppenfunktion ab. Die Prüfung verwendet nur ganze Zahlen und rationale Brüche. Dezimalstellen werden ausschließlich für die Ausgabe berechnet. Es gibt keinen hinterlegten Wert für π und keine physikalische Zeit- oder Längeneinheit.

### Integrität und Dateiabgrenzung

Die fünf Zahlen der Prüfzeile sind Modulzahl, Kopienzahl, Rumpflänge, Zahl aktiver Takte und Summe der einsbasierten Positionen aller aktiven Takte. Der Rumpf reicht vom ersten aktiven Bit bis zum letzten Bit der letzten Messgleichung, einschließlich aller inneren Pausen. Der ermittelte Vektor ist `[4, 3, 9470, 5508, 26051493]`. Die Prüfzeile wird vollständig aus dem Rumpf und der erkannten Struktur neu berechnet. Sie ist eine einfache Fehlerkontrolle. Die 480 gezielten Prüfbeispiele demonstrieren, dass sie allein nicht genügt. Revision 1 ist extern in Dokumentation und Dateihashes fixiert. Eine auf dem Kanal gelernte Versions- und Antwortsyntax bleibt Aufgabe von XIII.

| Bereich | Bitposition im normierten Rahmen, beide Grenzen inklusive |
|---|---|
| I | 1–113 |
| II | 118–1.232 |
| III | 1.237–6.545 |
| IV ohne Prüfzeile | 6.550–9.470 |
| Prüfzeile | 9.474–9.619 |
| Kopienende | 9.620–9.624 |

`signal.bits` enthält ausschließlich die beiden Textbytes für 0 und 1, ohne Leerzeichen oder Zeilenumbruch, wie beim Reproduzierbarkeitsverfahren des Buchs. `signal.bin` enthält genau dieselben Bits dicht gepackt, höchstwertiges Bit jedes Bytes zuerst. Kein Header und keine Füllbits. Der Sender schreibt die gepackte Variante nur bei durch acht teilbarer Länge. Die beiden Hashes beziehen sich auf die jeweiligen Dateibytes und werden vom Empfänger nie als Entscheidungskriterium gelesen.

