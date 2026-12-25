"""Formale Antwort der REV. 03. Ausschließlich lokale Bitdateien, kein Funkgerät."""
from __future__ import annotations

import argparse
import json
from itertools import product
from pathlib import Path

import decoder as rx


def context(request: str):
    report = rx.decode(request)
    if not report.get("accepted") or "XIII" not in report:
        raise ValueError("Keine gültige Anfrage der REV. 03")
    bits = rx.rebuild(report)
    one, two = report["I"], report["II"]
    if one["reversed"]:
        bits = bits[::-1]
    if one["inverted"]:
        bits = bits.translate(rx.SWAP)
    prefix = bits[:report["XIII"]["echo_bits"]]
    fields = [report["integrity"][name] for name in
              ("modules", "repeats", "body_bits", "ones", "position_sum")]
    if len(fields) != report["XIII"]["bind_fields"]:
        raise ValueError("Anzahl der Rückverweise")
    return prefix, fields, one, two, report["XIII"]


def checksum(body, copies):
    return [4, copies, len(body), body.count("1"),
            sum(i for i, bit in enumerate(body, 1) if bit == "1")]


def make(request: str, signature: str) -> str:
    prefix, fields, one, two, template = context(request)
    size = len(signature)
    if not template["slot_min"] <= size <= template["slot_max"] or set(signature)-set("01"):
        raise ValueError("Signatur außerhalb der gelernten Grenzen")
    gaps = ["0"*n for n in one["pauses"]]
    widths = [two["pulse_for_0"], two["pulse_for_1"]]

    def word(v):
        digits = format(v, "b")
        if two["order"] == "LSB":
            digits = digits[::-1]
        return gaps[0].join("1"*widths[int(x)] for x in digits)

    def row(values):
        return gaps[1].join(map(word, values))

    body = prefix + gaps[3] + row(fields) + gaps[2] + row([size, int(signature, 2)])
    copies = one["repeats"]
    return (body + gaps[2] + row(checksum(body, copies)) + gaps[4])*copies


def check(request: str, reply: str):
    prefix, fields, one, two, template = context(request)
    if not reply or len(reply) > rx.MAX_BITS or set(reply)-set("01"):
        return dict(accepted=False, reason="Eingabefenster")
    results = []
    for copies, frame, changes in rx.repetitions(reply):
        if copies != one["repeats"]:
            continue
        for rev, inv in product((False, True), repeat=2):
            s = frame[::-1] if rev else frame
            if inv:
                s = s.translate(rx.SWAP)
            try:
                blocks, trailer, body, pulses, gaps = rx.parse_frame(s)
                if (len(blocks) != 4 or gaps != one["pauses"] or pulses != one["pulse_lengths"]
                        or not body.startswith(prefix+"0"*gaps[3])):
                    continue
                grammar = (two["pulse_for_0"] == pulses[1], two["order"] == "LSB")
                rows = rx.natural_rows(blocks[-1], grammar, "XIII")
                control = rx.natural_rows([trailer], grammar, "XIII")[0]
                if (len(rows) != 2 or rows[0] != fields or len(rows[1]) != 2
                        or control != checksum(body, copies)):
                    continue
                n, value = rows[1]
                if not template["slot_min"] <= n <= template["slot_max"] or value >= 1 << n:
                    continue
                results.append(dict(accepted=True, signature=format(value, f"0{n}b"),
                                    corrected_indices=changes, echo_bits=len(prefix),
                                    request_fields=fields, reply_fields=control))
            except rx.Reject:
                continue
    if len(results) != 1:
        return dict(accepted=False, reason="Kein eindeutiges Echo mit korrektem Rückbezug")
    return results[0]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["make", "check"])
    cli.add_argument("request", type=Path)
    cli.add_argument("reply", type=Path)
    cli.add_argument("--signature")
    args = cli.parse_args()
    try:
        request = args.request.read_bytes().decode("ascii")
        if args.mode == "make":
            if args.signature is None:
                cli.error("--signature fehlt")
            bits = make(request, args.signature)
            args.reply.write_bytes(bits.encode("ascii"))
        else:
            bits = args.reply.read_bytes().decode("ascii")
        result = check(request, bits)
    except (ValueError, OSError) as exc:
        result = dict(accepted=False, reason=str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(not result["accepted"])


if __name__ == "__main__":
    raise SystemExit(main())
