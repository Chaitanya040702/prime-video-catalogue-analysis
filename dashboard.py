"""Turn a cleaned table into one self-contained interactive HTML dashboard."""
import json
from pathlib import Path

import pandas as pd


def _encode(col):
    """Store text as numbers pointing to a list of labels, to keep the file small."""
    multi = isinstance(col.iloc[0], list)
    if isinstance(col.dtype, pd.CategoricalDtype):
        labels = list(col.cat.categories)
    else:
        labels = sorted(set(col.explode() if multi else col), key=str)
    pos = {v: i for i, v in enumerate(labels)}
    return {"v": [str(v) for v in labels], "c": [[pos[v] for v in x] if multi else pos[x] for x in col]}


def build(df, dims, nums, cfg, out):
    data = {"cfg": cfg, "n": len(df), "dims": {d: _encode(df[d]) for d in dims},
            "nums": {k: [None if pd.isna(v) else round(float(v), 2) for v in df[k]] for k in nums}}
    html = (Path(__file__).parent / "dashboard_template.html").read_text(encoding="utf-8")
    text = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    Path(out).write_text(html.replace("__TITLE__", cfg["title"]).replace("__DATA__", text), encoding="utf-8")
