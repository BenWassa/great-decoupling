# R2: Household costs and resilience

Question: how have the costs and resilience of typical households changed relative to income? Descriptive only. No causes. US first, with states and peers where comparable. Issue #9.

**Start here:** [evidence-pack.md](evidence-pack.md), then [findings.md](findings.md) for the full record behind each number.

| File | What it holds |
|---|---|
| [evidence-pack.md](evidence-pack.md) | What holds up, what cuts against and for a simple story, contested points, fixes to the earlier review, major sources |
| [findings.md](findings.md) | Generated register: R2-E001 on, each with period, unit, denominator, population, deflator, files, sensitivity and limit |
| [exhibits.md](exhibits.md) | Generated tables and charts |
| [definitions-methods.md](definitions-methods.md) | Units, definitions of "middle", budget groupings, deflators, stress test inputs |
| [measurement-uncertainty.md](measurement-uncertainty.md) | Breaks and method changes, margins, calculations we refuse to make |
| [source-inventory.csv](source-inventory.csv) | Every source, with population, uncertainty and what not to compare it with |
| [VALIDATION.md](VALIDATION.md) | Real output of the checks, mismatches found, what was not checked |
| [review-response.md](review-response.md) | What was done about each point in the two December 31 gate reviews |
| `data/raw/` | 149 saved extracts, `manifest.csv` (URL, vintage, hash) and `verification.csv` (second check for every file) |
| `data/processed/` | Full annual panels, rebuilt from raw |

## Rebuild

From the repository root. Python 3 standard library, no network.

    python3 research/R2/reproduce.py --check
    python3 -m unittest discover -s research/R2 -p 'test_*.py' -v

`--check` fails if any hash, row count, processed panel, exhibit, finding or chart differs. `--write` rebuilds them after a reviewed change to `data/raw`.

## Rules used

- Missing stays missing. Nothing is interpolated.
- Series with different definitions are never joined. Where an input is moved a short way with a price index (stress test only), it is flagged.
- Hashes cover our saved extracts, not the publishers' files: pages were read as text and transcribed.
- Working defaults the owner has not confirmed: the peer list, 1984 as the main start year (first year of the household income and expenditure series), and the 30 percent rent line.
