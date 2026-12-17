"""Check an offline deck, its per-slide timing and its PDF fallback."""

import argparse
import csv
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class DeckReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles = []
        self.depth = 0
        self.inert_elements = []
        self.in_heading = False
        self.heading = []

    def handle_starttag(self, tag, attrs):
        if tag in {"template", "script", "style"}:
            self.inert_elements.append(tag)
        if self.inert_elements:
            return
        if tag == "section":
            # HTML keeps the first occurrence of a repeated attribute.
            attrs = dict(reversed(attrs))
            if "data-slide" in attrs:
                number = len(self.titles) + 1
                if self.depth or attrs["data-slide"] != str(number):
                    raise ValueError(f"expected a separate section with data-slide={number}")
                self.depth = 1
                self.titles.append("")
            elif self.depth:
                self.depth += 1
        elif tag == "h2" and self.depth:
            if self.titles[-1] or self.in_heading:
                raise ValueError(f"slide {len(self.titles)} has more than one h2")
            self.in_heading = True
            self.heading = []
        elif tag == "br" and self.in_heading:
            self.heading.append(" ")

    def handle_data(self, data):
        if self.in_heading and not self.inert_elements:
            self.heading.append(data)

    def handle_endtag(self, tag):
        if self.inert_elements:
            if tag == self.inert_elements[-1]:
                self.inert_elements.pop()
            return
        if tag == "h2" and self.in_heading:
            self.titles[-1] = " ".join("".join(self.heading).split())
            if not self.titles[-1]:
                raise ValueError(f"slide {len(self.titles)} needs a nonempty h2")
            self.in_heading = False
        elif tag == "section" and self.depth:
            self.depth -= 1
            if not self.depth and (self.in_heading or not self.titles[-1]):
                raise ValueError(f"slide {len(self.titles)} needs a nonempty h2")


def read_titles(path):
    deck = DeckReader()
    try:
        deck.feed(path.read_text(encoding="utf-8"))
        deck.close()
    except (AssertionError, NotImplementedError) as error:
        # Older HTMLParser versions raise these for malformed declarations.
        raise ValueError("the deck contains an invalid HTML declaration") from error
    if not deck.titles or deck.depth:
        raise ValueError("the deck needs complete, numbered slide sections")
    return deck.titles


def read_times(path, slide_count):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t", strict=True)
        if next(rows, []) != ["slide", "seconds"]:
            raise ValueError("timing header must be slide and seconds, separated by a tab")
        times = []
        for slide, row in enumerate(rows, start=1):
            if len(row) != 2 or row[0] != str(slide):
                raise ValueError(f"expected timing for slide {slide} in slide order")
            if not row[1].isascii() or not row[1].isdigit() or int(row[1]) < 1:
                raise ValueError(f"slide {slide} needs a positive whole number of seconds")
            times.append(int(row[1]))
    if len(times) != slide_count:
        raise ValueError(f"timing has {len(times)} rows for {slide_count} slides")
    return times


def check_backup(path, titles):
    # Poppler emits a form feed at the end of each PDF page, including blank pages.
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(path.absolute()), "-"],
            capture_output=True, encoding="utf-8", errors="replace",
        )
    except FileNotFoundError:
        raise ValueError("PDF check requires pdftotext on PATH") from None
    if result.returncode:
        raise ValueError(f"cannot read {path.name} with pdftotext (exit {result.returncode})")
    pages = result.stdout.split("\f")
    if pages[-1] == "":
        pages.pop()
    if len(pages) != len(titles):
        raise ValueError(f"backup has {len(pages)} pages for {len(titles)} slides")
    for number, (page, title) in enumerate(zip(pages, titles), 1):
        lines = {" ".join(line.split()) for line in page.splitlines()}
        if title not in lines:
            raise ValueError(f"backup page {number} is missing the slide title: {title}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slides", type=Path, default=ROOT / "slides.html")
    parser.add_argument("--timing", type=Path, default=ROOT / "timing.tsv")
    parser.add_argument("--backup", type=Path, default=ROOT / "backup.pdf")
    parser.add_argument("--budget", type=int, default=90, metavar="SECONDS")
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("--budget must be a positive number of seconds")
    try:
        titles = read_titles(args.slides)
        total = sum(read_times(args.timing, len(titles)))
        if total > args.budget:
            raise ValueError(f"planned {total}s exceeds budget {args.budget}s by {total - args.budget}s")
        check_backup(args.backup, titles)
    except (OSError, ValueError, csv.Error) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(titles)} slides, {total}s of {args.budget}s, "
          f"{args.budget - total}s spare, backup pages and titles match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
