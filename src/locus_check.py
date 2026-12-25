"""Zusatzkontrolle außerhalb des Hauptlaufs. Jede der fünf Quellen einmal auslassen."""
from fractions import Fraction
import json
from math import dist

import decoder as rx
import encoder as tx


def check():
    rows = tx.locus()
    scale, freq, ticks, _ = rows[0]
    output = []
    for withheld in range(1, 6):
        fit = [row for i, row in enumerate(rows[1:6], 1) if i != withheld]
        site, elapsed = rx.fit_site(fit, scale)
        row = rows[withheld]
        _, chord = rx.check_sight(row, site, scale)
        predicted = row[12] + elapsed*row[13]/scale
        output.append(dict(holdout=withheld, site=site, epoch=float(elapsed/ticks),
                           site_error=dist(site, tx.true_site()),
                           epoch_error=float(abs(elapsed/ticks-Fraction(21, 4))),
                           direction_chord=chord, period_error_ticks=float(abs(predicted-row[14]))))
    return output


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
