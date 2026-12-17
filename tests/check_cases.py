"""Run the checker as a speaker would, using a scratch directory for edits."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]


def run_checks(scratch):
    checked = 0

    def check(label, args, code, message, env=None):
        nonlocal checked
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "check_talk.py"), *args],
            cwd=scratch, capture_output=True, text=True, env=env,
        )
        output = (result.stdout + result.stderr).strip()
        if result.returncode != code or message not in output or "Traceback" in output:
            sys.exit(f"FAIL: {label}: expected exit {code} and {message!r}, "
                     f"got exit {result.returncode} and {output!r}")
        checked += 1

    check("over budget", ["--timing", ROOT / "examples/over-budget.tsv"], 1,
          "planned 95s exceeds budget 90s by 5s")
    check("working set", [], 0, "3 slides, 80s of 90s, 10s spare, backup pages and titles match")
    check("exact budget", ["--budget", "80"], 0, "80s of 80s, 0s spare")

    schedule = scratch / "edited timing.tsv"
    schedule.write_bytes(b"\xef\xbb\xbf" + (ROOT / "timing.tsv").read_bytes())
    check("UTF-8 timing signature", ["--timing", schedule], 0, "80s of 90s")
    schedule.write_text('slide\tseconds\n1\t20\n2\t35\n3\t"2"5\n', encoding="utf-8")
    check("malformed quoted seconds", ["--timing", schedule], 1, "FAIL:")

    loop = scratch / "loop.pdf"
    loop.symlink_to(loop.name)
    check("PDF symlink loop", ["--backup", loop], 1, "cannot read loop.pdf")
    check("non-directory PDF path component", ["--backup", ROOT / "timing.tsv" / ".." / "backup.pdf"],
          1, "cannot read backup.pdf")

    deck = scratch / "short.html"
    deck.write_text('<section data-slide="1"><h2>Hold at the gate</h2></section>\n'
                    '<section data-slide="2"><h2>Read the signal</h2></section>\n',
                    encoding="utf-8")
    schedule = scratch / "short.tsv"
    schedule.write_text("slide\tseconds\n1\t20\n2\t35\n", encoding="utf-8")
    check("stale PDF", ["--slides", deck, "--timing", schedule], 1,
          "backup has 3 pages for 2 slides")
    check("missing timing", ["--timing", schedule], 1, "timing has 2 rows for 3 slides")

    deck.write_text('<section data-slide="1"><h2>Read the signal</h2></section>\n'
                    '<section data-slide="2"><h2>Hold at the gate</h2></section>\n'
                    '<section data-slide="3"><h2>Park the cart</h2></section>\n',
                    encoding="utf-8")
    check("swapped slides", ["--slides", deck], 1,
          "backup page 1 is missing the slide title: Read the signal")

    html = (ROOT / "slides.html").read_text(encoding="utf-8")
    deck.write_text(html.replace("<h2>", "<h2> </h2><h2>", 1), encoding="utf-8")
    check("empty heading followed by a second heading", ["--slides", deck], 1,
          "slide 1 needs a nonempty h2")

    deck.write_text(html.replace("Hold at the gate", "Hold at<br>the gate"), encoding="utf-8")
    check("line break in slide title", ["--slides", deck], 0, "backup pages and titles match")

    inert = ('<template><section data-slide="1"><h2>Unused</h2></section></template>'
             '<script>void 0</script><style>h2 { color: inherit }</style>')
    deck.write_text(html.replace("<h2>", "<h2>" + inert, 1), encoding="utf-8")
    check("inert markup inside title", ["--slides", deck], 0, "backup pages and titles match")

    deck.write_text(html.replace('data-slide="1">', 'data-slide="2" data-slide="1">', 1),
                    encoding="utf-8")
    check("repeated slide number attribute", ["--slides", deck], 1,
          "expected a separate section with data-slide=1")

    deck.write_text("<![unknown]>", encoding="utf-8")
    check("malformed deck declaration", ["--slides", deck], 1, "FAIL:")

    for option in ("--slides", "--timing", "--backup"):
        check("missing " + option, [option, "missing file"], 1, "FAIL:")
        for label, contents in [("empty", b""), ("invalid bytes", b"\xff")]:
            invalid = scratch / "invalid input"
            invalid.write_bytes(contents)
            check(f"{label} {option}", [option, invalid], 1, "FAIL:")

    for value in ("0", "-1"):
        schedule.write_text(f"slide\tseconds\n1\t{value}\n", encoding="utf-8")
        check("nonpositive slide time", ["--timing", schedule], 1, "positive whole number")
        check("nonpositive budget", ["--budget", value], 2, "positive number of seconds")

    odd_name = "-backup 'copy' #2.pdf"
    (scratch / odd_name).write_bytes((ROOT / "backup.pdf").read_bytes())
    check("literal PDF filename", ["--backup=" + odd_name], 0, "backup pages and titles match")
    check("missing PDF reader", [], 1, "requires pdftotext on PATH",
          env={**os.environ, "PATH": str(scratch)})

    print(f"PASS: {checked} checker cases")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        run_checks(Path(directory).resolve())
