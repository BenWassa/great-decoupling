# Analysis: claim ledger and brief

| File | What it is | Edited by |
| --- | --- | --- |
| [claim-ledger.csv](claim-ledger.csv) | **The authority.** One row for each claim, with its approved wording | Hand |
| [claim-values.csv](claim-values.csv) | Where every number comes from: file, rows, column, step, rounding | Hand |
| [brief.md](brief.md) | The brief. Unpublished, awaits the owner's reading | Hand |
| [proof-panels.md](proof-panels.md) | One panel for each claim the brief uses | Script only |
| [check_claims.py](check_claims.py) | The check | |
| [build_proof_panels.py](build_proof_panels.py) | Writes the panels | |
| [test_check_claims.py](test_check_claims.py) | Damages copies of the files and expects the check to fail | |

`narrative.md` and `notes.md` are still empty.

## Run it

From the repository root. Python 3, no packages, no network.

```sh
python3 analysis/check_claims.py             # PASS, or a list of problems and exit code 1
python3 analysis/check_claims.py --explain   # also prints every number with its full value
python3 -m unittest discover -s analysis -p 'test_*.py' -v
```

**What it checks**

- Columns are complete, IDs are unique, and options are from the lists below.
- Evidence IDs exist in the packs, and [review 3](../research/reviews/2026-12-31-gate-review-3.md) allows them. It reads the lists from the review itself.
- Every number in a claim is mapped, in order, to a table in `research/*/data/processed`, and the value rounds to what is printed.
- Every number in the brief belongs to a claim linked in the same paragraph, list item or table row.
- No cause words or charged words in a claim, no size given in words ("doubled") that would escape the map, no em dashes.
- The panels match the ledger.

**What it cannot check**

- Whether a sentence is fair, or whether the right rows were chosen. A reviewer must.
- Whether a brief sentence attaches a claim's number to the right thing, if both numbers belong to that claim.
- Whether the saved tables match the publishers. The packs log a second read of each file, and their hashes cover our extracts only.

## Ledger columns

| Column | Meaning |
| --- | --- |
| claim_id | `A` pay and productivity, `B` households, `C` distribution, `X` tempting or old wordings that were tested. Never reused, even after a claim is dropped |
| claim_text | The approved wording, one or two sentences. Reuse it whole. Its limits are part of it |
| type | descriptive (a measurement) or interpretive (a reading of one). Causal claims are not allowed: no pack has the design for one |
| direction | supports, cuts_against, depends, or context: how the claim bears on the idea that pay, household costs or income shares split from productivity. For `X` rows, which way the wording leans |
| geography, period, unit_and_population, metric_definition | What was measured, for whom, when, and how |
| evidence_ids | Findings in the packs, such as R1-E001 |
| primary_sources | Publisher and series, then the saved raw files in square brackets |
| retrieved | Page stamps of those files, first to last |
| confidence, confidence_reason | high, medium or low, and why in one line. High: official data and a stable sign. Medium: a construction, a model or a short series is involved. Low: contested, modelled by us, or not significant |
| sensitivity | What moves the answer |
| alternative_explanations | Other readings that these data cannot rule out. Not tested here |
| attack_surface | What a critic will say |
| may_not_say | The tempting wrong version |
| planned_use | Where the claim is used. For `X` rows, the claim to use instead |
| status | proposed, validated, rejected, or superseded (a sound point, but use the named claim's wording) |
| verdict | `X` rows only, see below |
| revised | Date and reason of each change, newest first |

**Verdicts for `X` rows:** supported, supported with a limit, contradicted (a saved series says otherwise), not supported (the packs do not bear it out), cannot be checked here. A row marked proposed and "cannot be checked here" is neither accepted nor rejected, and may not be used.

- X01 to X06 are formulations people will reach for. X07 to X21 are the statements on the [old infographic](../visuals/components/infographi_v1.png).
- X09 also compares with the Frydman and Saks series, which review 3 does not allow as a claim. It is used there only to test the old number.

## Value columns

| Column | Meaning |
| --- | --- |
| claim_id, n | The claim, and the position of the number in its text. `BRIEF` rows are counts of ledger rows. `ALL` rows are labels |
| kind | value (in the text), year (a year that is itself a result), compare (beside the text: sensitivity, or the figure an `X` row is tested against), quoted (a number from the old infographic), label (a name or definition that contains a digit, such as "top 1%", with the reason) |
| printed, decimals | The number as printed, and its rounding |
| what | What it is, in plain words |
| file, row_filter, column | Where it is. Conditions are joined by `&`. `~` means contains, `!~` does not contain. `;;` separates two cells, which become `a` and `b` |
| transformation | `a` as saved, `-a` sign turned round, arithmetic on `a` and `b`, or count, min, max, -min, -max over all matching rows |

## Change a claim

1. Edit the row in `claim-ledger.csv`. Keep the ID. Add a line to `revised`, and set `status` back to proposed.
2. Edit its rows in `claim-values.csv`, in the order the numbers appear.
3. Search `brief.md` for the ID and bring the text into line.
4. Run `python3 analysis/build_proof_panels.py`, then the check and the tests.
5. A second reader, not the author, sets the status to validated or rejected.

To drop a claim, set `status` to rejected and write "Rejected:" and the reason in `revised`. Do not delete the row.

New evidence comes in through a pack and a review first. The check refuses findings that review 3 did not allow.

## Numbers left out on purpose

These findings may become claims, but their figures are only in raw extracts, not in a processed table: the share of renters above 30 percent of income (R2-E010), the average federal tax rates by income group (R3-E022, used in C11 without its rates), and out-of-pocket health spending (R2-E015). A pack would have to add them to a processed table first.
