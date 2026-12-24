# -*- coding: utf-8 -*-
"""Shared helpers for the E19 document generators (markdown rendering, loading)."""
import glob, hashlib, io, json, os
import numpy as np
import pandas as pd


def md(df, cols=None, headers=None, fmt=None, align=None):
    """Render a DataFrame as a GitHub-flavoured markdown table."""
    d = df if cols is None else df[cols]
    cols = list(d.columns)
    headers = headers or cols
    fmt = fmt or {}

    def cell(c, v):
        if pd.isna(v):
            return ""
        f = fmt.get(c)
        if f is None:
            return str(v)
        if callable(f):
            return f(v)
        try:
            return format(v, f)
        except (TypeError, ValueError):
            return str(v)

    out = ["| " + " | ".join(str(h) for h in headers) + " |"]
    al = align or {}
    out.append("|" + "|".join((":---:" if al.get(c) == "c" else ("---:" if al.get(c, "r") == "r" else ":---"))
                              for c in cols) + "|")
    for _i, r in d.iterrows():
        out.append("| " + " | ".join(cell(c, r[c]) for c in cols) + " |")
    return "\n".join(out)


def signed(n=4):
    return lambda v: ("%+." + str(n) + "f") % v


def plain(n=4):
    return lambda v: ("%." + str(n) + "f") % v


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load_tables(T):
    out = {}
    for fp in glob.glob(os.path.join(T, "*.csv")):
        out[os.path.basename(fp)] = pd.read_csv(fp)
    return out


def write(path, text):
    io.open(path, 'w', encoding='utf-8', newline='\r\n').write(text)
    print("  wrote %-34s %7d bytes" % (os.path.basename(path), len(text.encode('utf-8'))))
