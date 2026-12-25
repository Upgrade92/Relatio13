# REV. 02 · Protokollauszug

## Unveränderte Kanalschicht [K]

Die Pausen zwischen Ziffern, Wörtern, Zeilen, Modulen und vollständigen Rahmen dauern in der Referenz 1, 2, 3, 4 und 5 Takte. Das Zahlwort hat die höchste Stelle zuerst. Ein kurzer aktiver Impuls bezeichnet 0, ein langer 1. Drei Kopien schließen auch die Marker ein. Positionsweise Mehrheit der ersten drei Kopien und höchstens eine abweichende Stelle über alle Kopien bilden die Fehlerregel. Wie zuvor sucht der Empfänger auch bei 5, 7 oder 9 Kopien, beiden Zeitrichtungen und Polaritäten. Nur eine vollständige gültige Lesart darf bestehen. Es gibt keine Garantie für mehrere Fehler, Einfügungen, Löschungen, Drift oder abgeschnittene Fenster.

[B] Die ersten 9.470 Bits des normierten Rahmens sind bitgleich mit dem früheren Rumpf. Die Abschlusszeile steht nach der letzten Stufe. Die Prüfung umfasst Modulzahl, Kopienzahl, Rumpflänge, Zahl aktiver Takte und Summe ihrer ab eins gezählten Positionen. Der neue Vektor lautet `[9, 3, 24787, 13767, 166643060]`. Der Rahmen misst 24.960 Bit. Die Dateihashes dienen ausschließlich der Reproduzierbarkeit.

| Teil | Bitposition im ersten Rahmen, beide Grenzen inklusive |
|---|---|
| I–IV | 1–9.470 |
| V | 9.475–13.641 |
| VI | 13.646–16.377 |
| VII | 16.382–17.550 |
| VIII | 17.555–22.995 |
| IX | 23.000–24.787 |
| Prüfzeile | 24.791–24.955 |
| Kopienende | 24.956–24.960 |

Der Anhang `legacy/REV01.md` beschreibt I–IV. `signal.bits` verwendet nur die Dateibytes für die Zeichen 0 und 1 ohne Zeilenumbruch. `signal.bin` enthält genau 9.360 Bytes, höchstwertiges Bit zuerst, ohne Kopf- oder Füllbits. Der Sender schreibt gepackte Daten für durch acht teilbare Bitzahlen. Der dokumentierte Seed 1705 wurde vor der Auswertung für genau dieses Format gewählt.

## V · Atomus

[K] Die Zahlen aus II, die Quadrate aus III und die Quotienten aus IV tragen die Messrelation. Für eine Einzelelektronen-Näherung sei `Z` die positive Kernladungszahl, `u > l` ein Übergang und `R` eine dimensionslose Frequenz relativ zur Linie 2 → 1 bei Einheitsladung. Im Suchraum gelten

```text
R = Z^a × (1/l^b − 1/u^b) / (1 − 1/2^b)
a, b aus {1, 2, 3}
```

Die ersten 39 Zeilen enthalten `Z u l P Q 2Q 3Q` mit gekürztem `P/Q = R`. Die Perioden stehen im reziproken Frequenzverhältnis, also `P = T_ref` und `Q = T_Linie` in einem gemeinsamen Zählmaß pro Zeile. Die Vielfachen sind Periodenmarken als Zahlen. Der Kanal selbst schwingt nicht mit den angegebenen optischen Frequenzen. Die drei Trainingsübergänge sind 3 → 1, 4 → 1 und 3 → 2. Die letzten drei Zeilen stammen aus tabellierten Vakuumwellenlängen [1–3]. Sie nutzen ein gemeinsames Zählmaß, das sich im Verhältnis herauskürzt. Die ersten beiden prüfen bekannte Übergänge der Einheitsladung bei relativer Toleranz 0,1 %. Die letzte Zeile lässt Z weg, enthält einen zuvor unbenutzten Übergang und fordert genau einen Treffer innerhalb 0,5 %. Bei keinem oder mehreren Treffern verwirft der Empfänger die Probe. Die neue Linie beeinflusst die Modellwahl nicht.

[B] Das einzige passende Exponentenpaar ist (2, 2). Das Verhältnis 1215,66824 / 18,9671 = 64,09352194 liefert Z = 8. Für das Modell ist 64 der Sollwert, die relative Abweichung beträgt 0,1461 %. Die Soll-Ladung wird nur in der Auswertung verglichen. Die 39 Lernwerte sind Modellwerte, die drei Vergleichswerte beruhen auf Tabellen. Die Z²-Regel ist eine Näherung für wasserstoffähnliche Ionen und beschreibt keine allgemeinen neutralen Mehrelektronenspektren.

[B] Der gesonderte Lauf `spectral_check.py` ersetzt die letzte Linie mit höherer Zählauflösung. Die Hauptlinie und die Varianten Z = 11, 12, 16 liegen im Band. Die realen Vergleichswerte für Z = 20 und 26 werden bei 0,6855 % bzw. 1,1317 % Abweichung abgelehnt. Die Schranke blieb unverändert. Das ist eine Grenze der Modellabdeckung. Diese sechs Fälle zählen nicht zu den 641 Hauptfällen.

## VI · CHNOPS und Vergleichsgruppe

[K] Vier synthetische Zähltabellen tragen jeweils eine Gesamtzahl, ein gewichtetes Moment und 13 Spalten. Die erste Zeile definiert die Normbasis 10.000, vier Proben und sechs Kernplätze. Die zweite Zeile behauptet die Z-Zuordnung. Nach den Proben folgen vier Prüfzeilen.

1. Für jede Spalte j wird aus ihrem Gesamtwert und dem übertragenen Gewicht `Z_j^a × Summe_j` die eindeutige Ladungszahl aus V rekonstruiert. Jede Probe muss zusätzlich ihr Zeilenmoment und ihre Gesamtmenge erfüllen.
2. Die zweite Prüfzeile enthält die Summen der je Probe auf die Normbasis umgerechneten Zählwerte. Division durch die Probenzahl ergibt die Mittelwerte.
3. Die dritte enthält die Spannweiten der normierten Werte.
4. Eine 0/1-Maske behauptet die Kerngruppe. Alle 1.716 Sechsergruppen werden anhand ihrer mittleren Gesamtanteile verglichen. Es muss genau einen Sieger geben und die Maske muss ihn bezeichnen.

[B] Die Bezugszahlen sind 10.000, 20.000, 30.000 und 40.000. Die stärkste Gruppe ist 1, 6, 7, 8, 15, 16 mit 39.509/40.000 = 98,7725 %. Die sieben weiteren Kandidaten sind 11, 12, 17, 19, 20, 26, 30 [4]. Das Ergebnis beschreibt die konstruierten Tabellen. Eine allgemeine Häufigkeit, biologische Notwendigkeit oder Herkunft lässt sich daraus nicht ableiten.

## VII · Molecula

[K] Zunächst verbinden drei Zählreihen die Kantengewichte 1, 2 und 3 mit wiederholten Einheiten. Je Graph folgen vier Zeilen mit Knotentypen, Tripeln `Start-ID Ziel-ID Ordnung`, Elementbilanz in aufsteigender Kernreihenfolge und einer zweiten Darstellung des gewichteten Baums. Auf doppelte Kanten, Schleifen, Zusammenhang und genau n−1 Kanten wird geprüft. Drei Zweiknotengraphen und ein Stern führen die lokalen Summen zulässiger Kantengewichte ein.

Das kanonische Baumwort enthält pro Knoten Ladungszahl und Kinderzahl, gefolgt von den lexikografisch sortierten Zweigen aus Kantengewicht und Unterbaum. Die kleinste Kodierung über alle Wurzelwahlen entfernt den Einfluss der Knotennummern. Jede Grafik muss mit ihrem Baumwort übereinstimmen. Das letzte Paar muss dieselbe Bilanz, gültige lokale Bindungssummen und zwei verschiedene Baumwörter besitzen.

[B] Die Testbäume haben neun Knoten und acht Kanten. Für beide gilt die Bilanz 6, 2, 0, 1, 0, 0. Die schweren Knoten sind 6–6–8 und 6–8–6. Die menschliche Zuordnung lautet Ethanol und Dimethylether [5]. Der Empfänger verwendet keine Namen. Ringe, Stereochemie und allgemeine chemische Stabilität sind außerhalb dieses Baummodells.

## VIII · Codex

[K] Die sechs Graphpositionen dienen als Zahlenreferenzen. Aus den gemeinsamen Grenzpositionen der 64 Lernzeilen `Start a b c Ende y` gewinnt der Decoder 5 und 6 als Marker. Es bleiben vier innere Zeichen und 64 geordnete Tripel mit jeweils genau einer Ausgabe. Mehrere Tripel können dieselbe Ausgabe haben. Die Einträge sind künstlich und tragen keine genetischen Sequenzdaten.

Acht neue Folgen aus je 8 bis 15 Tripeln stehen zwischen unveränderten Markern, danach folgt die jeweilige Ausgabe. Es werden beide Richtungen mit zyklischen Phasen 0, 1 und 2 geprüft. Das zyklische Verschieben erhält die Länge und alle Zeichen. Die einzige passende Lesart muss vorwärts bei Phase null beginnen.

[B] Die sechs Ausgaben haben 11, 11, 11, 11, 10 und 10 Urbilder. In allen acht Folgen ist genau eine von sechs Lesarten richtig. Neue Kombinationen bekannter Tripel prüfen Gruppierung und Richtung. Die Regeln sagen nichts über die Zuordnung eines ungelernten Tripels aus.

## IX · Vita

[K] Die erste VIII-Ausgabe mit acht Zahlen wird als vollständig zu erhaltende Vorlage übernommen. Ein gerichteter, einfacher Zyklus umfasst alle acht Positionen und schließt die Systemgrenze. Der Rand ist geometrisch geschlossen, das Modell erlaubt bilanzierte Flüsse über die Grenze. Es zählt abstrakte Stoffeinheiten.

Jeder Zeitpunkt umfasst `t Anzahl Bestand Zufluss Abfluss` und je Einheit `ID Vorgänger-ID Masse Kopienzahl vollständige Vorlagen`. Für jeden Schritt muss `Bestand_alt + Zufluss = Bestand_neu + Abfluss` gelten. Die Einzelmassen müssen sich zum Bestand ergänzen. Erst danach prüft der Decoder die Phasen Wachstum, Verdopplung der Vorlage und Teilung mit je zwei neuen IDs, korrekten Eltern und lokaler Massenerhaltung. Ein bloßer Wechsel freier IDs ist zulässig.

[B] In sieben Zuständen steigt die Zahl der Einheiten von 1 auf 2 und dann 4. In der passiven Anlagerung steigt der Bestand von 8 auf 56 ohne Teilung. Der stationäre Vergleich hält ihn bei 8. Beide erfüllen die Bilanz und scheitern an den Zustandsübergängen. Ein passiver Automat, der exakt dieselben Relationen nachbildet, wäre mit diesem Messsatz ununterscheidbar. Das Verfahren prüft den definierten Ablauf und kann kein Leben feststellen.

## Quellen für die externen Referenzen

1. OpenStax, [University Physics Vol. 3, 6.4, Gleichung 6.52](https://openstax.org/books/university-physics-volume-3/pages/6-4-bohrs-model-of-the-hydrogen-atom).
2. NIST, [Persistent Lines of Neutral Hydrogen](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable3_a.htm). Gewählte Vakuumlinien in Å sind 1215,66824, 1025,7222 und 972,5367.
3. ASTRO-H, [Cook Book, Tabelle 1.1](https://heasarc.gsfc.nasa.gov/docs/xrism/documents/AHCookBook_v1.02.pdf#page=5), Spalte Lyα₁. Die Zählwerte in `spectral_check.py` verwenden eine gemeinsame Auflösung von einem Millionstel Å.
4. IUPAC, [Periodic Table of the Elements](https://list.iupac.org/reports/periodic_table/IUPAC_Periodic_Table-19Feb09.pdf). Nur zur Einordnung der Zahlen im Bericht.
5. Chemistry LibreTexts, [Isomerism and properties](https://chem.libretexts.org/Ancillary_Materials/Worksheets/Worksheets%3A_Inorganic_Chemistry/Structure_and_Reactivity_in_Organic_Biological_and_Inorganic_Chemistry/07%3A_Intermolecular_Attraction_and_Structure-Property_Relationships/7.8%3A___Isomerism_and_properties).
