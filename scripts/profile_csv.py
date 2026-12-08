#!/usr/bin/env python3
"""Profile a CSV file before you load it anywhere.

Usage (from the project root):
    pip install duckdb
    python scripts/profile_csv.py data/raw/your_file.csv
    python scripts/profile_csv.py data/raw/your_file.csv --out docs/profile_your_file.md

What it reports:
  - row count and column count
  - for every column: how many values are empty, how many are distinct, min and max,
    and what share of the values look like whole numbers, decimals or dates
  - candidate keys (columns where every non-empty value is unique)
  - fully duplicated rows

Everything is read as text on purpose, so a messy file never fails to load.
Nothing is changed and nothing leaves your computer.
"""
import argparse
import sys

try:
    import duckdb
except ImportError:
    sys.exit("duckdb is not installed. Run:  pip install duckdb")


def q(name: str) -> str:
    """Quote a column name safely for SQL."""
    return '"' + name.replace('"', '""') + '"'


def main() -> None:
    ap = argparse.ArgumentParser(description="Profile a CSV file.")
    ap.add_argument("csv", help="path to the CSV file")
    ap.add_argument("--out", help="also write the report to this markdown file")
    ap.add_argument("--delim", default=None, help="delimiter if auto-detect fails (for example ';')")
    a = ap.parse_args()

    con = duckdb.connect()
    opts = "all_varchar=true, sample_size=-1, header=true, ignore_errors=true"
    if a.delim:
        opts += f", delim='{a.delim}'"
    path = a.csv.replace("'", "''")
    con.execute(f"CREATE TABLE t AS SELECT * FROM read_csv('{path}', {opts})")

    cols = [r[0] for r in con.execute("DESCRIBE t").fetchall()]
    n = con.execute("SELECT count(*) FROM t").fetchone()[0]

    out = []
    out.append(f"# Profile: {a.csv}\n")
    out.append(f"- Rows: **{n:,}**")
    out.append(f"- Columns: **{len(cols)}**")

    dup = con.execute(
        f"SELECT count(*) FROM (SELECT {', '.join(q(c) for c in cols)}, count(*) c FROM t "
        f"GROUP BY ALL HAVING c > 1)"
    ).fetchone()[0]
    out.append(f"- Fully duplicated row groups: **{dup:,}**\n")

    out.append("| Column | Empty | Empty % | Distinct | Min | Max | Looks like |")
    out.append("|---|---:|---:|---:|---|---|---|")

    keys = []
    for c in cols:
        qc = q(c)
        empty, distinct, mn, mx, ints, decs, dates = con.execute(
            f"""SELECT
                  count(*) FILTER (WHERE {qc} IS NULL OR trim({qc}) = ''),
                  count(DISTINCT nullif(trim({qc}), '')),
                  min(nullif(trim({qc}), '')),
                  max(nullif(trim({qc}), '')),
                  count(*) FILTER (WHERE regexp_matches(trim({qc}), '^[+-]?[0-9]+$')),
                  count(*) FILTER (WHERE try_cast({qc} AS DOUBLE) IS NOT NULL),
                  count(*) FILTER (WHERE try_cast({qc} AS TIMESTAMP) IS NOT NULL)
                FROM t"""
        ).fetchone()
        filled = n - empty
        kind = "text"
        if filled:
            if ints == filled:
                kind = "whole number"
            elif decs == filled:
                kind = "decimal"
            elif dates == filled:
                kind = "date/time"
            elif decs / filled > 0.9:
                kind = "mostly numbers (check the rest)"
            elif dates / filled > 0.9:
                kind = "mostly dates (check the rest)"
        if kind in ("whole number", "decimal"):
            mn, mx = con.execute(
                f"SELECT min(try_cast({qc} AS DOUBLE)), max(try_cast({qc} AS DOUBLE)) FROM t"
            ).fetchone()
            mn = f"{mn:g}"
            mx = f"{mx:g}"
        if filled and distinct == filled:
            keys.append(c)
        short = lambda v: "" if v is None else (v if len(str(v)) <= 24 else str(v)[:21] + "...")
        pct = f"{(empty / n * 100):.1f}" if n else "0"
        out.append(
            f"| {c} | {empty:,} | {pct} | {distinct:,} | {short(mn)} | {short(mx)} | {kind} |"
        )

    out.append("")
    if keys:
        out.append("**Candidate keys** (every non-empty value is unique; decimals such as coordinates can look unique by accident): " + ", ".join(keys))
    else:
        out.append("**Candidate keys:** none found. You may need a composite key.")
    out.append(
        "\nNext: read the empty %, the min and max, and the 'looks like' column. "
        "Anything surprising goes into docs/data-quality-log.md."
    )

    text = "\n".join(out)
    print(text)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"\nSaved to {a.out}")


if __name__ == "__main__":
    main()
