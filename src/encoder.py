"""ARECIBO XIII, CAECUS-XIII 1.0, Profile I–IV, I–IX und I–XIII. Sender für ein getaktetes binäres Signal."""
from __future__ import annotations

import argparse
import hashlib
from dataclasses import dataclass
from math import isqrt, radians, sin, cos, copysign, dist, sqrt
from itertools import chain, product
from fractions import Fraction
from random import Random
from pathlib import Path

# Ein Wort ist eine Folge von Ziffern. Eine Zeile ist eine Folge von Wörtern.
Row = list[str]
Block = list[Row]


@dataclass(frozen=True)
class Profile:
    width: int = 47
    height: int = 43
    radius: int = 20
    scales: int = 8
    repeats: int = 3
    zero: int = 1             # Impulsdauer für die Ziffer 0
    one: int = 2
    gap: int = 1              # Multiplikator der fünf Pausendauern
    little: bool = False
    equal: str = "01"
    plus: str = "010"
    transpose: bool = False
    flip_x: bool = False
    flip_y: bool = False
    snake: bool = False
    legacy: bool = False
    seed: int = 1705
    rev02: bool = False
    order_seed: int = 3005  # bytegenaue Standardfolge ohne Füllbits

    def numeral(self, n: int) -> str:
        value = format(n, "b")
        return value[::-1] if self.little else value

    def word(self, digits: str) -> str:
        return ("0" * self.gap).join("1" * (self.one if d == "1" else self.zero)
                                    for d in digits)

    def row(self, words: Row) -> str:
        return ("0" * (2 * self.gap)).join(map(self.word, words))

    def block(self, rows: Block) -> str:
        return ("0" * (3 * self.gap)).join(map(self.row, rows))


def small_prime(n: int) -> bool:
    return 11 <= n <= 251 and all(n % k for k in range(2, isqrt(n) + 1))


def check(p: Profile) -> None:
    if not (small_prime(p.width) and small_prime(p.height) and p.width != p.height):
        raise ValueError("Zwei verschiedene Rasterprimzahlen von 11 bis 251 erforderlich")
    if not (3 <= p.radius <= (min(p.width, p.height)-3)//2):
        raise ValueError("Freier Außenrand erforderlich")
    if not (3 <= p.scales <= 12 and p.radius << (p.scales-1) <= 65536):
        raise ValueError("Skalenbereich überschritten")
    if p.repeats not in (3, 5, 7, 9) or not 1 <= p.gap <= 4:
        raise ValueError("Kopien oder Pausen außerhalb des Profils")
    if not (1 <= p.zero <= 8 and 1 <= p.one <= 8 and p.zero != p.one):
        raise ValueError("Zwei verschiedene Impulsdauern erforderlich")
    if p.equal == p.plus or any(not (2 <= len(t) <= 16 and set(t) <= set("01")
                                      and t[-1 if p.little else 0] == "0")
                                for t in (p.equal, p.plus)):
        raise ValueError("Zwei verschiedene, nichtnumerische Operatoren erforderlich")


def basis() -> Block:
    return [["0"*n, "1"*n, "01"*n] for n in range(1, 5)]


def numbers(p: Profile) -> Block:
    b = p.numeral
    rows = [["1"]*i + [p.equal, b(i)] for i in range(9)]
    # Vollständige kleine Tabelle. Der Empfänger trennt Lernen und Vorhersage.
    for a in range(5):
        for c in range(5):
            rows.append([b(a), p.plus, b(c), p.equal, b(a+c)])
    return rows


def image(p: Profile) -> list[str]:
    w, h, r = p.width, p.height, p.radius
    rows = []
    for y in range(h):
        line = []
        for x in range(w):
            disk = (x-w//2)**2 + (y-h//2)**2 <= r*r
            top = y == 0 and (x < 1 or x >= w-2)
            bottom = y == h-1 and (x < 3 or x >= w-4)
            # Bei ungerader Bildhöhe kann eine Schlangenlinie beide
            # Randzeilen unverändert lassen. Eine Marke daneben prüft dies.
            witness = x == 0 and y == 1
            line.append("1" if disk or top or bottom or witness else "0")
        rows.append("".join(line))
    return rows


def serialize(rows: list[str], p: Profile) -> str:
    """Inverse der vom Empfänger getesteten Abbildung auf kanonische Achsen."""
    if p.transpose:
        rows = list(map("".join, zip(*rows)))
    if p.flip_y:
        rows = rows[::-1]
    return "".join(row[::-1] if p.flip_x ^ (p.snake and bool(i % 2)) else row
                   for i, row in enumerate(rows))


def measurements(p: Profile) -> Block:
    """Spaltenweise Zählung mit ganzzahliger Quadratwurzel. Keine Kreiszahl."""
    rows: Block = []
    b = p.numeral
    for level in range(p.scales):
        r = p.radius << level
        d = r*r
        inner_quadrant = sum(isqrt(d - x*x) for x in range(1, r+1))
        lower = 4*inner_quadrant
        points = lower + 4*r + 1
        upper = lower + 8*r + 4
        quotient, rest = divmod(points, d)
        row = [b(r), b(d), b(lower), b(upper), b(points), p.equal]
        rows.append(row + [b(d), p.plus]*quotient + [b(rest)])
    return rows


# V–IX sind Tabellen natürlicher Zahlen. Nur der Sender enthält Referenzdaten.
Table = list[list[int]]
CHARGES = (1, 6, 7, 8, 11, 12, 15, 16, 17, 19, 20, 26, 30)
CORE = (1, 6, 7, 8, 15, 16)


def period_row(upper: int, lower: int, a: int, b: int) -> list[int]:
    """Zwei Perioden in gemeinsamen Zähleinheiten, danach zwei Wiederholungen."""
    return [upper, lower, a, b, 2*b, 3*b]


def atomus() -> Table:
    """Lernwerte aus dem Einelektronenmodell, reale Linien separat. Quellen im Audit."""
    table = []
    for z in CHARGES:
        for u, l in ((3, 1), (4, 1), (3, 2)):
            ratio = Fraction(4*z*z*(u*u-l*l), 3*l*l*u*u)
            table.append([z, *period_row(u, l, ratio.numerator, ratio.denominator)])
    # NIST 1215.66824, 1025.7222, 972.5367 Å. Gemeinsamer Maßstab kürzt sich.
    for u, t in ((3, 102572220), (4, 97253670)):
        table.append([1, *period_row(u, 1, 121566824, t)])
    # Unbeschriftete, zuvor nicht als Trainingsübergang verwendete Linie.
    # ASTRO-H Cook Book, Tab. 1.1, 18.9671 Å.
    table.append(period_row(2, 1, 121566824, 1896710))
    return table


def compositions() -> Table:
    """Vier konstruierte Zähltabellen mit verschiedenen Bezugsmengen."""
    order = [12, 6, 30, 7, 17, 1, 16, 11, 26, 15, 19, 8, 20]
    # Erste sechs Spalten gemäß CORE. Rest in aufsteigender Ladungszahl.
    data = [
        [5900, 2000, 400, 1400, 110, 75, 30, 16, 19, 17, 20, 9, 4],
        [5550, 2200, 510, 1420, 105, 80, 31, 14, 24, 19, 28, 12, 7],
        [6050, 1850, 430, 1380, 100, 73, 28, 17, 18, 15, 22, 11, 6],
        [5700, 2070, 485, 1425, 107, 89, 34, 15, 21, 17, 20, 10, 7],
    ]
    reference = 10_000
    column_order = list(CORE)+sorted(set(CHARGES)-set(CORE))
    samples = []
    for multiplier, values in enumerate(data, 1):
        assert sum(values) == reference
        counts = dict(zip(column_order, values))
        row = [multiplier*counts[z] for z in order]
        moment = sum(z*z*count for z, count in zip(order, row))
        samples.append([sum(row), moment, *row])
    signed, means, spreads = [], [], []
    for j, z in enumerate(order):
        counts = [row[2+j] for row in samples]
        normalized = [n//i for i, n in enumerate(counts, 1)]
        signed.append(z*z*sum(counts))
        means.append(sum(normalized))  # gemeinsamer Nenner = Zahl der Proben
        spreads.append(max(normalized)-min(normalized))
    return [[reference, len(samples), len(CORE)], order, *samples, signed, means,
            spreads, [int(z in CORE) for z in order]]


def tree_word(nodes, edges):
    """Kanonische Beschreibung eines ungerichteten, gewichteten Baums."""
    def rooted(u, parent):
        branches = []
        for a, b, weight in edges:
            if u in (a, b):
                v = a+b-u
                if v != parent:
                    branches.append([weight, *rooted(v, u)])
        return [nodes[u-1], len(branches), *chain.from_iterable(sorted(branches))]
    return min(rooted(i, 0) for i in range(1, len(nodes)+1))


def molecule_graphs() -> Table:
    graphs = [([z, z], [(1, 2, order)]) for order, z in enumerate((1, 8, 7), 1)]
    graphs.append(([6, 1, 1, 1, 1], [(1, i, 1) for i in range(2, 6)]))
    nodes = [6, 6, 8, 1, 1, 1, 1, 1, 1]
    # Zwei verschiedene Bäume gleicher Bilanz. Die IDs sind lokal.
    for pairs in ([(1, 2), (2, 3), (1, 4), (1, 5), (1, 6), (2, 7), (2, 8), (3, 9)],
                  [(1, 3), (2, 3), (1, 4), (1, 5), (1, 6), (2, 7), (2, 8), (2, 9)]):
        graphs.append((nodes, [(a, b, 1) for a, b in pairs]))
    table = [[i]+[1]*i for i in range(1, 4)]
    for vertices, edges in graphs:
        table.extend([vertices, list(chain.from_iterable(edges)),
                      [vertices.count(z) for z in CORE], tree_word(vertices, edges)])
    return table


def codex(seed: int) -> Table:
    """Abstraktes Alphabet über den Graphnummern aus VII. Keine Natursequenzen."""
    rng = Random(seed)
    alphabet = range(1, 5)
    keys = list(product(alphabet, repeat=3))
    values = [1+i % 6 for i in range(len(keys))]
    rng.shuffle(values)
    rule = dict(zip(keys, values))
    teach = [[5, *key, 6, rule[key]] for key in keys]
    # Neue Kombinationen bekannter Tripel. Keine Auswahl nach Decoderergebnissen.
    test = []
    for size in (8, 9, 10, 11, 12, 13, 14, 15):
        seq = rng.sample(keys, size)
        test.append([5, *chain.from_iterable(seq), 6, *(rule[t] for t in seq)])
    return teach+test


def vita(lesson: Table, mode="active") -> Table:
    """Diskretes Lehrmodell mit einem geschlossenen Rand und gezählten Marken."""
    template = lesson[64][-8:]
    unit = len(template)
    edges = [i for a in range(1, unit+1) for i in (a, a % unit+1)]
    rows = [edges]
    previous = unit
    for t in range(7):
        generation, phase = divmod(t, 3)
        count = 2**generation
        mass = unit*(1 if phase == 0 else 2)
        copies = 1+int(phase == 2)
        if mode in ("static", "passive"):
            count, copies = 1, 1
            mass = unit if mode == "static" else unit*(1+t)
        stock = count*mass
        outgoing = 0 if not t else t+2
        incoming = stock-previous+outgoing
        rows.append([t, count, stock, incoming, outgoing])
        for identity in range(count, 2*count):
            source = 0 if t == 0 else (identity//2 if phase == 0 and count > 1 else identity)
            rows.append([identity, source, mass, copies, *(template*copies)])
        previous = stock
    return rows


def lessons(p: Profile) -> list[Table]:
    code = codex(p.seed)
    return [atomus(), compositions(), molecule_graphs(), code, vita(code)]


def to_words(tables, p):
    return [[[p.numeral(n) for n in row] for row in table] for table in tables]


# X–XIII. Geometrie, Katalog und Uhr werden nur auf der Senderseite aufgebaut.
# JPL, Kepler-Elemente Tabelle 1 und Planetary Physical Parameters.
# a [au], T [y], m [10^24 kg], mittlerer Radius [km]. Siehe QUELLEN.md.
BODIES = (
    (".38709927", ".2408467", ".330103", "2439.4"),
    (".72333566", ".61519726", "4.86731", "6051.8"),
    ("1.00000261", "1.0000174", "5.97217", "6371.0084"),
    ("1.52371034", "1.8808476", ".641691", "3389.50"),
    ("5.20288700", "11.862615", "1898.125", "69911"),
    ("9.53667594", "29.447498", "568.317", "58232"),
    ("19.18916464", "84.016846", "86.8099", "25362"),
    ("30.06992276", "164.79132", "102.4092", "24622"),
)

# Jodrell Bank Live!, historische Werte. RAJ, DECJ, d (kpc), P (s), Pdot, Pepoch (MJD).
SOURCES = (
    ((9,53,9.31552), (7,55,35.6032), .12, ".25306506819", "2.29150e-16", 41500),
    ((11,36,3.29579), (15,51,.6905), .27, "1.18791153608", "3.732730e-15", 41664),
    ((16,45,2.04479), (-3,17,58.3529), 2.90, ".38768879135", "1.7810e-15", 40622),
    ((19,32,13.89951), (10,59,31.9939), .17, ".226517820862", "1.156610e-15", 48381),
    ((21,13,24.29490), (46,44,8.6819), 5.00, "1.014684902209", "7.115e-16", 48382),
)
LANDMARK = ((16,41,41.63), (36,27,40.71), 7.60)  # NASA/Hubble, Richtung des Bildfeldes


def mens(previous, order_seed):
    identities = [row[0] for row in previous[-4:]]
    rng = Random(order_seed)
    counts = {x: [0, 0] for x in identities}
    table = []
    for step in range(10):
        rng.shuffle(identities)
        for x in identities:
            neg, pos = counts[x]
            prediction = int(pos > neg)
            result = (x % 2) ^ int(step >= 3)
            table.append([x, neg, pos, prediction, 1-prediction, result])
            counts[x][result] += 1
    return table


def terra(tables):
    q = 10**6
    planets = [[q]]
    for body in BODIES:
        a, t, mass, radius = [round(q*Fraction(n)/Fraction(base))
                              for n, base in zip(body, BODIES[2])]
        density = round(Fraction(mass*q**3, radius**3))
        planets.append([a, t, mass, radius, density])
    # Vier unabhängige Rückbezüge auf die im vorigen Profil erlernten Tabellen.
    composition, graphs, code, life = tables[1:5]
    core = sorted(z for z, on in zip(composition[1], composition[-1]) if on)
    outputs = [r[-1] for r in code[:64]]
    links = (core, graphs[21], [outputs.count(k) for k in sorted(set(outputs))],
             [r[1] for r in life[1:] if len(r) == 5])
    for key, values in enumerate(links, 6):
        planets.append([key, 0, 0, 1, 0, 0, 0, 0, 0, *values])
    return planets


def sky(ra, dec):
    alpha = radians(15*(ra[0]+ra[1]/60+ra[2]/3600))
    delta = radians(copysign(abs(dec[0])+dec[1]/60+dec[2]/3600, dec[0]))
    return (cos(alpha)*cos(delta), sin(alpha)*cos(delta), sin(delta))


def dot(v, w):
    return sum(a*b for a, b in zip(v, w))


def difference(a, b):
    return [x-y for x, y in zip(a, b)]


def scaled(v, factor):
    return [x*factor for x in v]


def coordinate_frame():
    xyz = [scaled(sky(ra, dec), d) for ra, dec, d, *_ in SOURCES]
    origin = xyz[0]
    baseline = dist(origin, xyz[1])
    i = scaled(difference(xyz[1], origin), 1/baseline)
    delta = difference(xyz[2], origin)
    y = difference(delta, scaled(i, dot(delta, i)))
    j = scaled(y, 1/sqrt(dot(y, y)))
    k = [i[1]*j[2]-i[2]*j[1], i[2]*j[0]-i[0]*j[2], i[0]*j[1]-i[1]*j[0]]
    if dot(k, difference(xyz[3], origin)) < 0:
        k = scaled(k, -1)
    return origin, baseline, (i, j, k)


def projected(v, axes):
    return [dot(v, u) for u in axes]


def true_site():
    origin, length, axes = coordinate_frame()
    return projected(scaled(origin, -1/length), axes)


def locus(elapsed=Fraction(21, 4), site=None):
    """Normierte Positionen und simulierte Sichtungen. Keine absoluten Namen."""
    origin, baseline, axes = coordinate_frame()
    if site is None:
        site = true_site()
    space, clock = 10**6, 10**15
    def pairs(v):
        raw = [round(x*space) for x in v]
        return [s for x in raw for s in (max(x, 0), max(-x, 0))]

    def spatial(ra, dec, d):
        point = scaled(difference(scaled(sky(ra, dec), d), origin), 1/baseline)
        mark = projected(point, axes)
        delta = difference(mark, site)
        vector = scaled(delta, 1/sqrt(dot(delta, delta)))
        return [*pairs(mark), *pairs(vector)]

    def at_origin(p, derivative, epoch):
        return Fraction(p)+Fraction(derivative)*(50000-epoch)*86400

    unit = at_origin(*SOURCES[0][3:])
    cycles = round(Fraction(BODIES[2][1])*31557600/unit)
    inner_period = round(space*Fraction(BODIES[0][1])/Fraction(BODIES[2][1]))
    rows = [[space, clock, cycles, round(Fraction(inner_period*cycles, space))]]
    for ra, dec, distance, p, derivative, epoch in SOURCES:
        ref = round(clock*at_origin(p, derivative, epoch)/unit)
        slope = int(Fraction(derivative)*space*clock)
        # Exakt rationale Fortschreibung von quantisierten Modellwerten.
        seen = ref+round(Fraction(slope, space)*cycles*elapsed)
        rows.append([*spatial(ra, dec, distance), ref, slope, seen])
    rows.append(spatial(*LANDMARK))
    return rows


def summary_fields(body, count, repeats):
    return [count, repeats, len(body), body.count("1"),
            sum(i for i, bit in enumerate(body, 1) if bit == "1")]


def signum(p, basic, cognition):
    # Die Längen sind auf den mittleren Radius der Bezugswelt normiert.
    radius = Fraction(BODIES[2][3])*1000
    wavelength = Fraction(299792458, 2380000000)
    diameter = Fraction(305)
    ratio = diameter/wavelength
    n, d = ratio.numerator, ratio.denominator
    header = [round(diameter*10**12/radius), round(wavelength*10**12/radius),
              n, d, n//d, n%d]
    sections = [p.block(block) for block in basic[:3]]
    gap = "0"*(4*p.gap)
    prefix = gap.join(sections)
    rows = [header, summary_fields(prefix, len(sections), p.repeats)]
    start = 1
    for i, data in enumerate(sections, 1):
        _, _, size, weight, moment = summary_fields(data, i, p.repeats)
        rows.append([i, start, start+size-1, weight, moment])
        start += size+len(gap)
    # Echo, Anzahl Rückverweise, kürzeste und längste zulässige Nachricht.
    rows.append([1, 2, 3, 5, 1, 64])
    for width in (8, 16):
        digits = "".join(str(row[3]) for row in cognition[-width:])
        rows.append([width, int(digits, 2), digits.count("1"),
                     sum(i for i, bit in enumerate(digits, 1) if bit == "1")])
    return rows


def final_lessons(p, basic, previous):
    agent = mens(previous[-1], p.order_seed)
    return [agent, terra(previous), locus(), signum(p, basic, agent)]


def modules(p: Profile) -> list[Block]:
    check(p)
    basic = [basis(), numbers(p), [[serialize(image(p), p)]], measurements(p)]
    if p.legacy:
        return basic
    numeric = lessons(p)
    if not p.rev02:
        numeric += final_lessons(p, basic, numeric)
    return basic+to_words(numeric, p)


def seal(blocks: list[Block], p: Profile) -> str:
    """Kapselung ist für den Bau semantisch falscher Testfälle separat nutzbar."""
    body = ("0" * (4*p.gap)).join(map(p.block, blocks))
    moment = sum(i for i, ch in enumerate(body, 1) if ch == "1")
    fields = [len(blocks), p.repeats, len(body), body.count("1"), moment]
    trailer = p.row(list(map(p.numeral, fields)))
    frame = body + "0"*(3*p.gap) + trailer + "0"*(5*p.gap)
    return frame * p.repeats


def encode(p: Profile = Profile()) -> str:
    result = seal(modules(p), p)
    if len(result) > 2_000_000:
        raise ValueError("Profil überschreitet das Empfangslimit")
    return result


def write_outputs(folder: Path, p: Profile = Profile()) -> str:
    """Ungepackte Datei wie im Buch. Keine Zeilenschaltung, keine Füllbits."""
    folder.mkdir(exist_ok=True, parents=True)
    s = encode(p)
    data = s.encode("ascii")
    outputs = {"signal.bits": data}
    if len(s) % 8 == 0:
        outputs["signal.bin"] = int(s, 2).to_bytes(len(s)//8, "big")
    for name, blob in outputs.items():
        (folder/name).write_bytes(blob)
    manifest = "".join(f"{hashlib.sha256(blob).hexdigest()}  {name}\n"
                       for name, blob in outputs.items())
    (folder/"SHA256SUMS").write_text(manifest, encoding="utf-8")
    print(f"{len(s)} Bit, {s.count('1')} Einsen, {p.repeats} Kopien")
    print(manifest, end="")
    return s


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", nargs="?", type=Path, default=Path("out"))
    version = cli.add_mutually_exclusive_group()
    version.add_argument("--rev02", action="store_true", help="REV. 02 bitgenau erzeugen")
    version.add_argument("--legacy", action="store_true", help="REV. 01 bitgenau erzeugen")
    args = cli.parse_args()
    write_outputs(args.folder, Profile(legacy=args.legacy, rev02=args.rev02))
