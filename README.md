# Relatio13

**ARECIBO XIII – MAGNVM OPVS SIGNALIS**  
*Forma variatur, relatio manet.*  
C.A.Z. · CAECUS-XIII

![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-136B68) ![Zero dependencies](https://img.shields.io/badge/dependencies-0-136B68) ![REV. 03](https://img.shields.io/badge/REV.-03-122B40) ![Release 1.0](https://img.shields.io/badge/release-1.0-C7943B) [![MIT](https://img.shields.io/badge/code-MIT-122B40)](LICENSE) [![CC BY 4.0](https://img.shields.io/badge/docs-CC_BY_4.0-122B40)](LICENSE-CC-BY-4.0.txt)

**English** · [Deutsch](README.de.md) · [Interactive site](https://upgrade92.github.io/Relatio13/) · [Final audit](docs/ARECIBO_XIII_Audit_FINAL_REV03.pdf)

> **Blind participants:** stop here. Ask a coordinator for one plain text file and the neutral prompt. The rest of the repository, including the hashes and website, contains hints.

What can a receiver infer from a clocked bit sequence without a dictionary of human names? Relatio13 explores that question with a synthetic thirteen-module message, a Python receiver and carefully matched counterexamples. A receiver can read all three revisions. No radio transmission takes place.

## Reproduce the audit

Use Python 3.12+ with the standard library, including `lzma`. No package installation, network access or Git LFS is needed after checkout. If you downloaded the ZIP, open its extracted project directory and run just the last line.

```sh
git clone https://github.com/Upgrade92/Relatio13.git
cd Relatio13
python3 verify_release.py
```

The entry point calls [src/verify_release.py](src/verify_release.py). It verifies manifests, reads both earlier profiles, checks all 19 pairs of public files, replays the archived 769 decisions without importing the generator, rebuilds the accepted message and checks a reply. Then it **actually flips every bit in turn** and runs the receiver to the end 100,296 times. Each result must match the clean result except for the correct error index. A failure returns a nonzero exit code. This takes several minutes or longer. Use `python3 verify_release.py --workers 2` to limit parallel work.

### Shorter runs and examples

Only the first command below replays the corpus without the exhaustive channel test. The next one runs the regression suite. The remaining commands generate a fresh local example, reconstruct it and exercise both sides of the reply form. The receiver reports results as JSON. Some diagnostics are in German.

```sh
python3 verify_release.py --quick
python3 -m unittest discover -s src -p 'test_*.py' -v
python3 src/encoder.py out
python3 src/decoder.py out/signal.bits --grid out/raster.pbm --rebuild out/rebuilt.bits
python3 src/decoder.py --packed out/signal.bin
python3 src/reply.py make out/signal.bits out/reply.bits --signature 001011011001
python3 src/reply.py check out/signal.bits out/reply.bits
```

To regenerate the shuffled experiment separately, use `python3 src/experiment.py out/new-run` with a fresh destination. It writes the answers as well as the samples. [Full test plan](src/PLAN.md) · [Wire format](src/FORMAT.md) · [Numeric sources and limitations](src/QUELLEN.md) (German).

## What the tests establish

| REV. 03 check | Result |
|---|---:|
| Clean reference | 1 accepted, 0 bits different |
| Valid copies and integrity fields, one altered module | 0 / 640 accepted |
| Global or 64-bit local shuffles | 0 / 128 accepted |
| Single substitutions, one per run | 100,296 / 100,296 corrected |
| Unchanged body of REV. 02 | first 24,787 bits of each frame |

The 769 inputs are distinct and have the same length and count of ones. Only the input labels were hidden from the receiver. Its search space, table structure and thresholds are part of the design. This internal audit does not establish that a new reader can discover the grammar unaided. With one positive case, the results do not estimate general sensitivity. Insertions, deletions and multiple errors are outside the correction guarantee.

### Reference fingerprints

Each of three copies contains 33,432 bits. There are 55,890 ones in 100,296 bits (55.7251%). SHA-256 covers either the exact ASCII digits with no newline or 12,537 packed bytes, most significant bit first with no padding. These file digests are separate from the five numeric integrity fields in the message.

```text
37e02397bd5e2b25c5fab9d7bfd8058672decd49c2e1363893a7476350648152  signal.bits
3a781cbde7362036984ee098f7cce22119aadc7fee1344fed915018eee1c9c9d  signal.bin
```

## Reading the design

**Tria Discernendi** distinguishes three kinds of statement.

- **[B] Evidence.** Counts, reconstructed relations and tests that another reader can repeat.
- **[K] Construction.** Chosen models and thresholds, including the simulated sky observations and the links to the third orbit.
- **[H] Interpretation.** *Numerus → Signum → Numerus* describes the return to numbers. The measurable part is a reply that echoes modules I–III, binds five request fields and carries 1–64 chosen bits. That field does not authenticate a sender.

The **fail-closed** rule requires a unique admissible reading and consistency at every required stage. A correct frame can still fail an internal relation. Rejection means the candidate failed this profile. It does not prove that the file is meaningless.

| Modules | What the receiver checks |
|---|---|
| I–IV | Pauses and repetitions, arithmetic, an oriented disk and a dimensionless area ratio |
| V–IX | Frequency ratios, composition, graph topology, ordered triples and a balanced replication model |
| X–XIII | Memory, orbital ratios, position and epoch in a catalogue model, echo and reply syntax |

## Experimentum Caecum

1. A coordinator selects one [trial](trials/) without consulting its label, ideally by a uniform random draw. The 19 files are a subset of the archived corpus. Each `trial_NN.txt` is byte-identical to `NN.bits` in [Proben.zip](trials/Proben.zip).
2. In a fresh session provide **only the individual file and the text of the [neutral prompt](trials/prompt.en.md)**. Do not supply a project link, filename hints, other responses, hashes, code or the website. Use comparable tools and time budgets. Do not use web search.
3. Save the first answer and code before scoring. Record file ID, model and version, date, time budget, tools, observations, alternative readings, failure location and uncertainty. Distinguish inability to open a file from a negative conclusion.
4. Only after the answer is fixed, the coordinator opens the [spoiler warning](key/SPOILER_WARNING.md). The public key is separated for convenience. Public availability cannot enforce blindness. Compare like files and keep repeated runs separate.

## Repository and papers

| Path | Contents |
|---|---|
| [src/](src/) | Encoder, decoder, reply, test suite, archived corpus, earlier profiles and verifier |
| [docs/](docs/) | Monograph and audit reports in German |
| [trials/](trials/) | 19 original files, 19 plain text copies, prompts and checksums |
| [key/](key/SPOILER_WARNING.md) | Spoilers for evaluators, key, scores and SHA-256 manifest |
| [website/](website/) | Self-contained HTML, inline CSS, graphics and JavaScript |
| [tools/](tools/) | Reproducible Pages export and publication checks |

- [Book V3 · C.A.Z.](docs/ARECIBO_XIII_BOOK_V3.pdf)
- [REV. 01 · I–IV](docs/ARECIBO_XIII_Audit_REV01.pdf)
- [REV. 02 · V–IX](docs/ARECIBO_XIII_Audit_REV02.pdf)
- [REV. 03 · I–XIII](docs/ARECIBO_XIII_Audit_FINAL_REV03.pdf)

For the website, see [Publishing and preview](website/README.md). Local file checks use Web Crypto on HTTPS or localhost. They compute byte-level metrics only. The selected file stays in the browser.

## Cite and reuse

C.A.Z. (2026). *Relatio13 — ARECIBO XIII – MAGNVM OPVS SIGNALIS*. CAECUS-XIII, REV. 03, Release 1.0. https://github.com/Upgrade92/Relatio13

Include your commit ID and trial IDs for reproducibility. [Machine-readable citation](CITATION.cff) · [Questions and issues](https://github.com/Upgrade92/Relatio13/issues)

This is a non-commercial open-science project. Code, including website logic, is licensed under [MIT](LICENSE). Original project documentation, diagrams and authored trial material are licensed under [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Attribute C.A.Z., link the licence and indicate changes. The project's non-commercial purpose imposes no extra restriction on reuse. Referenced third-party materials retain their own terms. Research and design only, without warranty.
