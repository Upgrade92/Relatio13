"""Regression, Gegenproben und Auswertung des eingefrorenen Laufs."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import unittest
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import decoder as rx
import encoder as tx

ROOT = Path(__file__).resolve().parent
P = tx.Profile(legacy=True)
S = tx.encode(P)
FRAME = S[:len(S)//P.repeats]


def flip(s, k):
    return s[:k]+("1" if s[k] == "0" else "0")+s[k+1:]


class ProtocolTests(unittest.TestCase):
    def accept(self, s):
        outcome = rx.decode(s)
        self.assertTrue(outcome["accepted"], outcome.get("reason"))
        return outcome

    def reject(self, s, stage=None):
        outcome = rx.decode(s)
        self.assertFalse(outcome["accepted"])
        if stage:
            self.assertEqual(outcome["stage"], stage)
        return outcome

    def test_exact_reconstruction(self):
        ans = self.accept(S)
        self.assertEqual(ans["III"]["grid"], tx.image(P))
        self.assertEqual(ans["III"]["tested"], 32)
        self.assertEqual(ans["III"]["circle_only"], 16)
        self.assertEqual(ans["III"]["with_anchors"], 1)
        self.assertEqual(len(ans["II"]["fit"]), 16)
        self.assertEqual(len(ans["II"]["held_out"]), 9)
        self.assertEqual(ans["IV"]["levels"][0]["ratio"], "1257/400")
        self.assertEqual(ans["IV"]["bounds_exact"], ["160769/51200", "5149729/1638400"])

    def test_all_64_scan_and_channel_transforms(self):
        for t, fx, fy, snake, rev, inv in itertools.product((False, True), repeat=6):
            p = replace(P, transpose=t, flip_x=fx, flip_y=fy, snake=snake)
            src = tx.encode(p)
            if rev:
                src = src[::-1]
            if inv:
                src = src.translate(rx.SWAP)
            ans = self.accept(src)
            self.assertEqual(ans["III"]["grid"], tx.image(P))
            self.assertEqual([ans["I"][k] for k in ("reversed", "inverted")], [rev, inv])
            self.assertEqual([ans["III"][k] for k in ("transpose", "flip_x", "flip_y", "snake")],
                             [t, fx, fy, snake])

    def test_generalization(self):
        shapes = [(31, 37, 12), (73, 23, 9), (17, 13, 4), (53, 61, 24)]
        for idx, (w, h, r) in enumerate(shapes):
            for little in (False, True):
                p = tx.Profile(legacy=True, width=w, height=h, radius=r, repeats=3+2*idx, gap=1+idx,
                               zero=5, one=2, scales=3+idx, little=little,
                               equal="110" if little else "001", plus="00",
                               snake=True, transpose=True)
                ans = self.accept(tx.encode(p))
                self.assertEqual(ans["III"]["grid"], tx.image(p))
                self.assertEqual(ans["I"]["repeats"], p.repeats)
                self.assertEqual(ans["II"]["order"], "LSB" if little else "MSB")
                self.assertEqual(ans["II"]["pulse_for_1"], p.one)
                self.assertEqual(ans["II"]["addition_pulses"], [5, 5])

    def test_permuted_columns(self):
        for perm in itertools.permutations(range(4)):
            modules = tx.modules(P)
            for row in modules[3]:
                row[:4] = [row[k] for k in perm]
            found = self.accept(tx.seal(modules, P))["IV"]["fields_1_based"]
            self.assertEqual(list(found.values()), [perm.index(i)+1 for i in range(4)])

    def test_old_ambiguity_and_missing_anchor(self):
        original = tx.image(P)
        original[1] = "0"+original[1][1:]
        # Beleg der Kollision im alten Entwurf. Die beiden Abtastungen
        # erzeugten denselben Vektor, selbst bei unveränderten Eckmarken.
        self.assertEqual(tx.serialize(original, P), tx.serialize(original, replace(P, snake=True)))
        self.assertNotEqual(tx.serialize(tx.image(P), P),
                            tx.serialize(tx.image(P), replace(P, snake=True)))
        blocks = tx.modules(P)
        blocks[2] = [["".join(original)]]
        msg = self.reject(tx.seal(blocks, P), "III")
        self.assertIn("Kreis 16, mit Eckmarken 0", msg["reason"])
        original[0] = original[-1] = "0"*P.width
        blocks[2] = [["".join(original)]]
        self.reject(tx.seal(blocks, P), "III")

    def test_no_dictionary_or_hash_matching(self):
        blocks = tx.modules(P)
        rng = random.Random(147)
        teach = blocks[1][9:]
        rng.shuffle(teach)
        blocks[1][9:] = teach
        other = tx.seal(blocks, P)
        self.assertNotEqual(other, S)
        self.assertEqual(self.accept(other)["II"]["operation"], "sum")

    def test_wrong_semantics_with_recomputed_trailer(self):
        for j, stage in enumerate(("I", "II", "III", "IV")):
            blocks = tx.modules(P)
            if j == 0:
                blocks[0][1][2] = "0011"
            elif j == 1:
                blocks[1][-1][-1] = P.numeral(7)
            elif j == 2:
                blocks[2][0][0] = flip(blocks[2][0][0], P.width*P.height//2)
            else:
                blocks[3][-1][-1] = P.numeral(1)
            self.reject(tx.seal(blocks, P), stage)

    def test_missing_extra_or_corrupt_boundaries(self):
        self.reject(S[:-1])
        self.reject(S+"0")
        self.reject("1"+S)
        self.reject(FRAME*2)
        self.reject(FRAME*5, "integrity")
        self.reject(FRAME.replace("0000", "000", 1)*3, "framing")
        self.reject((FRAME[:-5]+"0000")*3, "framing")
        self.reject(FRAME[7:]*3)

    def test_fec_exhaustive_front_end(self):
        # Prüft jede Position und schließt zusätzliche Kopienkandidaten aus.
        # Der zurückgegebene Rahmen ist bitgleich, alle späteren Schritte
        # sind deterministisch und werden in den übrigen Tests geprüft.
        for i in range(len(S)):
            if list(rx.repetitions(flip(S, i))) != [(3, FRAME, [i])]:
                self.fail(f"Korrektur fehlgeschlagen an Position {i}")

    def test_fec_end_to_end(self):
        for i in [*range(0, len(S), 257), len(FRAME)-1, len(FRAME), len(S)-1]:
            ans = self.accept(flip(S, i))
            self.assertEqual(ans["I"]["corrected_indices"], [i])
            self.assertEqual(ans["III"]["grid"], tx.image(P))
        self.reject(flip(flip(S, 19), 123), "copies")
        self.reject(flip(flip(S, 71), 71+len(FRAME)))

    def test_invalid_input(self):
        for data in ("", "1\n", S+" ", "2", "0"*501, "0"*(rx.MAX_BITS+1)):
            self.reject(data)
        self.assertFalse(rx.from_bytes(b"\xff")["accepted"])
        self.assertFalse(rx.from_bytes(b"", packed=True)["accepted"])

    def test_counting_by_explicit_cells(self):
        for r in range(3, 32):
            d, inner, outer, n = rx.lattice(r)
            cells = [(x, y) for x in range(-r-1, r+1) for y in range(-r-1, r+1)]
            corners = [[(x+i)**2+(y+j)**2 for i, j in itertools.product(range(2), repeat=2)]
                       for x, y in cells]
            self.assertEqual(n, sum(x*x+y*y <= d for x, y in cells))
            self.assertEqual(inner, sum(max(c) <= d for c in corners))
            self.assertEqual(outer, sum(min(c) <= d for c in corners))
            self.assertLess(Fraction(inner, d), Fraction(n, d))
            self.assertLess(Fraction(n, d), Fraction(outer, d))


    def test_original_streams(self):
        old = ROOT/"legacy"/"rev01"
        for line in (old/"SHA256SUMS").read_text().splitlines():
            signature, name = line.split()
            self.assertEqual(hashlib.sha256((old/name).read_bytes()).hexdigest(), signature)
        self.assertEqual((old/"signal.bits").read_bytes(), S.encode("ascii"))
        self.assertEqual((old/"signal.bin").read_bytes(), int(S, 2).to_bytes(len(S)//8, "big"))
        old_result = json.loads((old/"decoded.json").read_text())
        self.assertEqual(json.loads(json.dumps(rx.decode(S))), old_result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
