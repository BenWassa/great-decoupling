# Methodology

Scope, definitions and data rules that R1, R2 and R3 all follow. Each run keeps its own detailed methods in `research/Rn/`.

## Decisions

The repository owner accepted the recommended option on all five on **December 31, 2026**. The issues stay open for him to close.

| Issue | Decision | Option |
| --- | --- | --- |
| [#1](https://github.com/BenWassa/great-decoupling/issues/1) Geography and time | United States first, plus a few peer countries as context | B |
| [#2](https://github.com/BenWassa/great-decoupling/issues/2) "Middle class" | Several stated definitions side by side, never one authoritative line | B |
| [#3](https://github.com/BenWassa/great-decoupling/issues/3) Release order | Technical brief first, and only after the evidence gate passes | B |
| [#4](https://github.com/BenWassa/great-decoupling/issues/4) Website v1 | Separate, linked, static pages | A |
| [#5](https://github.com/BenWassa/great-decoupling/issues/5) Data refresh | Dated, audited snapshots with a check script | A |

### Working defaults, not yet confirmed by the owner

The issues also ask smaller questions that his answer did not cover. These defaults let the work continue. Any of them can be changed.

- **Peer countries (#1):** Canada, France, Germany, Japan and the United Kingdom, each only where a comparable official series exists.
- **Weak evidence (#3):** a claim that fails review is dropped or carries its caveat. It is never softened into the text without one.
- **Preview (#3):** nothing is published. Whether a preview is public or private is still open.
- **Prototype infographic (#4):** not evidence, and not an interim exhibit.
- **Corrections (#5):** a corrected number gets a new dated snapshot and a line in the change log. Old snapshots are kept.

## Geography and time (#1)

- Use the longest comparable range each measure has. State the range every time.
- Never join two incompatible series into one line. Show both, and name the break.
- A series that starts late is reported from its own start. It is not extended backwards, and it is compared with others only over the years they share.
- 1973 is a hypothesis to test. No break year is assumed. Report the full range of candidate years and how the result moves with the start year.
- Peer figures are context. They are used only when numerator, denominator, coverage and deflator match closely enough to say so.

## Units and definitions (#2)

| Term | Meaning here | Do not confuse with |
| --- | --- | --- |
| Typical worker | The worker at the median of a stated earnings distribution (for example, full-time wage and salary workers) | The average worker. BLS hourly compensation is a mean |
| Compensation | Wages and salaries plus employer-paid benefits | Wages alone |
| Household | Everyone in a housing unit | A family (related people) or a worker |
| Middle of the income distribution | Either the median household, or the middle fifth, or a stated band such as two thirds to double the median. The one in use is named each time | A single "middle class" |
| Household viability | What is left after stated costs, for a stated household, in a stated year and place | A claim about how families feel |

- Workers, earners, families and households are never swapped for one another.
- Household-size adjustment is stated wherever incomes of different-sized households are compared.
- Nominal and real values are kept in separate columns. Every real value names its price index and base year.
- Consumer prices (CPI-U, R-CPI-U-RS, PCE) answer what pay can buy. Output prices answer what labour costs the producer. Both are shown where the choice changes the answer.

## Data snapshots (#5)

1. Source order: the agency that produces the series, then an official redistributor (for example FRED), then peer-reviewed work, then research organizations. Copies of unknown origin are not used.
2. Raw extracts live in `research/Rn/data/raw/` and are never edited by hand after capture. Derived tables live in `research/Rn/data/processed/` and are rebuilt by script.
3. Every raw file has a manifest row: publisher, address, series or table ID, units, vintage, retrieval date, how it was captured, and a SHA-256 hash.
4. A hash proves that the saved extract has not changed. If the extract was captured from a web page and not downloaded as the publisher's own file, the manifest says so, because the hash then says nothing about the publisher's bytes.
5. Every extract is checked a second time against the source or an independent table, and the check is logged.
6. A missing value stays missing. No interpolation.
7. Checks run offline with the Python standard library.

## Release gate (#3)

- [ ] R1, R2 and R3 each pass independent review ([#11](https://github.com/BenWassa/great-decoupling/issues/11))
- [ ] Claim ledger exists, and every number in it traces to a saved source ([#12](https://github.com/BenWassa/great-decoupling/issues/12))
- [ ] Every number in the brief carries a ledger ID ([#14](https://github.com/BenWassa/great-decoupling/issues/14))
- [ ] Skeptical review of the brief is recorded
- [ ] Owner has read the brief and signed off
- [ ] Owner has chosen a licence ([#19](https://github.com/BenWassa/great-decoupling/issues/19))

The narrative and the visual layer pass their own checks later.

## Website v1 (#4)

Three linked static pages under `docs/`: brief, narrative, visual. Each number links to its claim and source. The pages must work on a phone, with a keyboard, and without JavaScript. The single scroll with a depth toggle waits until the evidence is stable.

## Change log

| Date | Change |
| --- | --- |
| 2026-12-31 | First version. Records decisions #1 to #5 |
