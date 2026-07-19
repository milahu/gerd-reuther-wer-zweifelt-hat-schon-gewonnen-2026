#!/usr/bin/env python3

import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from _shared import (
    load_config,
    get_page_num,
)


src = Path("090-ocr")

# write EPUB file
# dst = Path(Path(__file__).stem + ".epub")

# write unpacked EPUB files to workdir
dst = Path(".")


config = load_config()


if dst != Path(".") and dst.exists():
    print(f"error: output exists: {dst}")
    sys.exit(1)


# downscale to 300 dpi
# 600 dpi -> 300 dpi: 90 MB -> 60 MB
scale = 300 / config.scan_resolution


hocr_to_epub_fxl = "hocr-to-epub-fxl"

args = [
    hocr_to_epub_fxl,
    "--output", str(dst),
]

if dst == Path("."):
    args.append("--output-unpacked")


def git_modified():
    return subprocess.check_output(
        ["git", "show", "-s", "--format=%cI", "HEAD"],
        text=True,
    ).strip()


def stat_modified(path):
    ts = Path(path).stat().st_mtime
    dt = datetime.fromtimestamp(ts).astimezone()
    return dt.isoformat(timespec="seconds")


doc_modified = max(
    git_modified(),
    stat_modified(src),
)


args += [
    "--scale", str(scale),
    "--image-format", "avif",
    "--text-format", "html",
    # TODO? move these config items to 000-config.py
    "--doc-modified", doc_modified,





    "--doc-title", "Wer zweifelt, hat schon gewonnen",
    # "--doc-subtitle", "",
    "--doc-description", """
Selberdenker sind selbstbewusster.
Wer zweifelt, befreit sein Denken von Vorgaben.
Neue Perspektiven öffnen sich.
In Medizin, Gesellschaft, Geschichte und Medienwelt lohnt sich ein kritischer Blick.
Die versammelten Texte zeigen, dass eher Narrative statt Fakten unsere Wahrnehmung prägen.

Univ.-Doz. (Wien) Dr.med. Gerd Reuther ist der meistgelesene Medizinaufklärer und Medizinhistoriker im deutschsprachigen Raum.

Dr. phil. Renate Reuther ist Historikerin, Autorin zahlreicher Sachbücher und Artikel zur Kulturgeschichte.

Nach einer vom Kopf auf die Füße gestellten Seuchengeschichte (Hauptsache Panik),
einer Neubewertung der Unterwerfung eroberter Völker (Die Eroberung der Alten und Neuen Welt)
und einem Essayband (Wer schweigt, hat schon verloren)
ist dies ein weiterer gemeinsamer Beitrag zu einem vorurteilsfreien Denken.
""",
    # "--doc-subject", "",
    "--doc-date", "2026",
    "--doc-edition", "1",
    "--doc-extent", "192 pages",
    "--doc-author", "Gerd Reuther",
    "--doc-author", "Renate Reuther",
    # "--doc-introducer", "",
    # "--doc-contributor", "",
    # "--doc-translator", "",
    "--doc-publisher", "Engelsdorfer Verlag, Leipzig",
    "--doc-language", "de",
    "--doc-isbn", "9783690951173",
    "--doc-cover-image", "060-rotate-crop/193.jpg",
    "--canonical-url-base", "https://milahu.github.io/gerd-reuther-wer-zweifelt-hat-schon-gewonnen-2026/",
]


print(">", shlex.join(args + sys.argv[1:]) + f" {src}/*.hocr")


hocr_files = src.glob("*.hocr")

subprocess.run(
    args + sys.argv[1:] + hocr_files,
    check=True,
)


if dst == Path("."):
    print("done ./index.xhtml")
    sys.exit(0)


print(f"done {dst}")


# extract the EPUB content files

# rm -rf $dst.unzip
unzip_dir = Path(str(dst) + ".unzip")
shutil.rmtree(unzip_dir, ignore_errors=True)
unzip_dir.mkdir()


# unzip -q ../$dst
with zipfile.ZipFile(dst) as z:
    z.extractall(unzip_dir)


print(f"done {unzip_dir}/index.html")
