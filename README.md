# Offline talk rehearsal

English · [简体中文](README.zh-CN.md) · [Deutsch](README.de.md)

I rehearse a 90-second talk about a model cart using three slides and a matching PDF. I open `slides.html` in a browser and keep `click-script.md` on my own screen. I use the buttons or arrow keys to change slides. My cues are HOLD until 0:20, ROLL until 0:55, and PARK until 1:20. If the deck stalls on ROLL, I open page 2 of `backup.pdf` and continue there. The plan leaves ten seconds for the switch.

## Check the plan

I run the commands below from the repository folder. The checker needs Python 3.9 or later and Poppler's `pdftotext` on PATH. It uses no extra Python packages.

```sh
python3 check_talk.py
```

With the supplied files I get three slides, 80 seconds planned and 10 seconds spare. When I edit the talk, I number the `section` elements with `data-slide` starting at 1 and give each slide one nonempty `h2` title. I put the same title on its own line as selectable text on the corresponding PDF page. The checker counts the pages and looks for the title line on each one. I check the drawings by eye.

In `timing.tsv` I keep the header and enter one tab-separated row per slide in order. The second column holds a positive whole number of seconds. I can set a different limit with `--budget` followed by a positive whole number of seconds.

In the example below I deliberately give slide 2 an extra 15 seconds. I expect exit status 1 and the message `FAIL: planned 95s exceeds budget 90s by 5s`.

```sh
python3 check_talk.py --timing examples/over-budget.tsv
```

## Rehearse the switch

I use `rehearsal.md` to record what a viewer sees on two screens and during a single-window share. I time the switch to the PDF while the talk clock keeps running. For the last exercise I open the PDF on its own and give the talk from its three pages.

## Run the tests

```sh
tests/run.sh
```

I run the offline tests with a POSIX shell and the same checker tools. I can set `PYTHON` to choose the interpreter. With Node.js 16 or later on PATH, the suite also simulates button clicks and arrow keys. It uses no Node packages.
