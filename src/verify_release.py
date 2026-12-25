"""Prüft den archivierten Korpus und alle Entscheidungen ohne Sender-Import."""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
import tempfile
import hashlib
import json
import lzma
import zipfile
from collections import Counter
from pathlib import Path

import decoder
import reply

ROOT = Path(__file__).resolve().parent
RUN = ROOT/"run"


def verify(ok, note):
    if not ok:
        raise ValueError(note)


def verify_files():
    for line in (ROOT/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        sha, file = line.split("  ", 1)
        verify(hashlib.sha256((ROOT/file).read_bytes()).hexdigest() == sha, file)


def standard_frame(bits):
    """Prüft den Standardrahmen außerhalb der eigentlichen Decodierlogik."""
    frame = bits[:33432]
    verify(frame*3 == bits and frame.endswith("00000"), "Kopien oder Schluss")
    body, trailer = frame[:-5].rsplit("000", 1)
    modules = body.split("0000")
    verify(len(modules) == 13 and all(modules), "Modulgrenzen")
    expected = [13, 3, len(body), body.count("1"),
                sum(i for i, v in enumerate(body, 1) if v == "1")]
    numbers = ["0".join("1"*(1 + int(c)) for c in format(n, "b")) for n in expected]
    verify("00".join(numbers) == trailer, "Prüfzeile")
    return modules


def previous_and_current():
    streams = []
    for folder, size in [(ROOT/"legacy"/"rev01", 28872), (ROOT/"legacy"/"rev02", 74880),
                         (RUN, 100296)]:
        bits = (folder/"signal.bits").read_bytes().decode("ascii")
        verify(len(bits) == size, "Bitlänge")
        packed = (folder/"signal.bin").read_bytes()
        verify("".join(format(v, "08b") for v in packed) == bits, "Packung")
        result = decoder.decode(bits)
        verify(result == decoder.from_bytes(packed, True), "Dekodierung beider Formate")
        verify(result["accepted"] and decoder.rebuild(result) == bits, "Profilrückbau")
        streams.append(bits)
    for older, newer, size in [(streams[0], streams[1], 9470), (streams[1], streams[2], 24787)]:
        for i in range(3):
            a, b = i*(len(older)//3), i*(len(newer)//3)
            verify(older[a:a+size] == newer[b:b+size], "Rumpfvergleich")
    return streams[-1]


def verify_public_samples(scores):
    key = json.loads((ROOT.parent/"key"/"key.json").read_text(encoding="utf-8"))
    with zipfile.ZipFile(ROOT.parent/"trials"/"Proben.zip") as probes:
        verify(sorted(probes.namelist()) == [f"{i:02}.bits" for i in range(1, 20)], "Probennamen")
        verify(len(key) == 19, "Schlüssel")
        for name in probes.namelist():
            row = key[name]
            score = scores[row["trial"]-1]
            public = ROOT.parent / "trials"
            txt = public / f"trial_{name[:2]}.txt"
            verify(probes.read(name) == (public / name).read_bytes() == txt.read_bytes(),
                   f"Trial bytes differ: {name}")
            verify(hashlib.sha256(probes.read(name)).hexdigest() == row["sha256"]
                   == score["sha256"] and row["label"] == score["family"], "Probeninhalt")


def replay():
    verify_files()
    for folder in ("trials", "key"):
        base = ROOT.parent / folder
        for line in (base / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            sha, file = line.split("  ", 1)
            verify(hashlib.sha256((base / file).read_bytes()).hexdigest() == sha, file)
    accepted = []
    saved = json.loads((RUN/"freeze.json").read_text(encoding="utf-8"))
    with (ROOT.parent/"key"/"scores.csv").open(encoding="utf-8") as f:
        scores = list(csv.DictReader(f))
    with (RUN/"observations.jsonl").open(encoding="utf-8") as f:
        answers = [json.loads(row)["result"] for row in f]
    verify(len(scores) == len(answers) == len(set(saved["hashes_in_order"])) == 769, "Fallzahl")
    for file, digest in saved["files"].items():
        verify(hashlib.sha256((ROOT/file).read_bytes()).hexdigest() == digest, file)
    request = previous_and_current()
    ref = standard_frame(request)
    verify_public_samples(scores)
    counts = Counter()
    number = 0
    with lzma.open(RUN/"trials.bits.xz", "rb") as f:
        for i, line in enumerate(f):
            verify(line.endswith(b"\n"), f"Fehlender Datensatzabschluss {i+1}")
            bits = line[:-1].decode("ascii")
            sha = hashlib.sha256(line[:-1]).hexdigest()
            verify(sha == saved["hashes_in_order"][i] == scores[i]["sha256"], f"Hash {i+1}")
            verify(len(bits) == 100296 and bits.count("1") == 55890
                   and bits.count("0") == 44406, "Länge oder Dichte")
            group = scores[i]["family"].split("_")[0]
            counts[group] += 1
            if group in ("X", "XI", "XII", "XIII"):
                modified = standard_frame(bits)
                differing = [j for j, pair in enumerate(zip(ref, modified)) if pair[0] != pair[1]]
                verify(differing == [9+("X", "XI", "XII", "XIII").index(group)]
                       and scores[i]["stage"] == group, "Fehlerort")
            result = decoder.decode(bits)
            verify(json.loads(json.dumps(result)) == answers[i], f"Abweichung {i+1}")
            verify(result["stage"] == scores[i]["stage"], f"Stufe {i+1}")
            if result["accepted"]:
                verify(decoder.rebuild(result) == bits, f"Rückbau {i+1}")
                accepted.append(bits)
            number += 1
    verify(counts == {"X": 160, "XI": 160, "XII": 160, "XIII": 160,
                      "global": 64, "local64": 64, "reference": 1}, "Versuchsgruppen")
    verify(number == len(scores) and accepted == [request], "Referenz oder Kontrollen")
    response = (RUN/"response.bits").read_text(encoding="ascii")
    verify(reply.check(request, response)["signature"] == "001011011001", "Antwort")
    print("PASS  769 decisions, 1 exact reconstruction, 768 rejected controls, "
          "19 public trial pairs, legacy profiles and reply.", flush=True)


def check_channel(workers: int) -> None:
    """Re-run every bit substitution, without writing into the archived run."""
    print(f"Running 100,296 full decodes with {workers} worker(s). "
          "This can take several minutes.", flush=True)
    with tempfile.TemporaryDirectory() as work:
        report = Path(work) / "channel.json"
        subprocess.run([sys.executable, str(ROOT / "channel_test.py"),
                        "--workers", str(workers), "--output", str(report)], check=True)
        result = json.loads(report.read_text(encoding="utf-8"))
    verify(result["one_flip_per_trial"] is True
           and result["end_to_end_trials"] == result["identical_except_position"] == 100296
           and result["failed_indices_0_based"] == [], "Single-bit verification failed")
    print("PASS  100,296 / 100,296 single-bit corrections verified end to end.")


def main():
    parser = argparse.ArgumentParser(description="Relatio13 · CAECUS-XIII release verification")
    parser.add_argument("--quick", action="store_true",
                        help="Replay all 769 cases but skip the exhaustive channel test")
    parser.add_argument("--workers", type=int, default=min(7, os.cpu_count() or 1),
                        help="Number of processes for the exhaustive test (default up to 7)")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    replay()
    if args.quick:
        print("QUICK  Exhaustive single-bit test skipped.")
    else:
        check_channel(args.workers)


if __name__ == "__main__":
    main()
