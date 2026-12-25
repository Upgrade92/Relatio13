"""Verblindete Einzelentscheidungen und anschließende Auswertung mit Sollwerten."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import zipfile
from collections import Counter
from pathlib import Path

import encoder as tx

ROOT = Path(__file__).resolve().parent
P = tx.Profile()
SEED, ORDER = 31337, 130003
PLAN = {"reference": (1, "pass"), "global": (64, "copies"), "local64": (64, "copies"),
        "X_reflex": (80, "X"), "X_memory": (80, "X"),
        "XI_period": (80, "XI"), "XI_link": (80, "XI"),
        "XII_clock": (40, "XII"), "XII_fifth": (40, "XII"), "XII_direction": (80, "XII"),
        "XIII_partial": (80, "XIII"), "XIII_template": (80, "XIII")}
STAGE = ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII"]


def check(ok, text):
    if not ok:
        raise ValueError(text)


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)+"\n",
                    encoding="utf-8")


def sha(blob):
    return hashlib.sha256(blob if isinstance(blob, bytes) else blob.encode("ascii")).hexdigest()


def shuffled(s, rng, step):
    parts = []
    for i in range(0, len(s), step):
        chunk = list(s[i:i+step])
        rng.shuffle(chunk)
        parts.append("".join(chunk))
    return "".join(parts)


def verify_envelope(bits):
    """Unabhängige Prüfung der konkreten Standardrahmen vor jeder Auswertung."""
    size = len(bits)//3
    frame = bits[:size]
    check(frame*3 == bits and frame.endswith("00000") and frame.count("00000") == 1,
          "Kopien oder Abschluss")
    body, last = frame[:-5].rsplit("000", 1)
    groups = body.split("0000")
    check(len(groups) == 13 and all(groups), "Anzahl Blöcke")
    numbers = []
    for word in last.split("00"):
        pulses = word.split("0")
        check(pulses and all(v in ("1", "11") for v in pulses), "Prüfwort")
        digits = "".join(str(len(v)-1) for v in pulses)
        check(digits == format(int(digits, 2), "b"), "Kanonische Prüffelder")
        numbers.append(int(digits, 2))
    check(numbers == [13, 3, len(body), body.count("1"),
                      sum(i for i, c in enumerate(body, 1) if c == "1")], "Ungültige Prüfzeile")
    return groups


def mutations(label, base, rng):
    """Erzeugt Gegenbeispiele ohne Verwendung des Decoders oder seiner Ausgaben."""
    for attempt in range(60000):
        table = [line[:] for line in base]
        if label == "X_reflex":
            # Jede Eingabe erhält eine feste Aktion. Die Zähler werden weiterhin
            # als beobachtbare Vorgeschichte korrekt protokolliert.
            lookup = dict(zip(sorted(set(r[0] for r in table)), [(attempt >> k) & 1 for k in range(4)]))
            for line in table:
                bit = lookup[line[0]]
                line[3:5] = [bit, 1-bit]
            for i in range(0, len(table), 4):
                table[i:i+4] = rng.sample(table[i:i+4], 4)
        elif label == "X_memory":
            for j in rng.sample(range(4, 40), rng.randrange(1, 8)):
                a = table[j]
                a[1], a[2] = a[2], a[1]
        elif label == "XI_period":
            indices = rng.sample([1, 2, 4, 5, 6, 7, 8], rng.randrange(2, 8))
            for i, j in zip(indices, indices[1:]+indices[:1]):
                table[i][1] = base[j][1]
        elif label == "XI_link":
            for r in table[9:]:
                chosen = rng.randrange(1, 9)
                r[1:9] = [int(i == chosen) for i in range(1, 9)]
        elif label in ("XII_clock", "XII_fifth"):
            row = table[5 if label == "XII_fifth" else rng.randrange(1, 5)]
            old = row[-1]
            lower = list(format(old & ((1 << 22)-1), "022b"))
            rng.shuffle(lower)
            new = (old >> 22 << 22) | int("".join(lower), 2)
            if abs(old-new) < 1000 or new <= row[-3]:
                continue
            row[-1] = new
        elif label == "XII_direction":
            for i in rng.sample(range(1, 7), rng.randint(1, 4)):
                # Vorzeichen und Achsen tauschen. Die Länge bleibt exakt gleich.
                v = table[i][6:12]
                axes = [v[j:j+2] for j in (0, 2, 4)]
                rng.shuffle(axes)
                table[i][6:12] = [t for pair in axes
                                  for t in (pair if rng.randrange(2) else pair[::-1])]
        elif label == "XIII_partial":
            for r in table[2:5]:
                if rng.randrange(2):
                    digits = list(format(r[2], "b")[1:])
                    rng.shuffle(digits)
                    last = int("1"+"".join(digits), 2)
                    if r[1] < last < r[2]:
                        r[2] = last
        elif label == "XIII_template":
            rng.shuffle(table[5])
        else:
            raise ValueError(label)
        yield table


def weight_signature(s):
    return len(s), s.count("1")


def moment(s):
    return sum(i for i, bit in enumerate(s, 1) if bit == "1")


def build(signal):
    rng = random.Random(SEED)
    prepared = []
    unique = set()
    blocks = tx.modules(P)
    numeric = tx.lessons(P)
    numeric += tx.final_lessons(P, blocks, numeric)
    policies = Counter()
    original = verify_envelope(signal)
    ref = weight_signature(signal)
    body = "0000".join(original)
    total = moment(body)
    for label, (amount, stage) in PLAN.items():
        made = 0
        if stage in STAGE:
            index = STAGE.index(stage)
            old = original[index]
            delta = total-moment(old)
            variants = mutations(label, numeric[index-4], rng)
        for _ in range(100000):
            if label == "reference":
                bits = signal
            elif stage == "copies":
                step = len(signal) if label == "global" else 64
                bits = shuffled(signal, rng, step)
                if label == "local64":
                    check(all(signal[i:i+64].count("1") == bits[i:i+64].count("1")
                              for i in range(0, len(signal), 64)), "Lokale Dichte")
            else:
                changed = next(variants, None)
                if changed is None:
                    break
                if label == "X_reflex":
                    policy = tuple(sorted(set((r[0], r[3]) for r in changed)))
                    if policies[policy] >= 5:
                        continue
                word_block = tx.to_words([changed], P)[0]
                alternative = P.block(word_block)
                if alternative == old or weight_signature(alternative) != weight_signature(old):
                    continue
                new = delta+moment(alternative)
                if (new.bit_length(), new.bit_count()) != (total.bit_length(), total.bit_count()):
                    continue
                candidate = blocks.copy()
                candidate[index] = word_block
                bits = tx.seal(candidate, P)
                test = verify_envelope(bits)
                check([i for i, pair in enumerate(zip(original, test)) if pair[0] != pair[1]]
                      == [index], "Mehr als eine veränderte Tafel")
            check(weight_signature(bits) == ref, "Länge oder Dichte abweichend")
            checksum = sha(bits)
            if checksum not in unique:
                unique.add(checksum)
                prepared.append((bits, label))
                if label == "X_reflex":
                    policies[policy] += 1
                made += 1
            if made == amount:
                break
        check(made == amount, f"{label} enthält nur {made} verschiedene Fälle")
    check(len(policies) == 16 and set(policies.values()) == {5}, "Reflexabdeckung")
    random.Random(ORDER).shuffle(prepared)
    return prepared


def run_blind(stimuli, out):
    observations = []
    with tempfile.TemporaryDirectory() as work:
        worker = Path(work)/"receiver.py"
        shutil.copyfile(ROOT/"decoder.py", worker)
        with subprocess.Popen([sys.executable, "-I", "-S", str(worker), "--batch"], cwd=work,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
            with (out/"observations.jsonl").open("w", encoding="utf-8") as log:
                for s in stimuli:
                    message = s.encode("ascii")+b"\n"
                    start = time.perf_counter_ns()
                    process.stdin.write(message)
                    process.stdin.flush()
                    response = process.stdout.readline()
                    ns = time.perf_counter_ns()-start
                    check(response, "Fehlende Entscheidung")
                    obs = dict(elapsed_ns=ns, result=json.loads(response))
                    log.write(json.dumps(obs, ensure_ascii=False)+"\n")
                    observations.append(obs)
            process.stdin.close()
            check(process.wait() == 0, "Empfängerfehler")
    return observations


def correct_reference(bits, result, out):
    import decoder as rx  # erst nach allen Entscheidungen
    from math import dist
    rebuilt = rx.rebuild(result)
    (out/"reconstructed.bits").write_bytes(rebuilt.encode("ascii"))
    tables = tx.lessons(P)
    tables += tx.final_lessons(P, tx.modules(P)[:4], tables)
    difference = sum(a != b for a, b in itertools.zip_longest(bits, rebuilt))
    position_error = dist(tx.true_site(), result["XII"]["site"])
    epoch_error = abs(result["XII"]["orbit_epochs"]-5.25)
    old = (ROOT/"legacy"/"rev02"/"signal.bits").read_text(encoding="ascii")
    assertions = dict(
        bit_exact=difference == 0, clean=result["I"]["corrected_indices"] == [],
        old_body=bits[:24787] == old[:24787],
        arithmetic=len(result["II"]["held_out"]) == 9,
        raster=result["III"]["grid"] == tx.image(P),
        measurements=len(result["IV"]["levels"]) == 8,
        tables=result["numeric_tables"] == tables, predicted_z=result["V"]["predicted_z"] == 8,
        core=result["VI"]["core"] == list(tx.CORE),
        isomers=result["VII"]["same_counts"] and result["VII"]["distinct_trees"],
        outputs=result["VIII"]["outputs"] == [r[-n:] for n, r in enumerate(tables[3][64:], 8)],
        history=[s["units"] for s in result["IX"]["history"]] == [1, 1, 1, 2, 2, 2, 4],
        agent=result["X"]["forecast"] == [r[-1] for r in tables[5][-8:]],
        planet=result["XI"]["reference"] == 3, location=position_error < 1e-5,
        epoch=epoch_error < 1e-6, echo=result["XIII"]["echo_bits"] == 6545,
        complete=result["integrity"]["modules"] == 13)
    return dict(correct=all(assertions.values()), checks=assertions, different_bits=difference,
                position_error=position_error, epoch_error=epoch_error, sha256=sha(rebuilt))


def score(data, observations, out):
    check(len(data) == len(observations) == sum(n for n, _ in PLAN.values()), "Fallzahl")
    errors, groups, exact = [], {}, None
    with (out/"scores.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["trial","family","bits","ones","sha256","valid_envelope","accepted",
                         "stage","reason","elapsed_ns"])
        for idx, ((s, label), obs) in enumerate(zip(data, observations), 1):
            result = obs["result"]
            expected = PLAN[label][1]
            writer.writerow([idx, label, len(s), s.count("1"), sha(s), int(expected != "copies"),
                             int(result["accepted"]), result["stage"], result.get("reason", ""),
                             obs["elapsed_ns"]])
            if result["accepted"] != (label == "reference") or result["stage"] != expected:
                errors.append(idx)
            if label == "reference" and result["accepted"]:
                save(out/"decoded.json", result)
                exact = correct_reference(s, result, out)
                if not exact["correct"]:
                    errors.append(idx)
    for label, (n, expected) in PLAN.items():
        items = [obs for (_, cl), obs in zip(data, observations) if cl == label]
        groups[label] = dict(n=len(items), accepted=sum(o["result"]["accepted"] for o in items),
                             stages=dict(Counter(o["result"]["stage"] for o in items)),
                             reasons=dict(Counter(o["result"].get("reason","") for o in items)),
                             median_ms=statistics.median(o["elapsed_ns"] for o in items)/1e6)
        if expected != "pass":
            path = out/"controls"/f"{label}.bits"
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(next(s for s, cl in data if cl == label).encode("ascii"))
    report = dict(passed=not errors and bool(exact), trials=len(data), errors=errors,
                  exact=exact, groups=groups, python=sys.version.split()[0])
    save(out/"summary.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report["passed"]


def challenge(data, out):
    rng = random.Random(1691)
    chosen = []
    for name, (_, stage) in PLAN.items():
        if stage != "copies":
            ids = [i for i, (_, key) in enumerate(data) if key == name]
            chosen.extend(rng.sample(ids, 1 if name == "reference" else 2))
    rng.shuffle(chosen)
    key = {}
    with zipfile.ZipFile(out/"Proben.zip", "w") as archive:
        for i, j in enumerate(chosen, 1):
            s, label = data[j]
            name = f"{i:02}.bits"
            archive.writestr(zipfile.ZipInfo(name), s.encode("ascii"))
            key[name] = dict(trial=j+1, sha256=sha(s), label=label)
    save(out/"key.json", key)


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    s = tx.write_outputs(out)
    data = build(s)
    inputs = [v for v, _ in data]
    files = ("encoder.py","decoder.py","experiment.py","reply.py","PLAN.md")
    freeze = dict(version="03", python=sys.version.split()[0], seed=SEED, order=ORDER,
                  files={f: sha((ROOT/f).read_bytes()) for f in files},
                  hashes_in_order=list(map(sha, inputs)))
    save(out/"freeze.json", freeze)
    print("Freeze", sha((out/"freeze.json").read_bytes()), flush=True)
    observed = run_blind(inputs, out)
    passed = score(data, observed, out)
    challenge(data, out)
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("out"))
    raise SystemExit(0 if run(parser.parse_args().folder) else 1)
