"""Ergänzende Prüfung der Modellgrenze an extern tabellierten Linien.

Getrennt vom Hauptlauf. O VIII ist die Hauptprobe. Die fünf übrigen Linien
werden nach dem Hauptlauf mit unverändertem Modell und unveränderter Schranke
eingesetzt. Die Soll-Ladung wird nur zur Auswertung verwendet.
"""
import json

import decoder
import encoder

# ASTRO-H Cook Book, Tab. 1.1, Ly-alpha-1, Wellenlängen in 10^-6 Å
LINES = [(8, 18967100), (11, 10023200), (12, 8419200), (16, 4727350),
         (20, 3018480), (26, 1778202)]


def compare():
    p = encoder.Profile(rev02=True)
    results = []
    for z, ticks in LINES:
        tables = encoder.lessons(p)
        # Alle Referenzperioden um eine Zehnerstelle höher auflösen.
        for r in tables[0][-3:-1]:
            r[3:] = [n*10 for n in r[3:]]
        tables[0][-1] = encoder.period_row(2, 1, 1215668240, ticks)
        words = encoder.modules(p)[:4]+encoder.to_words(tables, p)
        wire = encoder.seal(words, p)
        decision = decoder.decode(wire)
        results.append(dict(literature_z=z, wavelength_micro_A=ticks,
                            predicted=decision.get("V", {}).get("predicted_z"),
                            relative_residual=1215668240/(ticks*z*z)-1,
                            stage=decision["stage"], reason=decision.get("reason")))
    return results


if __name__ == "__main__":
    print(json.dumps(compare(), ensure_ascii=False, indent=2))
