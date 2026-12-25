"""Empfänger für ein endliches, getaktetes Bitfenster, ohne Wörterbuch oder Sollhash.

Die Suchfamilie ist vorgegeben. Jede Zuordnung und jedes Ergebnis wird am
konkreten Eingang geprüft. Keine Imports aus Sender, Datensatz oder Testlogik.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from itertools import permutations, product, combinations
from math import isqrt, sqrt, gcd
from pathlib import Path

MAX_BITS = 2_000_000
STAGES = ("input", "copies", "framing", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "integrity", "unique")
SWAP = str.maketrans("01", "10")


class Reject(ValueError):
    def __init__(self, stage: str, reason: str):
        super().__init__(reason)
        self.stage = stage


def require(ok: bool, stage: str, reason: str) -> None:
    if not ok:
        raise Reject(stage, reason)


def repetitions(bits: str):
    """Erprobt ganze, ungerade Kopien. Maximal eine Abweichung im Gesamtfenster."""
    for k in (3, 5, 7, 9):
        n, tail = divmod(len(bits), k)
        if tail or not n:
            continue
        chunks = [bits[i:i+n] for i in range(0, len(bits), n)]
        nums = list(map(lambda x: int(x, 2), chunks))
        # Unter dem Fehlerbudget sind mindestens zwei der ersten drei identisch.
        x, y, z = nums[:3]
        consensus = (x & y) | (x & z) | (y & z)
        masks = [a ^ consensus for a in nums]
        if sum(a.bit_count() for a in masks) > 1:
            continue
        corrections = [i*n + n - m.bit_length() for i, m in enumerate(masks) if m]
        yield k, format(consensus, f"0{n}b"), corrections


def parse_frame(s: str):
    """Lernt die beiden Impulsdauern und die fünf geordneten Pausenklassen."""
    require(s.startswith("1") and s.endswith("0"), "framing", "Start oder Ende")
    pulses = sorted({len(w) for w in re.findall("1+", s)})
    gaps = sorted({len(w) for w in re.findall("0+", s)})
    require(len(pulses) == 2 and max(pulses) <= 8 and len(gaps) == 5,
            "framing", "Laufklassen")
    a, b, c, d, e = ["0"*n for n in gaps]
    require(gaps[0] <= 4 and gaps == [gaps[0]*i for i in range(1, 6)],
            "framing", "Pausenleiter")
    require(s.endswith(e) and s.count(e) == 1, "framing", "Wiederholungsgrenze")
    parts = s[:-len(e)].split(d)
    require(len(parts) in (4, 9, 13), "framing", "Modulanzahl")
    body, sep, trailer = s[:-len(e)].rpartition(c)
    require(bool(sep and trailer and c in parts[-1]), "framing", "Prüfzeile fehlt")

    def tokens(row):
        # 0 und 1 bezeichnen hier nur kürzeren bzw. längeren Impuls.
        return ["".join("0" if len(p) == pulses[0] else "1" for p in word.split(a))
                for word in row.split(b)]

    blocks = [[tokens(row) for row in block.split(c)] for block in parts]
    footer = blocks[-1].pop()
    return blocks, footer, body, pulses, gaps


def basis(block: list[list[str]]) -> list[int]:
    require(len(block) == 4 and len(block[0]) == 3, "I", "Leiter unvollständig")
    a, b = block[0][:2]
    require(len(a) == len(b) == 1 and a != b, "I", "Zwei Grundzustände fehlen")
    result = []
    for i, row in enumerate(block, 1):
        require(row == [a*i, b*i, (a+b)*i], "I", "Wiederholungsrelation verletzt")
        result.append(len(row[0]))
    return result


def numeric(word: str, invert: bool, little: bool) -> int | None:
    s = word.translate(SWAP) if invert else word
    s = s[::-1] if little else s
    if not s or len(s) > 64 or (len(s) != 1 and s[0] == "0"):
        return None
    return int(s, 2)


OPS = {
    "sum": lambda a, b: a+b, "product": lambda a, b: a*b,
    "difference": lambda a, b: abs(a-b), "left-minus-right": lambda a, b: a-b,
    "right-minus-left": lambda a, b: b-a, "min": min, "max": max,
    "xor": lambda a, b: a ^ b, "or": lambda a, b: a | b,
    "and": lambda a, b: a & b, "left": lambda a, b: a, "right": lambda a, b: b,
}


def arithmetic(rows, ladder, pulses):
    # Leer links, dann je ein zusätzliches Zählwort. Der gemeinsame zweite
    # Eintrag von rechts ist der Kandidat für die Gleichheitsrelation.
    n = ladder[-1]
    limit = n+n
    require(len(rows) == limit+1 + (n+1)**2, "II", "Anzahl Lehrzeilen")
    counts, examples = rows[:limit+1], rows[limit+1:]
    require(all(len(row) == k+2 for k, row in enumerate(counts)), "II", "Zählfolge")
    eq, unit = counts[0][0], counts[1][0]
    require(all(row[:-2] == [unit]*k and row[-2] == eq
                for k, row in enumerate(counts)), "II", "Zählzeichen oder Gleichheit")
    require(all(len(row) == 5 and row[3] == eq for row in examples), "II", "Gleichungsform")
    op = examples[0][1]
    require(op != eq and all(row[1] == op for row in examples), "II", "Operationszeichen")
    candidates = []
    for inv, little in product((False, True), repeat=2):
        def read(w):
            return numeric(w, inv, little)
        if read(unit) != 1 or any(read(row[-1]) != k for k, row in enumerate(counts)):
            continue
        if not (2 <= len(eq) <= 16 and 2 <= len(op) <= 16
                and read(eq) is None and read(op) is None):
            continue
        pairs = {}
        for a, _, b, _, c in examples:
            x, y, z = read(a), read(b), read(c)
            if None in (x, y, z) or (x, y) in pairs:
                break
            pairs[x, y] = z
        if set(pairs) != set(product(range(n+1), repeat=2)):
            continue
        train = [(x, y, z) for (x, y), z in pairs.items() if max(x, y) < n]
        test = [(x, y, z) for (x, y), z in pairs.items() if max(x, y) == n]
        fits = [name for name, f in OPS.items() if all(f(x, y) == z for x, y, z in train)]
        if len(fits) != 1 or fits[0] != "sum":
            continue
        require(all(OPS[fits[0]](x, y) == z for x, y, z in test),
                "II", "Vorhersage an zurückgehaltenen Paaren falsch")
        candidates.append((inv, little, eq, op, train, test))
    require(len(candidates) == 1, "II", "Keine eindeutige additive Zuordnung")
    inv, little, eq, op, train, test = candidates[0]
    desc = {"pulse_for_0": pulses[int(inv)], "pulse_for_1": pulses[1-int(inv)],
            "order": "LSB" if little else "MSB", "tallies": list(range(limit+1)),
            "equality_pulses": [pulses[int(t)] for t in eq],
            "addition_pulses": [pulses[int(t)] for t in op],
            "operation": "sum", "operations_compared": len(OPS),
            "fit": train, "held_out": test}
    return desc, (inv, little, eq, op)


def squares(n: int) -> list[int]:
    """Quadratzahlen durch Addieren aufeinanderfolgender ungerader Zahlen."""
    result = [0]
    odd = 1
    for _ in range(n):
        result.append(result[-1]+odd)
        odd += 2
    return result


def grid_shapes(n: int):
    # Ausschließlich kleine Seitenlängen für ein Raster mit höchstens 251² Zellen.
    def prime(k):
        return 11 <= k <= 251 and all(k % i for i in range(2, isqrt(k)+1))
    return [(w, n//w) for w in range(11, 252) if n % w == 0 and prime(w)
            and prime(n//w) and w != n//w]


def disk(grid):
    """Nur das Innere testen. Richtungsmarken dürfen diese Prüfung nicht helfen."""
    h, w = len(grid), len(grid[0])
    x0, y0 = w//2, h//2
    middle = grid[y0][1:-1]
    span = middle.count("1")
    r = span//2
    if span % 2 == 0 or r < 3 or r >= min(x0, y0):
        return None
    if sum(row[x0] == "1" for row in grid[1:-1]) != span:
        return None
    sq = squares(max(x0, y0))
    total = 0
    for y, row in enumerate(grid[1:-1], 1):
        dy2 = sq[abs(y-y0)]
        for x, bit in enumerate(row[1:-1], 1):
            if (bit == "1") != (sq[abs(x-x0)] + dy2 <= sq[r]):
                return None
        total += row[1:-1].count("1")
    return r, total


def marked(grid, ladder):
    a, b, c, d = ladder
    w = len(grid[0])
    return (grid[0] == "1"*a + "0"*(w-a-b) + "1"*b
            and grid[-1] == "1"*c + "0"*(w-c-d) + "1"*d
            and grid[1][0] == "1" and grid[1][-1] == "0"
            and all(row[0] == row[-1] == "0" for row in grid[2:-1]))


def geometry(block, ladder, grammar):
    require(len(block) == len(block[0]) == 1, "III", "Rasterwort fehlt")
    flat = block[0][0]
    if grammar[0]:
        flat = flat.translate(SWAP)
    shapes = grid_shapes(len(flat))
    require(len(shapes) == 2, "III", "Keine zwei verschiedenen Rasterprimzahlen")
    tested = circular = 0
    found = []
    for w, h in shapes:
        rows = [flat[j:j+w] for j in range(0, len(flat), w)]
        for snake, fx, fy, t in product((False, True), repeat=4):
            tested += 1
            g = [row[::-1] if fx ^ (snake and bool(i % 2)) else row
                 for i, row in enumerate(rows)]
            if fy:
                g.reverse()
            if t:
                g = list(map("".join, zip(*g)))
            match = disk(g)
            if match:
                circular += 1
                if marked(g, ladder):
                    found.append((g, match, w, snake, fx, fy, t))
    require(len(found) == 1, "III",
            f"Orientierungen mit Kreis {circular}, mit Eckmarken {len(found)}")
    grid, (r, count), stride, snake, fx, fy, t = found[0]
    return {"pixels": len(flat), "shapes": shapes, "tested": tested,
            "circle_only": circular, "with_anchors": len(found), "stride": stride,
            "snake": snake, "flip_x": fx, "flip_y": fy, "transpose": t,
            "width": len(grid[0]), "height": len(grid), "radius": r,
            "disk_points": count, "corner_runs": ladder, "grid": grid}


def lattice(r: int):
    """Unabhängige Randwanderung im ersten Quadranten, ohne Gleitkommazahlen."""
    sq = squares(r)
    y = r
    full = touches = 0
    for x in range(r+1):
        while sq[x]+sq[y] > sq[r]:
            y -= 1
        # Nächster Eckpunkt im Kreis genügt für Berührung. Für volle
        # Zellen muss der am weitesten entfernte Eckpunkt im Kreis liegen.
        touches += y+1
        if x:
            full += y
    points = 4*full+4*r+1
    return sq[r], 4*full, 4*touches, points


def mensur(rows, geo, grammar):
    inv, little, eq, op = grammar
    require(3 <= len(rows) <= 12, "IV", "Anzahl Skalen")
    levels = []
    # Die vier Spalten vor der ausführlichen Gleichung sind zunächst
    # unbeschriftet. Genau eine Zuordnung muss über alle Skalen bestehen.
    schemas = list(permutations(range(4)))
    r = geo["radius"]
    lower, upper = Fraction(0), Fraction(4)
    for i, row in enumerate(rows):
        require(r <= 65536 and len(row) >= 9 and row[5] == eq, "IV", "Messzeilenform")
        d, low, high, n = lattice(r)
        if i == 0:
            require(n == geo["disk_points"], "IV", "Rückbezug auf das Raster")
        fields = [numeric(t, inv, little) for t in row[:5]]
        schemas = [order for order in schemas
                   if [fields[j] for j in order] == [r, d, low, high]]
        require(len(schemas) > 0 and fields[4] == n, "IV", "Flächenzählung oder Skala")
        expr = row[6:]
        require(len(expr) % 2 == 1 and all(t == op for t in expr[1::2]),
                "IV", "Summenkette")
        terms = [numeric(t, inv, little) for t in expr[::2]]
        require(None not in terms and all(v == d for v in terms[:-1])
                and terms[-1] < d and sum(terms) == n, "IV", "Quotient oder Rest")
        lower = max(lower, Fraction(low, d))
        upper = min(upper, Fraction(high, d))
        require(lower < upper, "IV", "Kein gemeinsames Flächenverhältnis")
        levels.append(dict(radius=r, area_square=d, inner=low, outer=high, points=n,
                           whole=len(terms)-1, remainder=terms[-1],
                           ratio=str(Fraction(n, d)), estimate=n/d))
        r += r
    require(len(schemas) == 1, "IV", "Spaltenzuordnung mehrdeutig")
    roles = ("radius", "area_square", "inner", "outer")
    return {"levels": levels, "fields_1_based": dict(zip(roles, [i+1 for i in schemas[0]])),
            "bounds_exact": [str(lower), str(upper)],
            "bounds": [float(lower), float(upper)]}


def natural_rows(block, grammar, stage):
    rows = []
    for row in block:
        values = [numeric(w, *grammar[:2]) for w in row]
        require(None not in values, stage, "Keine kanonische Zahlenzeile")
        rows.append(values)
    return rows


def line_frequency(z, hi, lo, a, b):
    # Modellfamilie relativ zum Übergang 2 -> 1 bei Einheitsladung.
    gap = Fraction(1, lo**b)-Fraction(1, hi**b)
    return z**a * gap / (1-Fraction(1, 2**b))


def read_period(row):
    require(len(row) == 6, "V", "Anzahl Periodenfelder")
    hi, lo, p, q, twice, thrice = row
    require(1 <= lo < hi <= 32 and p > 0 and q > 0 and twice == q+q
            and thrice == twice+q, "V", "Periodenfolge")
    return hi, lo, Fraction(p, q)


def spectrum(rows):
    require(len(rows) == 42, "V", "Anzahl der Modell- und Referenzzeilen")
    # Drei Übergänge je Kandidat, zwei Vergleichslinien und eine anonyme Probe.
    observed = {}
    for row in rows[:-3]:
        require(len(row) == 7 and 1 <= row[0] <= 128, "V", "Ladung")
        u, l, ratio = read_period(row[1:])
        key = row[0], u, l
        require(key not in observed and ratio.denominator == row[4], "V", "Doppelte oder ungekürzte Relation")
        observed[key] = ratio
    charges = sorted({z for z, _, _ in observed})
    lines = sorted({(u, l) for _, u, l in observed})
    require(len(charges) == 13 and charges[0] == 1 and len(lines) == 3,
            "V", "Unvollständige Kandidatenmatrix")
    fits = [(a, b) for a, b in product(range(1, 4), repeat=2)
            if all(line_frequency(*key, a, b) == value for key, value in observed.items())]
    require(len(fits) == 1, "V", "Kein eindeutiges Frequenzgesetz")
    a, b = fits[0]
    calibration = set()
    for row in rows[-3:-1]:
        require(len(row) == 7 and row[0] == 1, "V", "Kalibrierzeile")
        u, l, ratio = read_period(row[1:])
        require((u, l) in lines and (u, l) not in calibration and row[3] == rows[-3][3],
                "V", "Gemeinsame Periodenreferenz")
        reference = observed[1, u, l]
        require(abs(ratio/reference-1) <= Fraction(1, 1000), "V", "Kalibrierung")
        calibration.add((u, l))
    # Die Testzeile enthält keine Ladungszahl und wurde oben nicht gefittet.
    u, l, probe = read_period(rows[-1])
    require((u, l) not in lines and rows[-1][2] == rows[-3][3], "V", "Unabhängiger Übergang")
    expected = {z: line_frequency(z, u, l, a, b) for z in charges}
    matches = [z for z in charges if abs(probe/expected[z]-1) <= Fraction(1, 200)]
    require(len(matches) == 1, "V", "Spektralprobe ohne eindeutigen Kandidaten")
    winner = matches[0]
    return dict(charges=charges, powers=[a, b], models_tried=9, training=len(observed),
                lines=lines, calibrations=len(calibration), holdout=[u, l],
                ratio=str(probe), predicted_z=winner, expected=str(expected[winner]),
                relative_error=float(abs(probe/expected[winner]-1)))


def composition(rows, spec):
    require(len(rows) == 10 and len(rows[0]) == 3, "VI", "Kompositionsschema")
    unit, n, k = rows[0]
    known = spec["charges"]
    m = len(known)
    require(unit > 0 and n == 4 and k == 6 and sorted(rows[1]) == known,
            "VI", "Bezugsgröße oder Referenzen")
    samples = rows[2:2+n]
    signed, means, spreads, mask = rows[-4:]
    require(all(len(row) == m+2 and row[0] > 0 and sum(row[2:]) == row[0]
                for row in samples), "VI", "Probenbilanz")
    require(all(len(row) == m for row in rows[-4:]) and set(mask) == {0, 1}
            and sum(mask) == k, "VI", "Spalten oder Gruppengröße")
    power = spec["powers"][0]
    inferred, measured = [], []
    for j in range(m):
        total = sum(row[2+j] for row in samples)
        choices = [z for z in known if z**power*total == signed[j]]
        require(len(choices) == 1, "VI", "Spektrales Spaltengewicht")
        inferred.append(choices[0])
        fractions = [Fraction(row[2+j]*unit, row[0]) for row in samples]
        require(sum(fractions) == means[j] and max(fractions)-min(fractions) == spreads[j],
                "VI", "Normierung oder Streuung")
        measured.append(sum(fractions)/n)
    require(inferred == rows[1], "VI", "Vertauschte Elementzuordnung")
    for row in samples:
        require(sum(x*z**power for x, z in zip(row[2:], inferred)) == row[1],
                "VI", "Gewichtete Bilanz der Probe")
    alternatives = list(combinations(range(m), k))
    # Die Summen der normierten Werte haben alle denselben Nenner n.
    scores = [sum(means[i] for i in subset) for subset in alternatives]
    best = max(scores)
    chosen = tuple(i for i, flag in enumerate(mask) if flag)
    require(scores.count(best) == 1 and chosen == alternatives[scores.index(best)],
            "VI", "Alternative Kerngruppe oder Gleichstand")
    core = sorted(inferred[j] for j in chosen)
    return dict(core=core, extension=sorted(set(known)-set(core)), subsets=len(scores),
                reference=unit, amounts=[r[0] for r in samples], mean_share=str(Fraction(best, n*unit)),
                columns=[dict(z=z, mean=str(v), span=s) for z, v, s in zip(inferred, measured, spreads)])


def canonical_tree(nodes, neighbors):
    """Nummerierungsunabhängiger Vergleich auf bereits geprüften Bäumen."""
    def walk(v, parent):
        branches = sorted((w, *walk(dst, v)) for dst, w in neighbors[v] if dst != parent)
        return (nodes[v], len(branches), *(x for branch in branches for x in branch))
    return list(min(walk(i, -1) for i in range(len(nodes))))


def graph_record(rows, core, orders):
    nodes, edges, counts, witness = rows
    n = len(nodes)
    require(2 <= n <= 16 and len(edges) == 3*(n-1) and set(nodes) <= set(core),
            "VII", "Knoten oder Kantenzahl")
    require([nodes.count(z) for z in core] == counts, "VII", "Falsche Elementbilanz")
    neighbors = [[] for _ in nodes]
    seen = set()
    for j in range(0, len(edges), 3):
        i, k, w = edges[j:j+3]
        key = min(i, k), max(i, k)
        require(1 <= i <= n and 1 <= k <= n and i != k and w in orders and key not in seen,
                "VII", "Ungültige Kante oder Bindungsordnung")
        seen.add(key)
        neighbors[i-1].append((k-1, w))
        neighbors[k-1].append((i-1, w))
    reached, stack = set(), [0]
    while stack:
        u = stack.pop()
        if u not in reached:
            reached.add(u)
            stack.extend(v for v, _ in neighbors[u])
    require(len(reached) == n, "VII", "Kein zusammenhängender Baum")
    degree = [sum(w for _, w in adjacent) for adjacent in neighbors]
    topology = canonical_tree(nodes, neighbors)
    require(topology == witness, "VII", "Nachbarschaft widerspricht dem Baumwort")
    return dict(nodes=nodes, edges=edges, counts=counts, valences=degree, tree=topology)


def molecules(rows, table):
    require(len(rows) == 27 and rows[:3] == [[i]+[1]*i for i in range(1, 4)],
            "VII", "Leiter der Bindungsordnungen")
    orders = [r[0] for r in rows[:3]]
    graphs = [graph_record(rows[i:i+4], table["core"], orders) for i in range(3, 27, 4)]
    valence = {}
    for j, g in enumerate(graphs[:4]):
        if j < 3:
            require(len(g["nodes"]) == 2 and len(set(g["nodes"])) == 1
                    and g["edges"][2] == orders[j], "VII", "Zweiknotige Lehrgraphen")
        else:
            require(len(g["nodes"]) == 5 and sorted(g["valences"]) == [1, 1, 1, 1, 4],
                    "VII", "Sternförmiger Lehrgraph")
        for z, degree in zip(g["nodes"], g["valences"]):
            require(valence.setdefault(z, degree) == degree, "VII", "Widersprüchliche Wertigkeit")
    require(len(valence) == 4, "VII", "Unvollständige Wertigkeitsbeispiele")
    for g in graphs[4:]:
        require(all(valence.get(z) == w for z, w in zip(g["nodes"], g["valences"])),
                "VII", "Wertigkeit des Testgraphen")
    a, b = graphs[-2:]
    require(a["counts"] == b["counts"] and a["tree"] != b["tree"], "VII", "Isomeriepaar fehlt")
    return dict(orders=orders, graphs=graphs, same_counts=True, distinct_trees=True,
                valence_by_z={str(z): v for z, v in valence.items()})


def readings(tokens, rule):
    for reverse in (False, True):
        raw = tokens[::-1] if reverse else tokens
        for offset in range(3):
            s = raw[offset:]+raw[:offset]
            out = [rule[tuple(s[i:i+3])] for i in range(0, len(s), 3)]
            yield reverse, offset, out


def codex(rows, chemistry):
    require(len(rows) == 72 and all(len(r) == 6 for r in rows[:64]),
            "VIII", "Lehrtafel")
    labels = set(range(1, 1+len(chemistry["graphs"])))
    start, stop = rows[0][0], rows[0][4]
    require(start != stop and {start, stop} <= labels, "VIII", "Grenzzeichen")
    alphabet = labels-{start, stop}
    rule = {}
    for row in rows[:64]:
        key = tuple(row[1:4])
        require(row[0] == start and row[4] == stop and set(key) <= alphabet
                and row[5] in labels and key not in rule, "VIII", "Mehrdeutige Zuordnung")
        rule[key] = row[5]
    require(set(rule) == set(product(alphabet, repeat=3)) and set(rule.values()) == labels,
            "VIII", "Unvollständiger Code")
    outputs, sequences = [], set()
    for row in rows[64:]:
        size, remainder = divmod(len(row)-2, 4)
        boundary = 3*size+1
        require(remainder == 0 and 4 <= size <= 32 and row[0] == start and row[boundary] == stop,
                "VIII", "Richtung oder Grenzen")
        tokens, expected = row[1:boundary], row[boundary+1:]
        require(set(tokens) <= alphabet and tuple(tokens) not in sequences, "VIII", "Datenalphabet")
        sequences.add(tuple(tokens))
        matches = [(rev, offset) for rev, offset, out in readings(tokens, rule) if out == expected]
        require(matches == [(False, 0)], "VIII", "Leseraster, Richtung oder Ausgabe")
        outputs.append(expected)
    return dict(start=start, stop=stop, alphabet=sorted(alphabet), triples=len(rule),
                degeneracy=[list(rule.values()).count(i) for i in sorted(labels)],
                outputs=outputs, readings=len(outputs)*6)


def vita(rows, code):
    template = code["outputs"][0]
    unit = len(template)
    require(len(rows) >= 15 and len(rows[0]) == 2*unit, "IX", "Umfang")
    edges = list(zip(rows[0][::2], rows[0][1::2]))
    require({u for u, _ in edges} == set(range(1, unit+1))
            and all(edges[i-1][1] == edges[i][0] for i in range(unit)),
            "IX", "Rand ist kein geschlossener einfacher Zyklus")
    cursor, stock, history = 1, unit, []
    for tick in range(7):
        require(cursor < len(rows) and len(rows[cursor]) == 5, "IX", "Zeitzeile fehlt")
        t, count, new_stock, incoming, outgoing = rows[cursor]
        require(t == tick and 1 <= count <= 16 and cursor+count < len(rows), "IX", "Zeitordnung")
        require(stock+incoming == new_stock+outgoing and (tick or (incoming == outgoing == 0)),
                "IX", "Stoffbilanz verletzt")
        cells = {}
        for row in rows[cursor+1:cursor+1+count]:
            require(len(row) >= 4, "IX", "Zellzeile")
            identity, parent, mass, copies = row[:4]
            require(identity > 0 and identity not in cells and mass > 0 and copies in (1, 2)
                    and row[4:] == template*copies, "IX", "Unvollständige Kopie")
            cells[identity] = [parent, mass, copies]
        require(new_stock == sum(c[1] for c in cells.values()), "IX", "Bestand und Teilsummen")
        history.append(dict(time=t, units=count, stock=new_stock, incoming=incoming,
                            outgoing=outgoing, copies=sum(c[2] for c in cells.values()), cells=cells))
        cursor += count+1
        stock = new_stock
    require(cursor == len(rows), "IX", "Unverbrauchte Zeitzeilen")
    # Bilanzprüfung endet hier. Auch eine passive Historie kann sie bestehen.
    require(history[0]["cells"] == {1: [0, unit, 1]}, "IX", "Anfangsbestand")
    used = {1}
    for prev, now in zip(history, history[1:]):
        old, new = prev["cells"], now["cells"]
        phase = now["time"] % 3
        if phase in (1, 2):
            expected = {i: [i, 2*unit, phase] for i in old}
            require(new == expected, "IX", "Wachstums- oder Kopierphase")
        else:
            require(not (used & set(new)) and {v[0] for v in new.values()} == set(old),
                    "IX", "Abstammung")
            for identity, (_, mass, copies) in old.items():
                children = [v for v in new.values() if v[0] == identity]
                require(len(children) == copies == 2 and sum(c[1] for c in children) == mass
                        and all(c[1:] == [unit, 1] for c in children), "IX", "Aufteilung")
            used.update(new)
    return dict(boundary=edges, cycles=2, history=history, final_units=history[-1]["units"])


def advanced(blocks, grammar):
    result = {}
    tables = []
    previous = None
    for stage, reader, block in zip(("V", "VI", "VII", "VIII", "IX"),
                                    (spectrum, composition, molecules, codex, vita), blocks):
        rows = natural_rows(block, grammar, stage)
        previous = reader(rows) if previous is None else reader(rows, previous)
        result[stage] = previous
        tables.append(rows)
    result["numeric_tables"] = tables
    return result


def cognition(rows, life):
    """Erst Vorhersage, dann Rückmeldung. 32 Lern- und acht Prüfentscheidungen."""
    ids = sorted(life["history"][-1]["cells"])
    require(len(ids) == 4 and len(rows) == 40, "X", "Unvollständige Episoden")
    evidence = {i: [0, 0] for i in ids}
    actions, feedback, reflex, outputs = [], [], [], []
    first, last = {}, {}
    alternatives = [[] for _ in range(6)]
    for j, row in enumerate(rows):
        require(len(row) == 6, "X", "Schrittform")
        x, neg, pos, a, inverse, outcome = row
        require(x in evidence and a+inverse == 1 and outcome in (0, 1),
                "X", "Zustands- oder Aktionsalphabet")
        require([neg, pos] == evidence[x], "X", "Gedächtnis widerspricht der Vorgeschichte")
        if j % 4 == 3:
            require(sorted(r[0] for r in rows[j-3:j+1]) == ids, "X", "Episodenabdeckung")
        predictions = [int(pos > neg), int(pos >= neg), last.get(x, 0), last.get(x, 1),
                       first.get(x, 0), first.get(x, 1)]
        for trial, prediction in zip(alternatives, predictions):
            trial.append(prediction)
        actions.append(a)
        feedback.append(outcome)
        outputs.append(x)
        evidence[x][outcome] += 1
        first.setdefault(x, outcome)
        last[x] = outcome
    for bits in product(range(2), repeat=len(ids)):
        lookup = dict(zip(ids, bits))
        reflex.append(sum(lookup[x] != a for x, a in zip(outputs[:32], actions[:32])))
    require(min(reflex) > 0, "X", "Statische Reflexregel genügt")
    matches = [i for i, seq in enumerate(alternatives) if seq[:32] == actions[:32]]
    require(matches == [0], "X", "Keine eindeutige kumulative Mehrheitsregel")
    require(alternatives[matches[0]][32:] == actions[32:], "X", "Falsche Folgevorhersage")
    require(any(a != f for a, f in zip(actions[:32], feedback[:32]))
            and actions[32:] == feedback[32:], "X", "Fehlende Anpassung an Rückmeldung")
    return dict(training=32, withheld=8, policies=len(reflex)+len(alternatives),
                rule="majority_tie_0", best_reflex_disagreements=min(reflex),
                forecast=actions[32:], actions=actions,
                correct_by_round=[sum(a == f for a, f in zip(actions[i:i+4], feedback[i:i+4]))
                                  for i in range(0, 40, 4)])


def orbits(rows, previous):
    require(len(rows) == 13 and len(rows[0]) == 1, "XI", "Systemtabelle")
    scale = rows[0][0]
    planets = rows[1:9]
    require(10**4 <= scale <= 10**9 and all(len(r) == 5 and min(r) > 0 for r in planets),
            "XI", "Skalen oder Bahnwerte")
    require(all(left[0] < right[0] for left, right in zip(planets, planets[1:])),
            "XI", "Bahnen nicht radial geordnet")
    choices = [i for i, r in enumerate(planets, 1) if r == [scale]*5]
    require(choices == [3], "XI", "Referenzbahn nicht eindeutig an dritter Stelle")
    # Kleine ganzzahlige Exponenten. Die Toleranz beträgt 1/500.
    fits = []
    for tpow, apow in product(range(1, 5), repeat=2):
        for a, t, *_ in planets:
            num = t**tpow * scale**apow
            den = a**apow * scale**tpow
            if abs(num-den)*500 > den:
                break
        else:
            fits.append((tpow, apow))
    require(fits == [(2, 3)], "XI", "Kepler-Relation")
    deviations = []
    for a, t, m, r, density in planets:
        require(density == round(Fraction(m*scale**3, r**3)), "XI", "Masse und Radius")
        deviations.append(t*t*scale/a**3-1)
    signatures = [previous["VI"]["core"], previous["VII"]["graphs"][-1]["counts"],
                  previous["VIII"]["degeneracy"], [r["units"] for r in previous["IX"]["history"]]]
    for i, (row, sig) in enumerate(zip(rows[9:], signatures), 6):
        require(row[0] == i and row[9:] == sig, "XI", "Falsche Rückverknüpfung")
        require(row[1:9] == [int(j == choices[0]) for j in range(1, 9)],
                "XI", "Falsche Zuordnung zur Bezugswelt")
    return dict(scale=scale, planets=planets, reference=choices[0], links=[6, 7, 8, 9],
                powers=fits[0], residuals=deviations,
                maximum_relative_error=max(map(abs, deviations)))


def signed_vector(row, scale):
    require(len(row) == 6, "XII", "Vektorlänge")
    result = []
    for i in range(0, 6, 2):
        a, b = row[i:i+2]
        require(a*b == 0 and a+b <= scale*1000, "XII", "Vorzeichen oder Wertebereich")
        result.append((a-b)/scale)
    return result


def normalized(delta):
    length = sqrt(sum(x*x for x in delta))
    require(length > 1e-8, "XII", "Zusammenfallende Punkte")
    return [x/length for x in delta]


def observation(row, scale):
    xyz = signed_vector(row[:6], scale)
    unit = signed_vector(row[6:12], scale)
    require(abs(sum(x*x for x in unit)-1) <= 3/scale, "XII", "Keine Einheitsrichtung")
    return xyz, normalized(unit)


def solve3(matrix, rhs):
    a = [list(row)+[r] for row, r in zip(matrix, rhs)]
    for j in range(3):
        pivot = max(range(j, 3), key=lambda k: abs(a[k][j]))
        require(abs(a[pivot][j]) > 1e-5, "XII", "Unbestimmte Raumlösung")
        a[j], a[pivot] = a[pivot], a[j]
        a[j] = [v/a[j][j] for v in a[j]]
        for k in range(3):
            if k != j:
                a[k] = [v-a[k][j]*p for v, p in zip(a[k], a[j])]
    return [row[3] for row in a]


def clock(row):
    ref, slope, measured = row[12:]
    require(min(ref, slope, measured) > 0 and measured > ref, "XII", "Uhr ohne positiven Gang")
    return ref, slope, measured


def fit_site(training, scale):
    """Vier Punkte und vier Sichtstrahlen. Keine Validierungsquelle als Eingabe."""
    matrix = [[0.0]*3 for _ in range(3)]
    rhs = [0.0]*3
    numerator = denominator = 0
    for row in training:
        point, u = observation(row, scale)
        ref, slope, measured = clock(row)
        numerator += slope*(measured-ref)*scale
        denominator += slope*slope
        for i in range(3):
            for j in range(3):
                proj = int(i == j)-u[i]*u[j]
                matrix[i][j] += proj
                rhs[i] += proj*point[j]
    return solve3(matrix, rhs), Fraction(numerator, denominator)


def check_sight(row, site, scale):
    point, beam = observation(row, scale)
    predicted = normalized([c-x for c, x in zip(point, site)])
    chord = sqrt(sum((x-y)**2 for x, y in zip(beam, predicted)))
    require(chord <= 25/scale, "XII", "Richtungswiderspruch")
    return predicted, chord


def address(rows, system):
    require(len(rows) == 7 and len(rows[0]) == 4 and all(len(r) == 15 for r in rows[1:6])
            and len(rows[6]) == 12, "XII", "Unvollständige Ortstafel")
    scale, freq, ticks_per_orbit, inner = rows[0]
    require(scale == system["scale"] and 10**12 <= freq <= 10**17 and ticks_per_orbit > 0
            and inner == round(Fraction(ticks_per_orbit*system["planets"][0][1], scale)),
            "XII", "Zeiteinheit und Bahnuhr")
    require(rows[1][:6] == [0]*6 and rows[2][:6] == [scale, 0, 0, 0, 0, 0]
            and rows[3][2] > 0 and rows[3][4:6] == [0, 0] and rows[4][4] > 0
            and rows[1][12] == freq, "XII", "Koordinatenbasis oder Periodennorm")
    require(len({tuple(r[:6]) for r in rows[1:6]}) == 5
            and len({r[12] for r in rows[1:6]}) == 5, "XII", "Doppelte Referenz")
    site, elapsed = fit_site(rows[1:5], scale)
    out = []
    for i, r in enumerate(rows[1:6], 1):
        ref, slope, measured = clock(r)
        predicted = ref+elapsed*slope/scale
        error = abs(predicted-measured)
        require(error <= 2, "XII", "Epochenwiderspruch")
        direction, chord = check_sight(r, site, scale)
        out.append(dict(id=i, reference_period=ref/freq, pdot=slope/(scale*freq),
                        predicted_period=float(predicted/freq), observed_period=measured/freq,
                        clock_error_ticks=float(error), predicted_direction=direction,
                        chord_error=chord))
    target, residual = check_sight(rows[6], site, scale)
    return dict(site=site, orbit_epochs=float(elapsed/ticks_per_orbit),
                elapsed_cycles=float(elapsed), fitted_ids=[1, 2, 3, 4],
                holdout_id=5, references=out, target=target, target_chord=residual)


def signum(rows, raw_blocks, gap, copies, agent, code):
    require(len(rows) == 8 and len(rows[0]) == 6, "XIII", "Abschlussstruktur")
    width, wave, a, b, q, rem = rows[0]
    require(width > wave > 0 and a > b > 0 and gcd(a, b) == 1 and (q, rem) == divmod(a, b)
            and abs(width*b-wave*a)*2 <= a+b, "XIII", "Aperturverhältnis")
    prefix = gap.join(raw_blocks[:3])
    moment = lambda s: sum(i for i, bit in enumerate(s, 1) if bit == "1")
    require(rows[1] == [3, copies, len(prefix), prefix.count("1"), moment(prefix)],
            "XIII", "Prüfbeispiel der Echovorlage")
    start = 1
    for i, section in enumerate(raw_blocks[:3], 1):
        end = start+len(section)-1
        require(rows[1+i] == [i, start, end, section.count("1"), moment(section)],
                "XIII", "Unvollständiger Rückbezug")
        start = end+1+len(gap)
    require(rows[5] == [r[0] for r in rows[2:5]]+[len(rows[1]), 1, code["triples"]],
            "XIII", "Antwortschablone")
    for n, row in zip((agent["withheld"], 2*agent["withheld"]), rows[6:]):
        pattern = "".join(map(str, agent["actions"][-n:]))
        require(row == [n, int(pattern, 2), pattern.count("1"), moment(pattern)],
                "XIII", "Fremdfeld-Beispiel")
    return dict(diameter_over_wavelength=a/b, reduced=[a, b], echo_bits=len(prefix),
                ranges=rows[2:5], echo_modules=rows[5][:3], bind_fields=rows[5][3],
                slot_min=rows[5][4], slot_max=rows[5][5], examples=rows[6:])


def final_stages(blocks, grammar, previous, body, gap, copies):
    def read(i, stage):
        rows = natural_rows(blocks[i], grammar, stage)
        previous["numeric_tables"].append(rows)
        return rows
    previous["X"] = cognition(read(9, "X"), previous["IX"])
    previous["XI"] = orbits(read(10, "XI"), previous)
    previous["XII"] = address(read(11, "XII"), previous["XI"])
    previous["XIII"] = signum(read(12, "XIII"), body.split(gap), gap, copies,
                              previous["X"], previous["VIII"])


def inspect(s, k, corrections, reverse, inverted):
    blocks, footer, body, pulses, gaps = parse_frame(s)
    ladder = basis(blocks[0])
    arithmetic_info, grammar = arithmetic(blocks[1], ladder, pulses)
    geo = geometry(blocks[2], ladder, grammar)
    measurement = mensur(blocks[3], geo, grammar)
    extra = {}
    if len(blocks) in (9, 13):
        extra = advanced(blocks[4:9], grammar)
        if len(blocks) == 13:
            final_stages(blocks, grammar, extra, body, "0"*gaps[3], k)
        extra["basis_first"] = numeric(blocks[0][0][0], *grammar[:2])
        extra["example_order"] = [[numeric(row[i], *grammar[:2]) for i in (0, 2)]
                                  for row in blocks[1][9:]]
    observed = [numeric(t, *grammar[:2]) for t in footer]
    count = moment = 0
    for index, bit in enumerate(body, 1):
        if bit == "1":
            count += 1
            moment += index
    require(observed == [len(blocks), k, len(body), count, moment],
            "integrity", "Prüfzeile widerspricht dem Rahmen")
    return {"accepted": True, "stage": "pass", "bits": len(s)*k,
            "I": dict(repeats=k, frame_bits=len(s), reversed=reverse,
                      inverted=inverted, corrected_indices=corrections,
                      pulse_lengths=pulses, pauses=gaps, ladder=ladder),
            "II": arithmetic_info, "III": geo, "IV": measurement, **extra,
            "integrity": dict(modules=len(blocks), repeats=k, body_bits=len(body),
                              ones=count, position_sum=moment)}


def decode(bits: str):
    if not bits or len(bits) > MAX_BITS or set(bits) - {"0", "1"}:
        return {"accepted": False, "stage": "input", "reason": "Ungültiges Bitfenster"}
    failure = Reject("copies", "Keine zulässige Wiederholung im Fehlerbudget")
    results = []
    for k, frame, changes in repetitions(bits):
        for rev, inv in product((False, True), repeat=2):
            s = frame[::-1] if rev else frame
            if inv:
                s = s.translate(SWAP)
            try:
                results.append(inspect(s, k, changes, rev, inv))
            except Reject as err:
                if STAGES.index(err.stage) > STAGES.index(failure.stage):
                    failure = err
    if len(results) == 1:
        return results[0]
    if results:
        failure = Reject("unique", "Mehr als eine vollständige Rekonstruktion")
    return {"accepted": False, "stage": failure.stage, "reason": str(failure)}


def from_bytes(blob: bytes, packed: bool = False):
    if packed:
        if len(blob)*8 > MAX_BITS:
            return decode("")
        return decode("".join(format(b, "08b") for b in blob))
    # Nur die Dateiabbildung kennt die beiden Textbytes. Die Logik sieht Bits.
    return decode(blob.decode("ascii", errors="replace"))


def rebuild(report):
    """Erzeugt die Originalprofile aus dem JSON-Befund, ohne eingelesene Rohbits oder Sender."""
    if not report.get("accepted"):
        raise ValueError("Für den vollständigen Rückbau wird ein gültiger Befund benötigt.")
    one, two, image, measure = [report[k] for k in ("I", "II", "III", "IV")]
    pauses = ["0"*n for n in one["pauses"]]
    widths = [two["pulse_for_0"], two["pulse_for_1"]]

    def word(digits):
        return pauses[0].join("1"*widths[int(x)] for x in digits)

    def number(n):
        binary = format(n, "b")
        return word(binary if two["order"] == "MSB" else binary[::-1])

    def numbers(row):
        return pauses[1].join(map(number, row))

    def operator(key):
        return pauses[0].join("1"*n for n in two[key])

    eq, op = operator("equality_pulses"), operator("addition_pulses")
    a = str(report.get("basis_first", 0))
    b = "0" if a == "1" else "1"
    first = [pauses[1].join(map(word, [a*i, b*i, (a+b)*i])) for i in one["ladder"]]
    second = [pauses[1].join([number(1)]*i+[eq, number(i)]) for i in two["tallies"]]
    for x, y in report.get("example_order", product(range(5), repeat=2)):
        second.append(pauses[1].join([number(x), op, number(y), eq, number(x+y)]))
    rows = image["grid"]
    if image["transpose"]:
        rows = list(map("".join, zip(*rows)))
    if image["flip_y"]:
        rows = rows[::-1]
    flat = "".join(s[::-1] if image["flip_x"] != (image["snake"] and i % 2 == 1) else s
                   for i, s in enumerate(rows))
    fourth = []
    fields = sorted(measure["fields_1_based"], key=measure["fields_1_based"].get)
    for rec in measure["levels"]:
        line = [number(rec[key]) for key in fields]+[number(rec["points"]), eq]
        line.extend([number(rec["area_square"]), op]*rec["whole"])
        fourth.append(pauses[1].join(line+[number(rec["remainder"])]))
    tables = [first, second, [word(flat)], fourth]
    tables.extend([numbers(row) for row in block] for block in report.get("numeric_tables", []))
    body = pauses[3].join(pauses[2].join(block) for block in tables)
    trailer = numbers([len(tables), one["repeats"], len(body), body.count("1"),
                       sum(i for i, bit in enumerate(body, 1) if bit == "1")])
    check = report["integrity"]
    if (len(body), body.count("1"), sum(i for i, v in enumerate(body, 1) if v == "1")) != (
            check["body_bits"], check["ones"], check["position_sum"]):
        raise ValueError("Keine eindeutige Serialisierung dieses Befundes")
    result = (body+pauses[2]+trailer+pauses[4])*one["repeats"]
    if one["reversed"]:
        result = result[::-1]
    return result.translate(SWAP) if one["inverted"] else result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--packed", action="store_true", help="Binäre Datei, MSB zuerst")
    parser.add_argument("--batch", action="store_true", help="Ein Bitfenster je Zeile, stdin")
    parser.add_argument("--grid", type=Path, help="Kanonisches Gitter als PBM speichern")
    parser.add_argument("--rebuild", type=Path, help="Rekonstruierten Stream ausgeben")
    args = parser.parse_args()
    if args.batch:
        if args.file or args.grid or args.packed or args.rebuild:
            parser.error("--batch arbeitet nur auf ungepacktem stdin")
        for line in sys.stdin.buffer:
            print(json.dumps(from_bytes(line.removesuffix(b"\n"))), flush=True)
        return
    if args.file:
        with args.file.open("rb") as f:
            data = f.read(MAX_BITS+1)
    else:
        data = sys.stdin.buffer.read(MAX_BITS+1)
    outcome = from_bytes(data, args.packed)
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    if not outcome["accepted"]:
        sys.exit(1)
    if args.rebuild:
        args.rebuild.write_bytes(rebuild(outcome).encode("ascii"))
    if args.grid:
        g = outcome["III"]
        header = f"P1\n{g['width']} {g['height']}\n"
        args.grid.write_text(header + "".join(" ".join(row)+"\n" for row in g["grid"]),
                             encoding="ascii")


if __name__ == "__main__":
    main()
