# CAECUS-XIII · Quellen und Bezugssysteme

[B] Das Konzept stammt aus C.A.Z., *ARECIBO XIII – MAGNVM OPVS SIGNALIS*, Book V3, besonders S. 11, 14–15 und 18–19. Die frühere Implementierung, ihre Referenzbytes und die Datenquellen für I–IX stehen unter `legacy`. Die hier aufgeführten Namen sind allein für die wissenschaftliche Zuordnung durch Menschen bestimmt. Der Decoder lädt weder Kataloge noch diese Datei.

## XI · Planetensystem

1. NASA/JPL, [Approximate Positions of the Planets, Tabelle 1](https://ssd.jpl.nasa.gov/planets/approx_pos.html). Verwendet werden die acht großen Halbachsen der J2000-Näherung für 1800–2050. Zeile drei bezeichnet den Erde-Mond-Schwerpunkt.
2. NASA/JPL, [Planetary Physical Parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html). Verwendet werden siderische Umlaufzeit, Masse und mittlerer Radius der acht Planeten. Die Tabelle `BODIES` des Encoders dokumentiert die übernommenen Dezimalwerte.

[K] Alle Größen werden spaltenweise auf die dritte Zeile normiert. Das Modell behandelt den Zentralkörper als gemeinsamen Schwerpunkt. Planetenmassen, Störungen und die Zusammenführung verschiedener Tabellen begrenzen die Kepler-Näherung. Der Erdradius ist der mittlere Radius, keine Bahngröße. Die Referenzen auf VI–IX sind Bestandteile der konstruierten Botschaft. Die Daten in diesen früheren Modulen stellen keine Messung der irdischen Biosphäre dar.

## XII · Fünf Referenzquellen und ein Richtungsziel

3. University of Manchester, Jodrell Bank, [Jodrell Bank Live! Pulsars](https://www.jb.man.ac.uk/vlbi/inter/pulsars.html). Verwendet werden die historischen Felder RAJ, DECJ, d, P, Pdot und Pepoch. Die unten aufgeführten Nachkommastellen der Perioden sind sinnvoll gerundet. Maßgeblich für eine Reproduktion sind die im Sender eingefrorenen Dezimalzahlen.
4. NASA/Hubble, [Ground-Based Image of M13](https://science.nasa.gov/asset/hubble/ground-based-image-of-m13/). Bildfeld bei 16 h 41 min 41,63 s und +36° 27′ 40,71″. In der Konstruktion wird der gerundete Entfernungswert 7,6 kpc verwendet. Die Richtung bezieht sich auf das angegebene Bildfeld.

| ID | Katalogbezeichnung | d in kpc | P in s | dP/dt | Pepoch in MJD |
|---|---|---:|---:|---:|---:|
| 1 | J0953+0755 | 0,12 | 0,25306506819 | 2,29150 × 10⁻¹⁶ | 41500 |
| 2 | J1136+1551 | 0,27 | 1,18791153608 | 3,732730 × 10⁻¹⁵ | 41664 |
| 3 | J1645−0317 | 2,90 | 0,38768879135 | 1,7810 × 10⁻¹⁵ | 40622 |
| 4 | J1932+1059 | 0,17 | 0,226517820862 | 1,156610 × 10⁻¹⁵ | 48381 |
| 5 | J2113+4644 | 5,00 | 1,014684902209 | 7,115 × 10⁻¹⁶ | 48382 |

[B] Diese historischen Entfernungen sind für präzise Navigation ungeeignet. Beispielhaft berichtet Brisken et al., [Measurement of the Parallax of PSR B0950+08 Using the VLBA](https://arxiv.org/abs/astro-ph/0005324), eine Entfernung von 280 ± 25 pc. Der hier eingefrorene ältere Listenwert für dieselbe Quelle beträgt 120 pc.

[K] Die Daten bilden einen geschlossenen Rechentest. Alle Positionen und Sichtungen werden aus derselben historischen Geometrie konstruiert. Die Richtungsauflösung des Bitformats ist keine Aussage über Messfehler. Bei den Uhren wird jede Periode von ihrer eigenen Pepoch linear auf MJD 50000 fortgeschrieben. Das Datum des simulierten Signals liegt 5,25 Bezugsumläufe später. Diese Wahl hat keinen Bezug zum Sendetermin von 1974. Eigenbewegung, unterschiedliche Lichtlaufzeiten, Laufzeitkorrekturen, Messunsicherheit, Änderungen der Periode jenseits der ersten Ableitung und Sprünge bleiben außerhalb des Modells. Die fünfte Quelle ist für die Parameteranpassung und für die Konstruktion der Achsen entbehrlich. Der Zielvektor wird separat geprüft.

## XIII · Sender

5. National Astronomy and Ionosphere Center, [The Future of the Arecibo Observatory](https://www.naic.edu/arecibo/phil/AreciboObservatory_whitepaper_rv6.pdf), Beschreibung des sphärischen 305-m-Reflektors.
6. [A protocol for messaging to extraterrestrial intelligence](https://arxiv.org/pdf/1101.4968#page=5), historischer Sendewert 2380 MHz. Siehe auch [Planetary Radar at the Arecibo Observatory](https://arxiv.org/pdf/2604.00332#page=3).
7. NIST, [Lichtgeschwindigkeit im Vakuum](https://physics.nist.gov/cuu/Constants/Value/c.html), 299.792.458 m/s.

[K] Die geometrische Kennzahl setzt den nominellen Durchmesser zur Vakuumwellenlänge ins Verhältnis. Aus diesem Wert allein folgt weder eine eindeutige Anlage noch eine effektive Apertur oder ein Antennengewinn. Es gibt keine Sendefunktion.
