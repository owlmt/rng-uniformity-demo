# uniform ≠ unpredictable — an RNG demonstration

A random number generator can pass **every** statistical test for uniformity and
still be **completely predictable** to someone who knows its internal seed.

This repository demonstrates that, on your own machine, in two short scripts.

## The idea in one line

Statistical tests measure whether output *looks uniform* (its marginal
distribution). They are blind to whether output is *unpredictable* (its
conditional distribution given the internal state). These are different
properties. A generator can have the first and entirely lack the second.

This is not academic. It is the principle behind the Dual_EC_DRBG affair: a
standardized generator whose output was indistinguishable from random, yet
predictable to whoever held a secret parameter. No output test could detect it.

## What's here

| File | What it does |
|------|--------------|
| `analyse_visual.py` | Runs a full uniformity battery on any binary file and saves a 4-panel `distribution.png`. Use it on real RNG output. |
| `uniform_not_secure.py` | Generates **two** streams — a real OS CSPRNG and a deterministic seed-predictable one — runs the identical battery on both, shows the charts are indistinguishable, then predicts the deterministic stream byte-for-byte from the seed. |

## Quick start (Linux / WSL / macOS)

```bash
# dependencies
sudo apt install -y python3-numpy python3-scipy python3-matplotlib   # Debian/Ubuntu

# 1. characterise your OS generator (320 MB sample)
head -c $((10000000 * 32)) /dev/urandom > m_samples_big.bin
python3 analyse_visual.py m_samples_big.bin      # -> distribution.png

# 2. the punchline: uniform vs predictable, side by side
python3 uniform_not_secure.py                    # -> uniform_not_secure.png
```

Open the PNGs. In `uniform_not_secure.png`, the two columns are visually
identical. In the console, the predictor reproduces the deterministic stream
exactly while the real one stays unpredictable.

## How to read the battery

A healthy CSPRNG gives: chi-square p-value comfortably inside (0,1) — **not**
vanishingly small; byte mean ≈ 127.5, std ≈ 73.9; bit fraction ≈ 0.5 with
|monobit z| < 3; lag-1 autocorrelation ≈ 0; zero duplicate draws; and a
featureless adjacent-byte heatmap.

Passing all of this means the source is not **grossly** broken. It does **not**
prove the source is secure — see the whole point of this repo.

## How you actually trust an RNG

Not by testing output. By **provenance**:

- a **public, audited** algorithm (no secret structure),
- **nothing-up-my-sleeve** constants (so a designer cannot hide a trapdoor in
  "arbitrary" parameters — the precise lesson of Dual_EC),
- a real **entropy source** of known origin.

The trust is in *where the bytes come from*, not in the shape of the bytes.

## A note on the deterministic stream

`uniform_not_secure.py` uses a deliberately simple, transparent construction
(a counter run through SHA-256, the standard textbook counter-mode PRG) and
**prints the seed**. It is a teaching demonstration of why uniformity does not
imply unpredictability — not a tool for concealment. The predictor is included
precisely so you can watch it succeed.

## License

MIT — see `LICENSE`.
