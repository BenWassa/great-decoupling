#!/usr/bin/env python3
"""Check the claim ledger, its number map and the brief. Python standard library only.

  python3 analysis/check_claims.py            exit 0 if everything holds, 1 if not
  python3 analysis/check_claims.py --explain  also print every mapped number

It reads the saved tables in research/*/data/processed. It does not go online, and it does
not judge whether a sentence is fair. That is the job of the reviewer and the owner.
See analysis/README.md for the columns.
"""
from __future__ import annotations
import argparse
import ast
import csv
import operator
import re
import sys
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parent
REPO = ANALYSIS.parent
REVIEW = "research/reviews/2026-12-31-gate-review-3.md"

LEDGER_FIELDS = [
    "claim_id", "claim_text", "type", "direction", "geography", "period",
    "unit_and_population", "metric_definition", "evidence_ids", "primary_sources",
    "retrieved", "confidence", "confidence_reason", "sensitivity",
    "alternative_explanations", "attack_surface", "may_not_say", "planned_use",
    "status", "verdict", "revised"]
VALUE_FIELDS = [
    "claim_id", "n", "kind", "printed", "what", "file", "row_filter", "column",
    "transformation", "decimals"]
TYPES = {"descriptive", "interpretive"}
DIRECTIONS = {"supports", "cuts_against", "depends", "context"}
CONFIDENCE = {"high", "medium", "low"}
STATUSES = {"proposed", "validated", "rejected", "superseded"}
VERDICTS = {"supported", "supported with a limit", "contradicted", "not supported",
            "cannot be checked here"}
KINDS = {"value", "year", "compare", "quoted", "label"}
MAIN_RANGE = (25, 35)

# Words that state a size without a number. They must be written as a mapped number instead.
SIZE_WORDS = re.compile(
    r"\b(half|halved|halves|doubl(?:e|ed|es|ing)|twice|tripl(?:e|ed|es|ing)|two[- ]thirds|"
    r"one[- ]third|a third|a quarter|\w+fold|(?:two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve)\s+(?:of|out of|points?|percent|times))\b", re.I)
CAUSE_WORDS = re.compile(
    r"\b(because|caused?|causes|causing|due to|led to|leads to|driven|drives|drove|"
    r"resulted in|thanks to|forced)\b", re.I)
CHARGED_WORDS = re.compile(
    r"\b(stolen|steal|theft|rigged|loot\w*|plunder\w*|exploit\w*|greed\w*|broken promise|"
    r"betray\w*|robbed|weaponi[sz]ed|crush\w*|soar\w*|plummet\w*|skyrocket\w*|exploded|"
    r"collaps\w*|slashed)\b", re.I)


# ------------------------------------------------------------------ reading
def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows


def fields(path):
    with open(path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def parse_review(text):
    """Evidence IDs that review 3 allows and bars, read from the tables of its section 6."""
    allowed, barred, target = set(), set(), None
    for line in text.splitlines():
        if line.startswith("### May become claims"):
            target = allowed
        elif line.startswith("### May not become claims"):
            target = barred
        elif line.startswith("## ") or line.startswith("### "):
            target = None
        elif target is not None and re.match(r"\| R\d-E\d", line):
            cell = line.split("|")[1]
            pack = re.search(r"R\d", cell).group()
            target.update(f"{pack}-E{n}" for n in re.findall(r"E(\d{3})", cell))
    return allowed, barred


# ------------------------------------------------------------------ numbers in text
NOT_NUMBERS = [
    r"<!--.*?-->", r"<[^>]+>",                    # comments, anchors
    r"\]\([^)]*\)",                               # link targets
    r"`[^`]*`",                                   # code and file names
    r"\bR\d-[A-Z]\d{3}\b(?:\s*(?:to|,|and)\s+E\d{3})*", r"\b[ABCX]\d\d\b",  # IDs
    r"\bR[123]\b", r"#\d+\b",
    r"\b\d{4}-\d{2}-\d{2}\b",                     # full dates
]
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")


def strip_labels(text, labels):
    for phrase in sorted(labels, key=len, reverse=True):
        text = re.sub(r"(?<![\w.])" + re.escape(phrase) + r"(?!\w)", " ", text, flags=re.I)
    return text


def tokens(text, labels=()):
    """Every number in the text, as printed, in order. IDs, dates and labels are taken out."""
    for pattern in NOT_NUMBERS:
        text = re.sub(pattern, " ", text, flags=re.S)
    text = strip_labels(text, labels)
    out = []
    for m in NUMBER.finditer(text):
        before = text[max(0, m.start() - 2):m.start()]
        minus = before[-1:] in ("-", "\u2212") and not before[:-1].isalnum()
        out.append(("-" if minus else "") + m.group())
    return out


def is_year(token):
    return bool(re.fullmatch(r"(19|20)\d\d", token))


def number(token):
    return float(token.replace(",", ""))


# ------------------------------------------------------------------ mapped values
OPS = {"!=": operator.ne, "<=": operator.le, ">=": operator.ge, "=": operator.eq,
       "<": operator.lt, ">": operator.gt}


def match(row, expression):
    for part in [p.strip() for p in expression.split(" & ") if p.strip()]:
        m = re.match(r"([\w]+)\s*(!~|~|!=|<=|>=|=|<|>)\s*(.*)$", part)
        if not m:
            raise ValueError(f"cannot read filter '{part}'")
        col, op, want = m.groups()
        if col not in row:
            raise ValueError(f"no column '{col}'")
        have = row[col]
        if op == "~":
            ok = want in have
        elif op == "!~":
            ok = want not in have
        elif op in ("=", "!="):
            try:
                ok = OPS[op](float(have), float(want))
            except ValueError:
                ok = OPS[op](have, want)
        else:
            if have == "":
                return False
            ok = OPS[op](float(have), float(want))
        if not ok:
            return False
    return True


ARITH = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
         ast.Div: operator.truediv, ast.Pow: operator.pow}


def arithmetic(expression, names):
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.BinOp) and type(node.op) in ARITH:
            return ARITH[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -walk(node.operand)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in names:
            return names[node.id]
        raise ValueError(f"not allowed in a transformation: {expression}")
    return walk(ast.parse(expression, mode="eval"))


class Tables:
    def __init__(self, repo):
        self.repo, self.cache = repo, {}

    def rows(self, name):
        if name not in self.cache:
            self.cache[name] = read_csv(self.repo / name)
        return self.cache[name]


def compute(row, tables):
    """Return the full value behind a printed number.

    row_filter: conditions joined by ' & '. Several cells are separated by ' ;; ' and become
    a, b, c in the transformation. count, min, max, -min and -max work over all rows that match.
    """
    data = tables.rows(row["file"])
    how = row["transformation"].strip()
    if how in ("count", "min", "max", "-min", "-max"):
        hits = [r for r in data if match(r, row["row_filter"])]
        if how == "count":
            return float(len(hits))
        found = [float(r[row["column"]]) for r in hits if r[row["column"]] != ""]
        if not found:
            raise ValueError("no rows match")
        return (min if "min" in how else max)(found) * (-1 if how[0] == "-" else 1)
    filters = row["row_filter"].split(" ;; ")
    columns = row["column"].split(" ;; ")
    size = max(len(filters), len(columns))
    filters = filters * size if len(filters) == 1 else filters
    columns = columns * size if len(columns) == 1 else columns
    if len(filters) != len(columns):
        raise ValueError("filters and columns do not pair up")
    cells = {}
    for name, flt, col in zip("abcdefgh", filters, columns):
        hits = [r for r in data if match(r, flt)]
        if len(hits) != 1:
            raise ValueError(f"filter '{flt}' matches {len(hits)} rows, not 1")
        if hits[0].get(col, "") == "":
            raise ValueError(f"empty cell: {flt}, {col}")
        cells[name] = float(hits[0][col])
    return arithmetic(how, cells)


def rounds_to(value, printed, decimals):
    text = printed.lstrip("-")
    shown = len(text.split(".")[1]) if "." in text else 0
    if shown != max(decimals, 0):
        return False
    return abs(value - number(printed)) <= 0.5 * 10 ** (-decimals) + 1e-7


# ------------------------------------------------------------------ the check
def blocks(markdown):
    """Split the brief into paragraphs, list items, headings and table rows."""
    out, current, start, code = [], [], 1, False
    for i, line in enumerate(markdown.splitlines() + [""], 1):
        if line.startswith("```"):
            code = not code
            continue
        if code:
            continue
        new = not line.strip() or re.match(r"\s*([-*]|\d+\.) |#|\|", line)
        if new and current:
            out.append((start, "\n".join(current)))
            current = []
        if line.strip():
            if not current:
                start = i
            line = re.sub(r"^\s*\d+\. ", "", line)
            current.append(line)
    return [b for b in out if not re.fullmatch(r"[\s|:-]+", b[1])]


LINK = re.compile(r"\[([ABCX]\d\d)\]\(proof-panels\.md#([a-z]\d\d)\)")


def check(repo=REPO, analysis=ANALYSIS, explain=False):
    errors, notes = [], []
    err = errors.append
    ledger_path, values_path = analysis / "claim-ledger.csv", analysis / "claim-values.csv"
    for path, want in ((ledger_path, LEDGER_FIELDS), (values_path, VALUE_FIELDS)):
        if fields(path) != want:
            err(f"{path.name}: columns are not the documented ones")
            return errors, notes
    ledger, values = read_csv(ledger_path), read_csv(values_path)
    allowed, barred = parse_review((repo / REVIEW).read_text(encoding="utf-8"))
    if len(allowed) < 50 or not barred:
        err("review 3: could not read the allowed and barred findings")
    register = "".join((repo / p).read_text(encoding="utf-8") for p in (
        "research/R1/evidence-review.md", "research/R2/findings.md", "research/R3/evidence.md"))

    # labels: names and thresholds that contain a digit but are not results
    labels = []
    for v in values:
        if v["kind"] == "label":
            labels.append(v["printed"])
            if v["claim_id"] != "ALL" or not NUMBER.search(v["printed"]) or not v["what"]:
                err(f"label '{v['printed']}': needs claim_id ALL, a digit and a reason")

    # 1. ledger schema
    ids = [c["claim_id"] for c in ledger]
    for dup in {i for i in ids if ids.count(i) > 1}:
        err(f"{dup}: used twice")
    main = [i for i in ids if i[0] in "ABC"]
    if not MAIN_RANGE[0] <= len(main) <= MAIN_RANGE[1]:
        err(f"{len(main)} claims, expected {MAIN_RANGE[0]} to {MAIN_RANGE[1]}")
    for c in ledger:
        cid = c["claim_id"]
        rejected_set = cid.startswith("X")
        if not re.fullmatch(r"[ABCX]\d\d", cid):
            err(f"{cid}: bad ID")
        for key in LEDGER_FIELDS:
            if not c[key].strip() and key != "verdict":
                err(f"{cid}: {key} is empty")
        for key, options in (("type", TYPES), ("direction", DIRECTIONS),
                             ("confidence", CONFIDENCE), ("status", STATUSES)):
            if c[key] not in options:
                err(f"{cid}: {key} '{c[key]}' is not one of {sorted(options)}")
        if rejected_set != bool(c["verdict"]) or (c["verdict"] and c["verdict"] not in VERDICTS):
            err(f"{cid}: verdict '{c['verdict']}' (X rows need one, others none)")
        if c["status"] == "rejected" and not rejected_set and "Rejected:" not in c["revised"]:
            err(f"{cid}: rejected without a reason in 'revised'")
        if c["status"] == "superseded" and not re.search(r"\b[ABC]\d\d\b", c["planned_use"]):
            err(f"{cid}: superseded, but planned_use does not name the claim to use")
        for named in re.findall(r"\b[ABCX]\d\d\b", " ".join(c.values())):
            if named not in ids:
                err(f"{cid}: names {named}, which is not in the ledger")
        # 2. evidence
        for e in [x.strip() for x in c["evidence_ids"].split(";")]:
            if not re.fullmatch(r"R[123]-E\d{3}", e):
                err(f"{cid}: bad evidence ID '{e}'")
            elif e in barred:
                err(f"{cid}: {e} is barred by review 3")
            elif e not in allowed:
                err(f"{cid}: {e} is not in review 3's allowed list")
            elif e not in register:
                err(f"{cid}: {e} not found in the packs")
        # 3. raw files named as sources
        named = re.findall(r"\[(R[123]):([^\]]+)\]", c["primary_sources"])
        if not named:
            err(f"{cid}: primary_sources names no saved file")
        for pack, names in named:
            for name in names.split(","):
                if not list((repo / "research" / pack / "data/raw").glob(name.strip())):
                    err(f"{cid}: no raw file {pack}:{name.strip()}")
        # 4. wording
        text = c["claim_text"]
        if "\u2014" in " ".join(c.values()):
            err(f"{cid}: em dash")
        if not rejected_set:
            for pattern, name in ((CAUSE_WORDS, "cause"), (CHARGED_WORDS, "charged"),
                                  (SIZE_WORDS, "size")):
                m = pattern.search(strip_labels(text, labels))
                if m:
                    err(f"{cid}: {name} word '{m.group()}' in the claim text")

    # 5. every number in a claim text is mapped, in order, and rounds to what is printed
    tables, by_claim = Tables(repo), {}
    for v in values:
        by_claim.setdefault(v["claim_id"], []).append(v)
    for cid in by_claim:
        if cid not in ids and cid not in ("ALL", "BRIEF"):
            err(f"claim-values: {cid} is not in the ledger")
    printed_by, years_by = {}, {}
    for cid, rows in by_claim.items():
        for v in rows:
            where = f"{cid} #{v['n']} '{v['printed']}'"
            if v["kind"] not in KINDS:
                err(f"{where}: kind '{v['kind']}'")
            if v["kind"] == "quoted":
                if not cid.startswith("X"):
                    err(f"{where}: only X rows may quote a number without a table")
                if not (repo / v["file"]).exists():
                    err(f"{where}: no file {v['file']}")
            if v["kind"] in ("value", "year", "compare"):
                if not re.fullmatch(r"research/R[123]/data/processed/[\w.-]+\.csv", v["file"]) \
                        and not (cid == "BRIEF" and v["file"].startswith("analysis/")):
                    err(f"{where}: '{v['file']}' is not a processed table")
                    continue
                try:
                    value = compute(v, tables)
                except (ValueError, KeyError, OSError, ZeroDivisionError) as problem:
                    err(f"{where}: {problem}")
                    continue
                if not rounds_to(value, v["printed"], int(v["decimals"])):
                    err(f"{where}: the table gives {value:.4f}")
                if explain:
                    print(f"{cid:5} {v['printed']:>8}  {value:12.4f}  {v['what']}")
    for c in ledger:
        cid = c["claim_id"]
        rows = by_claim.get(cid, [])
        found = tokens(c["claim_text"], labels)
        in_text = [v["printed"] for v in sorted(rows, key=lambda v: int(v["n"]))
                   if v["kind"] in ("value", "quoted")]
        have = [t for t in found if not is_year(t)]
        if have != in_text:
            for t in have:
                if have.count(t) > in_text.count(t):
                    err(f"{cid}: '{t}' in the claim text has no mapping")
            for t in in_text:
                if in_text.count(t) > have.count(t):
                    err(f"{cid}: mapped '{t}' is not in the claim text")
            if sorted(have) == sorted(in_text):
                err(f"{cid}: numbers are mapped in a different order than the text: {have} / {in_text}")
        year_values = [v["printed"] for v in rows if v["kind"] == "year"]
        known = set(re.findall(r"\b(?:19|20)\d\d", c["period"])) | set(year_values)
        for v in rows:  # years used to look a number up in its table
            if v["kind"] in ("value", "compare"):
                known |= set(re.findall(r"\b(?:19|20)\d\d\b", v["row_filter"]))
        for t in found:
            if is_year(t) and t not in known:
                err(f"{cid}: year {t} is not in 'period' or in a row filter, and not mapped")
        for t in year_values:
            if t not in found:
                err(f"{cid}: mapped year {t} is not in the claim text")
        printed_by[cid] = {v["printed"].lstrip("-") for v in rows if v["kind"] != "label"}
        years_by[cid] = known | {t for t in found if is_year(t)}
        for key in ("confidence_reason", "sensitivity", "alternative_explanations", "attack_surface"):
            for t in tokens(c[key], labels):
                # years are left alone here: they date a method change, not a result
                if t.lstrip("-") not in printed_by[cid] and not is_year(t):
                    err(f"{cid}: '{t}' in {key} is not a mapped number of this claim")

    # 6. the brief
    brief_path = analysis / "brief.md"
    text = brief_path.read_text(encoding="utf-8") if brief_path.exists() else ""
    if not text.strip():
        err("brief.md is missing or empty")
    own = {v["printed"] for v in by_claim.get("BRIEF", [])}
    used_own, cited = set(), set()
    for line, block in blocks(text):
        links = LINK.findall(block)
        for shown, anchor in links:
            cited.add(shown)
            if shown.lower() != anchor:
                err(f"brief line {line}: {shown} links to #{anchor}")
            if shown not in ids:
                err(f"brief line {line}: {shown} is not in the ledger")
            elif shown.startswith("X"):
                err(f"brief line {line}: {shown} is a rejected-list row and cannot be cited as a finding")
        for bare in re.findall(r"(?<!\[)\b[ABC]\d\d\b(?!\])", re.sub(r"\]\([^)]*\)", "]", block)):
            err(f"brief line {line}: {bare} is not linked to its proof panel")
        good = set().union(*[printed_by.get(s, set()) for s, _ in links]) if links else set()
        years = set().union(*[years_by.get(s, set()) for s, _ in links]) if links else set()
        for t in tokens(block, labels):
            bare = t.lstrip("-")
            if bare in good or t in years:
                continue
            if t in own:
                used_own.add(t)
                continue
            err(f"brief line {line}: '{t}' does not belong to a claim linked in the same paragraph")
        for pattern, name in ((CHARGED_WORDS, "charged"), (SIZE_WORDS, "size")):
            m = pattern.search(strip_labels(re.sub(r"\]\([^)]*\)", "]", block), labels))
            if m:
                err(f"brief line {line}: {name} word '{m.group()}'")
        if "\u2014" in block:
            err(f"brief line {line}: em dash")
    for t in sorted(own - used_own):
        err(f"claim-values: BRIEF number '{t}' is not used in the brief")
    for target in re.findall(r"\]\(([^)#]+?)(?:#[^)]*)?\)", text):
        if not target.startswith("http") and not (repo / "analysis" / target).exists() \
                and not (analysis / target).exists():
            err(f"brief: link to missing file {target}")
    if "What this does NOT claim" not in text:
        err("brief: the section 'What this does NOT claim' is missing")

    # 7. proof panels are the generated ones
    import build_proof_panels
    panels = analysis / "proof-panels.md"
    want = build_proof_panels.build(repo, analysis) if not errors else None
    if want is not None and (not panels.exists() or panels.read_text(encoding="utf-8") != want):
        err("proof-panels.md is out of date: run python3 analysis/build_proof_panels.py")

    from collections import Counter
    mapped = [v for v in values if v["kind"] in ("value", "year", "compare")]
    notes.append(f"{len(main)} claims and {len(ids) - len(main)} listed wordings, "
                 f"{len(mapped)} numbers recomputed from saved tables")
    for key in ("direction", "confidence", "status"):
        counts = Counter(c[key] for c in ledger if c["claim_id"][0] != "X")
        notes.append(f"{key}: " + ", ".join(f"{k} {n}" for k, n in sorted(counts.items())))
    notes.append("listed wordings: " + ", ".join(
        f"{k} {n}" for k, n in sorted(Counter(c["verdict"] for c in ledger if c["verdict"]).items())))
    notes.append(f"brief: {len(cited)} claims cited"
                 + (f", not cited: {', '.join(sorted(set(main) - cited))}" if set(main) - cited else ""))
    return errors, notes


def main_cli():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--explain", action="store_true", help="print every mapped number")
    errors, notes = check(explain=parser.parse_args().explain)
    for line in notes:
        print(line)
    if errors:
        print(f"FAILED: {len(errors)} problems")
        for e in errors:
            print("  " + e)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ANALYSIS))
    sys.exit(main_cli())
