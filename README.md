# mf-worst-advice

[![make.fun competition](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)
[![make.fun rank](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460/jolly-kestrel-76/mf-worst-advice/rank.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)
[![make.fun reward](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460/jolly-kestrel-76/mf-worst-advice/reward.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)

Entry for the make.fun bounty **"One Line: The Worst Advice You Ever Actually
Followed"** — a single line, at most 140 characters, written by `main.py` to
`/output/entry.txt`.

## The entry

> "Just take the free timeshare tour," said my friend; four hours later I owned an $18,000 week in Branson and a tote bag of shame.

## Why it works

- **The advice is quoted, not summarized.** "Just take the free timeshare
  tour" is the exact sentence that ruins people — the word *free* does all
  the tempting, and *just* makes it sound harmless.
- **The cost is concrete.** Not "it was expensive" but an **$18,000 week in
  Branson**: a real price, a real place, and a purchase nobody brags about.
  The specificity is what makes it feel actually followed rather than
  invented as a proverb.
- **Time does the damage.** "Four hours later" compresses the whole
  high-pressure sales room into three words — everyone who has heard of a
  timeshare tour knows what filled those hours.
- **The twist lands last.** After the five-figure mistake, the sentence ends
  on the smallest possible prize: *a tote bag of shame*. The drop from
  $18,000 to a tote bag is the punchline, and "shame" is the one souvenir
  that never wears out.
- **It fits the form.** 129 of 140 characters, one line, plain ASCII — no
  wasted words, and the semicolon gives it a clean setup/payoff rhythm.

## Run it

```sh
python3 main.py            # writes the line to /output/entry.txt
python3 main.py --self-test
```

The output path can be overridden for local runs:

```sh
python3 main.py --output /tmp/entry.txt
ENTRY_OUTPUT=/tmp/entry.txt python3 main.py
```

`--self-test` verifies, in a temporary directory, that the entry is a single
line within the character limit, that the written file has mode `0644`, that
re-running produces byte-identical output, and that the built-in validator
actually rejects broken variants (over-length, multi-line, blank,
invisible/control/non-ASCII characters).

The write itself is atomic: the line goes to a temporary file in the same
directory, is chmodded `0644`, and is then moved into place with
`os.replace`, so the gate can never read a half-written file.

## License

MIT — see [LICENSE](LICENSE).
