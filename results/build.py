"""Rebuild the checked-in PDFs and README figure from any working directory."""
import os
import re
from pathlib import Path
from shutil import copyfile, which
from subprocess import run, PIPE, STDOUT
from tempfile import TemporaryDirectory

from notes import figures

ROOT = Path(__file__).resolve().parent
NOTES = ROOT / "notes"
DOCUMENTS = {
    "golden-ratio": (ROOT / "golden-ratio.pdf", 4),
    "circuit-crossing": (ROOT / "circuit-crossing.pdf", 4),
    "all-real": (ROOT / "review" / "all-real.pdf", 7),
}


def typeset(folder, name, pages):
    # A fixed timestamp keeps repeated builds identical on the same toolchain.
    env = {**os.environ, "SOURCE_DATE_EPOCH": "1798588800", "FORCE_SOURCE_DATE": "1",
           "TZ": "UTC"}
    copyfile(NOTES / f"{name}.tex", folder / f"{name}.tex")
    for _ in range(2):
        proc = run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                    "-no-shell-escape", f"{name}.tex"], cwd=folder, env=env,
                   stdout=PIPE, stderr=STDOUT, text=True, errors="replace")
        if proc.returncode:
            raise RuntimeError(proc.stdout[-2500:])
    log = (folder / f"{name}.log").read_text(encoding="utf-8", errors="replace")
    report = re.search(r"Output written on .*? \((\d+) pages?,", log)
    if not report or int(report.group(1)) != pages:
        raise RuntimeError(f"Unexpected pagination in {name}. Check the TeX layout.")
    issues = [line for line in log.splitlines()
              if "Overfull" in line or "Missing character:" in line or "undefined" in line]
    if issues:
        raise RuntimeError(f"{name} typesetting issues\n" + "\n".join(issues))


def main():
    missing = [program for program in ("pdflatex", "pdftocairo") if not which(program)]
    if missing:
        raise SystemExit("Install the missing programs first. See results/README.md.\n"
                         + ", ".join(missing))
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        copyfile(NOTES / "style.tex", folder / "style.tex")
        original = Path.cwd()
        try:
            os.chdir(folder)
            figures.draw_all()
        finally:
            os.chdir(original)
        for name, (_, pages) in DOCUMENTS.items():
            typeset(folder, name, pages)
        run(["pdftocairo", "-png", "-singlefile", "-r", "216",
             "modes.pdf", "cart-modes"], cwd=folder, check=True)
        # Replace deliverables only after every document builds successfully.
        for name, (path, pages) in DOCUMENTS.items():
            copyfile(folder / f"{name}.pdf", path)
            print(f"Built {path.relative_to(ROOT)} ({pages} pages)")
        copyfile(folder / "cart-modes.png", ROOT / "cart-modes.png")
        print("Built cart-modes.png")


if __name__ == "__main__":
    main()
