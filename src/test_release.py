"""Tests für die drei Revisionen, die Abschlussmodule und den lokalen Antwortkanal."""
import csv
import hashlib
import itertools
import json
import math
import unittest
import zipfile
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import decoder as rx
import encoder as tx
import experiment as lab
import reply

ROOT = Path(__file__).resolve().parent
RUN = ROOT/"run"
P = tx.Profile()
S = tx.encode()
BLOCKS = tx.modules(P)
RESULT = rx.decode(S)


def flip(s, i):
    return s[:i]+str(1-int(s[i]))+s[i+1:]


def final_tables():
    return tx.final_lessons(P, BLOCKS, tx.lessons(P))


def serialize(tables):
    return tx.seal(BLOCKS[:9]+tx.to_words(tables, P), P)


class Release(unittest.TestCase):
    def accept(self, s):
        result = rx.decode(s)
        self.assertTrue(result["accepted"], result.get("reason"))
        self.assertEqual(rx.rebuild(json.loads(json.dumps(result))), s)
        return result

    def reject(self, tables, stage):
        bits = serialize(tables)
        lab.verify_envelope(bits)
        ans = rx.decode(bits)
        self.assertFalse(ans["accepted"])
        self.assertEqual(ans["stage"], stage)
        return ans["reason"]

    def test_all_three_profiles(self):
        for profile, directory, n in [(replace(P, legacy=True), ROOT/"legacy"/"rev01", 28872),
                                      (replace(P, rev02=True), ROOT/"legacy"/"rev02", 74880),
                                      (P, RUN, 100296)]:
            s = tx.encode(profile)
            self.assertEqual(s, (directory/"signal.bits").read_text())
            self.assertEqual(len(s), n)
            self.assertEqual(self.accept(s), rx.from_bytes((directory/"signal.bin").read_bytes(), True))
            self.assertEqual(json.loads(json.dumps(rx.decode(s))),
                             json.loads((directory/"decoded.json").read_text()))
            for line in (directory/"SHA256SUMS").read_text().splitlines():
                sha, name = line.split()
                self.assertEqual(lab.sha((directory/name).read_bytes()), sha)
        old = (ROOT/"legacy"/"rev02"/"signal.bits").read_text()
        for i in range(3):
            self.assertEqual(S[33432*i:33432*i+24787], old[24960*i:24960*i+24787])

    def test_scan_order_and_polarity(self):
        for profile in (P, replace(P, gap=2, zero=3, one=1, equal="10", little=True,
                                  flip_y=True, snake=True, transpose=True, seed=814)):
            bits = tx.encode(profile)
            for rev, inv in itertools.product((False, True), repeat=2):
                v = bits[::-1] if rev else bits
                self.accept(v.translate(rx.SWAP) if inv else v)

    def test_memory_and_true_holdout(self):
        agent = RESULT["X"]
        self.assertEqual(agent["best_reflex_disagreements"], 8)
        self.assertEqual(agent["forecast"], [r[-1] for r in final_tables()[0][-8:]])
        for i in range(32, 40):
            tables = final_tables()
            row = tables[0][i]
            row[3], row[4] = row[4], row[3]
            self.assertEqual(self.reject(tables, "X"), "Falsche Folgevorhersage")

    def test_every_static_rule(self):
        for values in itertools.product(range(2), repeat=4):
            tables = final_tables()
            for row in tables[0]:
                pred = values[row[0]-4]
                row[3:5] = [pred, 1-pred]
            self.assertIn("Reflex", self.reject(tables, "X"))

    def test_kepler_mass_and_associations(self):
        for j in (1, 2, 3, 4):
            t = final_tables()
            t[1][2][j] *= 2
            self.reject(t, "XI")
        for idx in range(9, 13):
            t = final_tables()
            t[1][idx][3], t[1][idx][4] = 0, 1
            self.reject(t, "XI")
            t = final_tables()
            t[1][idx][-1] += 1
            self.reject(t, "XI")
        self.assertLess(RESULT["XI"]["maximum_relative_error"], .002)

    def test_site_epochs_and_new_positive_examples(self):
        for time, location in [(Fraction(1,2), [-.4, .25, -.1]),
                               (Fraction(3), [.25, -.65, .05]),
                               (Fraction(29,4), [-.8, .25, .6])]:
            tables = final_tables()
            tables[2] = tx.locus(time, location)
            info = self.accept(serialize(tables))["XII"]
            self.assertLess(math.dist(info["site"], location), 1e-5)
            self.assertAlmostEqual(info["orbit_epochs"], float(time), places=6)

    def test_rotating_holdout_and_degeneracy(self):
        rows = tx.locus()
        for withheld in range(1, 6):
            training = [r for i, r in enumerate(rows[1:6], 1) if i != withheld]
            loc, age = rx.fit_site(training, rows[0][0])
            self.assertLess(math.dist(loc, tx.true_site()), 1e-5)
            self.assertLess(abs(float(age/rows[0][2])-5.25), 1e-6)
            rx.check_sight(rows[withheld], loc, rows[0][0])
            r = rows[withheld]
            self.assertLessEqual(abs(r[12]+age*r[13]/rows[0][0]-r[14]), 2)
        with self.assertRaises(rx.Reject):
            rx.fit_site([rows[1]]*4, rows[0][0])

    def test_all_directions_times_and_holdout(self):
        for i in range(1, 7):
            t = final_tables()
            row = t[2][i]
            row[6], row[7] = row[7], row[6]
            self.assertEqual(self.reject(t, "XII"), "Richtungswiderspruch")
        for i in range(1, 6):
            for col in (13, 14):
                t = final_tables()
                t[2][i][col] += 1000
                self.assertEqual(self.reject(t, "XII"), "Epochenwiderspruch")

    def test_references_and_sender(self):
        for i, j in [(0, 1), (0, 5), (1, 4), (2, 2), (3, 1), (4, 3), (5, 5), (6, 1), (7, 2)]:
            t = final_tables()
            t[3][i][j] += 1
            # Eine Differenz von 1 im gerundeten Längenfeld könnte zulässig sein.
            if i == 0 and j == 1:
                t[3][i][j] += 20
            self.reject(t, "XIII")
        for i in range(2, 5):
            t = final_tables()
            t[3].pop(i)
            self.reject(t, "XIII")

    def test_reply_limits_and_binding(self):
        for word in ("0", "1", "00101", "0"*64, "1"*64):
            data = reply.make(S, word)
            ans = reply.check(S, data)
            self.assertEqual(ans["signature"], word)
            self.assertTrue(reply.check(S, flip(data, 0))["accepted"])
            self.assertTrue(reply.check(S, data[::-1].translate(rx.SWAP))["accepted"])
        for word in ("", "2", "0"*65):
            with self.assertRaises(ValueError):
                reply.make(S, word)
        alt = tx.encode(replace(P, order_seed=3088))
        self.assertFalse(reply.check(alt, data)["accepted"])
        self.assertFalse(reply.check(S, data[:-1])["accepted"])
        self.assertFalse(rx.decode(data)["accepted"])
        self.assertEqual((RUN/"response.bits").read_text(), reply.make(S, "001011011001"))

    def test_invalid_resealed_reply(self):
        answer = reply.make(S, "00101")
        raw, _ = answer[:len(answer)//3][:-5].rsplit("000", 1)
        for k in (0, 1, 2, 3):
            blocks = raw.split("0000")
            if k < 3:
                blocks[k] = blocks[k][:-2]
            else:
                blocks[k] = blocks[k].rsplit("000", 1)[0]+"000"+P.row(["10", "101"])
            body = "0000".join(blocks)
            footer = P.row(list(map(P.numeral, reply.checksum(body, 3))))
            forged = (body+"000"+footer+"00000")*3
            self.assertFalse(reply.check(S, forged)["accepted"])

    def test_sampled_channel_and_fail_closed(self):
        for pos in [0, 112, 24786, 24789, 33255, 33430, 33431, 33432, 66863, 66864, len(S)-1]:
            ans = rx.decode(flip(S, pos))
            self.assertEqual(rx.rebuild(ans), S)
            self.assertEqual(ans["I"]["corrected_indices"], [pos])
        for bad in (S[:-1], S+"0", flip(flip(S, 4), 108), S[1:], "101", S+"\n"):
            self.assertFalse(rx.decode(bad)["accepted"])
        for count in (3, 5, 8, 10, 11, 12):
            self.assertFalse(rx.decode(tx.seal(BLOCKS[:count], P))["accepted"])

    def test_blind_records_and_challenge(self):
        freeze = json.loads((RUN/"freeze.json").read_text())
        for name, sha in freeze["files"].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), sha)
        with (ROOT.parent/"key"/"scores.csv").open(encoding="utf-8") as file:
            scores = list(csv.DictReader(file))
        self.assertEqual(len(scores), 769)
        self.assertEqual(len(set(freeze["hashes_in_order"])), 769)
        self.assertEqual([r["sha256"] for r in scores], freeze["hashes_in_order"])
        self.assertEqual(sum(r["valid_envelope"] == "1" for r in scores), 641)
        self.assertEqual([r["family"] for r in scores if r["accepted"] == "1"], ["reference"])
        self.assertTrue(all(r["stage"] == lab.PLAN[r["family"]][1] for r in scores))
        key = json.loads((ROOT.parent/"key"/"key.json").read_text())
        with zipfile.ZipFile(ROOT.parent/"trials"/"Proben.zip") as archive:
            self.assertEqual(len(archive.namelist()), 19)
            self.assertEqual(set(archive.namelist()), set(key))
            for name in archive.namelist():
                bits = archive.read(name).decode("ascii")
                self.assertEqual(lab.sha(bits), key[name]["sha256"])
                self.assertEqual(lab.weight_signature(bits), lab.weight_signature(S))
                lab.verify_envelope(bits)
                self.assertEqual(rx.decode(bits)["stage"], lab.PLAN[key[name]["label"]][1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
