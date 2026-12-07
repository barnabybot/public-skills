"""Layout geometry and pixel width checks for render-graph.py."""

import sys

LEFT, RIGHT = 160, 1180
FULL = RIGHT - LEFT
GAP_N, GAP_W = 12, 30
ROW_GAP, BAND_GAP = 38, 46
SPANS = {"full": FULL, "wide": 680, "mid": 480}
STAGE_CHAR_W = 7.7
TEXT_KEYS = ("label", "sub", "note", "note2")
MAXLEN_DEFAULT = 46

_METRIC_CHARS = "".join(chr(i) for i in range(32, 127)) + "·×–—→−"

_W_REGULAR = (
    0.2778, 0.2778, 0.3550, 0.5562, 0.5562, 0.8892, 0.6670, 0.1909, 0.3330, 0.3330,
    0.3892, 0.5840, 0.2778, 0.3330, 0.2778, 0.2778, 0.5562, 0.5562, 0.5562, 0.5562,
    0.5562, 0.5562, 0.5562, 0.5562, 0.5562, 0.5562, 0.2778, 0.2778, 0.5840, 0.5840,
    0.5840, 0.5562, 1.0151, 0.6670, 0.6670, 0.7222, 0.7222, 0.6670, 0.6108, 0.7778,
    0.7222, 0.2778, 0.5000, 0.6670, 0.5562, 0.8330, 0.7222, 0.7778, 0.6670, 0.7778,
    0.7222, 0.6670, 0.6108, 0.7222, 0.6670, 0.9438, 0.6670, 0.6670, 0.6108, 0.2778,
    0.2778, 0.2778, 0.4692, 0.5562, 0.3330, 0.5562, 0.5562, 0.5000, 0.5562, 0.5562,
    0.2778, 0.5562, 0.5562, 0.2222, 0.2222, 0.5000, 0.2222, 0.8330, 0.5562, 0.5562,
    0.5562, 0.5562, 0.3330, 0.5000, 0.2778, 0.5562, 0.5000, 0.7222, 0.5000, 0.5000,
    0.5000, 0.3340, 0.2598, 0.3340, 0.5840, 0.2778, 0.5840, 0.5562, 1.0000, 1.0000,
    0.5840,
)
_W_SEMIBOLD = (
    0.2778, 0.3330, 0.4741, 0.5562, 0.5562, 0.8892, 0.7222, 0.2378, 0.3330, 0.3330,
    0.3892, 0.5840, 0.2778, 0.3330, 0.2778, 0.2778, 0.5562, 0.5562, 0.5562, 0.5562,
    0.5562, 0.5562, 0.5562, 0.5562, 0.5562, 0.5562, 0.3330, 0.3330, 0.5840, 0.5840,
    0.5840, 0.6108, 0.9751, 0.7222, 0.7222, 0.7222, 0.7222, 0.6670, 0.6108, 0.7778,
    0.7222, 0.2778, 0.5562, 0.7222, 0.6108, 0.8330, 0.7222, 0.7778, 0.6670, 0.7778,
    0.7222, 0.6670, 0.6108, 0.7222, 0.6670, 0.9438, 0.6670, 0.6670, 0.6108, 0.3330,
    0.2778, 0.3330, 0.5840, 0.5562, 0.3330, 0.5562, 0.6108, 0.5562, 0.6108, 0.5562,
    0.3330, 0.6108, 0.6108, 0.2778, 0.2778, 0.5562, 0.2778, 0.8892, 0.6108, 0.6108,
    0.6108, 0.6108, 0.3892, 0.5562, 0.3330, 0.6108, 0.5562, 0.7778, 0.5562, 0.5562,
    0.5000, 0.3892, 0.2798, 0.3892, 0.5840, 0.2778, 0.5840, 0.5562, 1.0000, 1.0000,
    0.5840,
)
if not len(_METRIC_CHARS) == len(_W_REGULAR) == len(_W_SEMIBOLD):   # pragma: no cover
    sys.exit("render-graph: the advance-width tables are out of step with _METRIC_CHARS")

SANS_REGULAR = dict(zip(_METRIC_CHARS, _W_REGULAR))
SANS_SEMIBOLD = dict(zip(_METRIC_CHARS, _W_SEMIBOLD))
MONO_ADVANCE = 0.6021
UNMEASURED = 0.62

TEXT_METRICS = {
    "label": (SANS_SEMIBOLD, 14.5),
    "sub":   (None,          12.0),
    "note":  (SANS_REGULAR,  11.5),
    "note2": (SANS_REGULAR,  11.5),
}
MARGIN_PX = 8
FRONTIER_PILL_PX = 80


def row_boxes(nodes):
    """Return [(x, w)] for one row, centred on the band."""
    n = len(nodes)
    if n == 1:
        w = SPANS.get(nodes[0].get("span", "mid"), SPANS["mid"])
        return [((LEFT + RIGHT - w) // 2, w)]
    gap = GAP_N if n >= 4 else GAP_W
    w = (FULL - gap * (n - 1)) // n
    return [(LEFT + i * (w + gap), w) for i in range(n)]


def row_height(nodes):
    return 40 + 19 * max(len([k for k in ("sub", "note", "note2") if nd.get(k)]) for nd in nodes)


def text_px(s, key):
    """Estimated rendered width of one node text row, in px."""
    table, size = TEXT_METRICS[key]
    if table is None:
        return len(s) * MONO_ADVANCE * size
    return sum(table.get(c, UNMEASURED) for c in s) * size


def check_lengths(layout, maxlen, on_fail="warn", permissive=False, frontier_ids=None,
                  error_cls=SystemExit, model_builder=None):
    """Catch node text that would overflow its own box. Returns the warnings."""
    if frontier_ids is None:
        if model_builder is not None:
            model = model_builder({"layout": layout})
            frontier_ids = {
                nid for nid, rec in model["nodes"].items() if rec.get("is_frontier")
            }
        else:
            frontier_ids = set()
    over, long = [], []
    for band in layout:
        for row in band["rows"]:
            for nd, (_x, box_w) in zip(row, row_boxes(row)):
                nid = str(nd.get("id") or "")
                is_frontier = (
                    nid in frontier_ids
                    if nid
                    else (nd.get("status") == "ready" and not nd.get("dependencies"))
                )
                for key in TEXT_METRICS:
                    if not nd.get(key):
                        continue
                    budget = box_w - MARGIN_PX
                    if key == "label" and is_frontier:
                        budget -= FRONTIER_PILL_PX
                    s = str(nd[key])
                    px = text_px(s, key)
                    if px > budget:
                        over.append((nd.get("label", "?"), key, px, budget, s))
                    if maxlen and key != "label" and len(s) > maxlen:
                        long.append((nd.get("label", "?"), key, len(s), s))
    if long and not permissive:
        raise error_cls(
            f"node text overflows the house cap (meta.maxlen = {maxlen} chars):\n"
            + "\n".join(f"    {lab:<34} {k:<5} {n:>3}  {v!r}" for lab, k, n, v in long)
            + "\n  Nothing was written.")
    if not over:
        return []
    msg = (f"node text would overflow its box ({len(over)} row(s)):\n" + "\n".join(
        f"    {lab:<34} {k:<5} {px:6.1f}px into {bud:.0f}px  {v!r}"
        for lab, k, px, bud, v in over))
    if on_fail == "break" and not permissive:
        raise error_cls(msg + "\n  Nothing was written.")
    return [msg]
