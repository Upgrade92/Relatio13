# GitHub Pages

[English](#english) · [Deutsch](#deutsch)

## English

The site is written in one HTML file with embedded CSS, JavaScript, an SVG radio telescope and the Space Grotesk typeface under the SIL Open Font License. Module labels, bit ranges, titles, prompts and both interface languages are local. Only explicit document links and file downloads request other resources. Core functions require no framework, build service, analytics or remote font. File validation reads exact bytes in memory, up to 16 MiB.

From the repository root, validate and preview a fresh export.

```sh
python3 tools/build_pages.py --check
python3 tools/build_pages.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open [localhost](http://127.0.0.1:8000/). Use HTTPS or localhost for Web Crypto and clipboard access. Test both languages and a downloaded trial. A single added newline must make validation fail. If clipboard access is blocked, the site provides a text selection dialog.

The exporter copies only the entry page, a `.nojekyll` marker, four papers and the 19 neutral TXT files. It refuses to mix an export with files already at the destination. Use `--output PATH` for another empty folder. Keep the key and experiment logs outside the deployment. The site itself explains the system and is intended for coordinators.

**Publication.** The source is `main`. Publish the *contents* of the export at the root of `gh-pages`, preserving the branch history. In [Settings → Pages](https://github.com/Upgrade92/Relatio13/settings/pages) choose **Deploy from a branch**, **gh-pages**, **/(root)**. For subsequent changes, build a fresh export, copy its contents to a separate checkout of the publishing branch, inspect the diff and commit the update there. A change to `main` alone does not refresh the published copy. For a fork, change GitHub links in the HTML, both READMEs and CITATION.cff. Trial and PDF links are relative.

[Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Deutsch

Die Seite besteht aus einer HTML-Datei mit CSS, JavaScript, einer SVG-Zeichnung und der eingebetteten Schrift Space Grotesk unter der SIL Open Font License. Beide Sprachfassungen, Bitbereiche und Prompts sind lokal enthalten. Nur aufgerufene Links und Downloads fordern weitere Dateien an. Es gibt keine externen Frameworks, Trackingdienste oder extern geladenen Schriften. Die Dateiprüfung verarbeitet bis zu 16 MiB unveränderter Bytes im Arbeitsspeicher.

Die oben genannten drei Befehle im Hauptverzeichnis ausführen und [die Vorschau](http://127.0.0.1:8000/) öffnen. Web Crypto und Zwischenablage benötigen HTTPS oder localhost. Beide Sprachen und eine heruntergeladene Probe prüfen. Ein zusätzlicher Zeilenumbruch muss die Prüfung scheitern lassen. Bei gesperrter Zwischenablage erscheint ein Dialog zum manuellen Kopieren.

Der Export enthält ausschließlich die Startseite, `.nojekyll`, vier PDFs und 19 neutrale TXT-Dateien. Das Ziel muss neu oder leer sein. Mit `--output PFAD` lässt sich ein anderes Ziel festlegen. Lösungen und Versuchsprotokolle gehören nicht in die Veröffentlichung der Website. Die Seite erklärt das Verfahren und richtet sich an die Versuchsleitung.

**Veröffentlichung.** Der Quellstand liegt auf `main`. Den Inhalt des Exports im Stamm von `gh-pages` veröffentlichen und die Historie erhalten. In [Settings → Pages](https://github.com/Upgrade92/Relatio13/settings/pages) die Quelle **Deploy from a branch**, **gh-pages**, **/(root)** einstellen. Spätere Änderungen frisch exportieren, den Inhalt in eine separate Arbeitskopie des Veröffentlichungszweigs übernehmen, Unterschiede prüfen und dort committen. Eine Änderung an `main` allein aktualisiert die Website nicht. Bei einem Fork die GitHub-Links in der HTML-Datei, in beiden READMEs und in CITATION.cff ändern. Proben und PDFs sind relativ verlinkt.
