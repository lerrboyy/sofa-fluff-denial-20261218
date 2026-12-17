# Sofa Fluff Denial

[![make.fun competition](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/lerrboyy/sofa-fluff-denial-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/lerrboyy/sofa-fluff-denial-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

Entry for the make.fun bounty **Sofa Fluff Denial**
(`u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`): a golden
retriever sitting proudly amid exploded sofa cushion fluff, pretending
nothing happened — fluff wig on its head, a puff on its nose, smug
sideways glance, torn cushion carcass on the teal sofa behind it.

## How it works

`main.py` (Python 3, standard library only) validates the bundled
`artwork.jpg` — whole JPEG (SOI/EOI), SOF dimensions exactly 1024x1024,
at most 1 MiB — then writes it atomically to `/output/entry.png`
(temp file in the output directory, mode 0644 set before rename,
read-back verified). Set `OUTPUT_DIR` to override the output directory
for local testing.

## Run

```sh
python3 -P -s main.py            # writes /output/entry.png
OUTPUT_DIR=/tmp/out python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).
