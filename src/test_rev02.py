"""Regressionen für V–IX, positive Varianten und Grenzfälle."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import unittest
from pathlib import Path

import decoder as rx
import encoder as tx
import spectral_check

ROOT = Path(__file__).resolve().parent
RUN = ROOT/"legacy"/"rev02"
P = tx.Profile(rev02=True)
S = tx.encode(P)


def make(tables):
    return tx.seal(tx.modules(P)[:4]+tx.to_words(tables, P), P)


class NewProfile(unittest.TestCase):
    def accept(self, wire):
        data = rx.decode(wire)
        self.assertTrue(data["accepted"], data)
        self.assertEqual(rx.rebuild(json.loads(json.dumps(data))), wire)
        return data

    def reject(self, tables, stage):
        wire = make(tables)
        decision = rx.decode(wire)
        self.assertFalse(decision["accepted"])
        self.assertEqual(decision["stage"], stage)
        return decision["reason"]

    def test_wire_and_legacy_prefix(self):
        old = (ROOT/"legacy"/"rev01"/"signal.bits").read_text()
        self.assertEqual(old[:9470], S[:9470])
        self.assertEqual((RUN/"reconstructed.bits").read_text(), S)
        self.assertEqual(len(S), 74880)
        data = self.accept(S)
        self.assertEqual(data["I"]["pauses"], [1, 2, 3, 4, 5])
        self.assertEqual(data["I"]["repeats"], 3)
        self.assertEqual(data["numeric_tables"], tx.lessons(P))
        self.assertEqual(rx.from_bytes((RUN/"signal.bin").read_bytes(), True), data)
        self.assertEqual(data["integrity"]["position_sum"], 166643060)
        for line in (RUN/"SHA256SUMS").read_text().splitlines():
            sha, name = line.split()
            self.assertEqual(hashlib.sha256((RUN/name).read_bytes()).hexdigest(), sha)

    def test_mirrors_and_nonstandard_pulses(self):
        for p in (P, tx.Profile(rev02=True, zero=4, one=2, gap=2, little=True, equal="10",
                                transpose=True, flip_y=True, snake=True)):
            bits = tx.encode(p)
            for rev, inv in itertools.product((False, True), repeat=2):
                v = bits[::-1] if rev else bits
                self.accept(v.translate(rx.SWAP) if inv else v)

    def test_fresh_valid_codes(self):
        for seed in range(810, 818):
            v = self.accept(tx.encode(tx.Profile(seed=seed, rev02=True)))
            self.assertEqual(v["VIII"]["triples"], 64)

    def test_positive_row_reordering(self):
        tables = tx.lessons(P)
        rng = random.Random(50)
        for table, count in ((tables[0],39), (tables[3],64)):
            table[:count] = rng.sample(table[:count], count)
        tables[1][2:6] = rng.sample(tables[1][2:6], 4)
        self.accept(make(tables))

    def test_unlabeled_prediction(self):
        data = self.accept(S)["V"]
        self.assertEqual(data["powers"], [2, 2])
        self.assertEqual(data["predicted_z"], 8)
        self.assertNotIn(data["holdout"], [list(pair) for pair in data["lines"]])
        self.assertEqual(len(tx.atomus()[-1]), 6)
        results = spectral_check.compare()
        self.assertEqual([x["predicted"] for x in results], [8, 11, 12, 16, None, None])
        self.assertEqual([x["stage"] for x in results[-2:]], ["V", "V"])

    def test_spectrum_period_and_domain(self):
        tables = tx.lessons(P)
        tables[0][0][-1] += 1
        self.assertEqual(self.reject(tables, "V"), "Periodenfolge")
        for i in (0,1,2,3):
            tables = tx.lessons(P)
            tables[0][-1][i] = 0
            self.reject(tables, "V")

    def test_composition_and_spread(self):
        result = self.accept(S)["VI"]
        self.assertEqual(result["subsets"], 1716)
        self.assertEqual(result["core"], [1, 6, 7, 8, 15, 16])
        for row in (2, 6, 7, 8):
            t = tx.lessons(P)
            t[1][row][0] += 1
            self.reject(t, "VI")

    def test_graph_renumbering(self):
        tables = tx.lessons(P)
        graph = tables[2]
        order = [3, 6, 2, 8, 1, 5, 7, 4, 9]
        graph[19] = [graph[19][i-1] for i in order]
        graph[20] = [order.index(v)+1 if i % 3 != 2 else v for i, v in enumerate(graph[20])]
        self.accept(make(tables))

    def test_graph_replacement(self):
        tables = tx.lessons(P)
        tables[2][20] = tables[2][24].copy()
        self.assertIn("Nachbarschaft", self.reject(tables, "VII"))
        tables[2][22] = tables[2][26].copy()
        self.assertIn("Isomeriepaar", self.reject(tables, "VII"))
        for j in (0, 1, 2):
            t = tx.lessons(P)
            t[2][20][j] = 0
            self.reject(t, "VII")

    def test_one_shift_or_reversal_on_each_sequence(self):
        for idx in range(64,72):
            for op in (1, 2, -1):
                tables = tx.lessons(P)
                row = tables[3][idx]
                boundary = row.index(6)
                seq = row[1:boundary]
                row[1:boundary] = seq[op:]+seq[:op] if op != -1 else seq[::-1]
                self.reject(tables, "VIII")

    def test_ambiguous_code_or_reversed_markers(self):
        tables = tx.lessons(P)
        result = tables[3][0][-1]
        tables[3][-1] = [5]+[1]*24+[6]+[result]*8
        self.assertIn("Leseraster", self.reject(tables, "VIII"))
        t = tx.lessons(P)
        t[3][-1][0] = 6
        self.reject(t, "VIII")

    def test_full_lineage_and_conservation(self):
        v = self.accept(S)["IX"]
        self.assertEqual([u["copies"] for u in v["history"]], [1, 1, 2, 2, 2, 4, 4])
        stock = 8
        for obs in v["history"]:
            self.assertEqual(stock+obs["incoming"], obs["stock"]+obs["outgoing"])
            stock = obs["stock"]
        for row, col in ((0, -1), (-1, 1), (-1, -1), (1, 2)):
            tables = tx.lessons(P)
            tables[4][row][col] += 1
            self.reject(tables, "IX")

    def test_lineage_labels_can_change_but_must_be_unique(self):
        tables = tx.lessons(P)
        # 7 -> 8 ist eine zulässige Umbenennung. Eine doppelte ID ist es nicht.
        tables[4][-1][0] = 8
        self.accept(make(tables))
        tables[4][-1][0] = tables[4][-2][0]
        self.reject(tables, "IX")

    def test_passive_states_pass_balance_only(self):
        for mode in ("static", "passive"):
            tables = tx.lessons(P)
            tables[-1] = tx.vita(tables[3], mode)
            self.assertEqual(self.reject(tables, "IX"), "Wachstums- oder Kopierphase")

    def test_channel_outside_guarantee(self):
        frame = S[:len(S)//3]
        for bits in (S[:-1], S+"1", frame*2, frame*5, "1"+S,
                     frame.replace("0000","000",1)*3, (frame[:-5]+"0000")*3):
            self.assertFalse(rx.decode(bits)["accepted"])
        # Gleiches Framing, nur der Moment in der Prüfzeile falsch.
        body, last = frame[:-5].rsplit("000", 1)
        footer = last.split("00")
        footer[-1] = P.word(P.numeral(166643061))
        r = rx.decode((body+"000"+"00".join(footer)+"00000")*3)
        self.assertEqual(r["stage"], "integrity")

if __name__ == "__main__":
    unittest.main(verbosity=2)
