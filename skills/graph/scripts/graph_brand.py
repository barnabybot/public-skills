"""Resolve editorial brand tokens for standalone graph HTML renders."""

import pathlib

EDITORIAL_TOKENS = {
    "light": {
        "paper": "#FFFFF8",
        "surface": "#FFFFFF",
        "subtle": "#F7F7F7",
        "code-bg": "#F4F4F2",
        "ink": "#1A1A1A",
        "ink-strong": "#000000",
        "muted": "#5E6268",
        "soft": "#6B6B6B",
        "line": "#E6E4E1",
        "line-s": "#C9C9C4",
        "accent": "#D43F37",
        "accent-text": "#C82118",
        "accent-tint": "#FDEEED",
        "primary": "#3E4E54",
        "primary-fg": "#F2F2EF",
        "ring": "#D43F37",
        "ok": "#2B5B44",
        "ok-bg": "#EFF5F1",
        "ok-line": "#9BBBAE",
        "info": "#3E4E54",
        "info-bg": "#EEF1F2",
        "info-line": "#A3B1B6",
        "run": "#3E4E54",
        "run-bg": "#EEF1F2",
        "run-line": "#3E4E54",
        "warn": "#816739",
        "warn-bg": "#F8F2E4",
        "warn-line": "#C5AF86",
        "err": "#C82118",
        "err-bg": "#FDEEED",
        "err-line": "#E8483F",
        "blk": "#4A4F57",
        "blk-bg": "#F1F1EE",
        "blk-line": "#B5B5B0",
        "serif": "'ET Book', 'Source Serif 4', Georgia, 'Times New Roman', serif",
        "font": "'Meta Pro', 'Mona Sans', 'Helvetica Neue', system-ui, sans-serif",
        "mono": "'JetBrains Mono', 'IBM Plex Mono', ui-monospace, Menlo, monospace",
        "radius": "2px",
    },
    "dark": {
        "paper": "#121212",
        "surface": "#1A1A19",
        "subtle": "#161615",
        "code-bg": "#181817",
        "ink": "#EDEDED",
        "ink-strong": "#FFFFFF",
        "muted": "#A0A0A0",
        "soft": "#8A8A8A",
        "line": "rgba(237, 237, 237, 0.14)",
        "line-s": "rgba(237, 237, 237, 0.28)",
        "accent": "#F1A49E",
        "accent-text": "#F1A49E",
        "accent-tint": "rgba(241, 164, 158, 0.12)",
        "primary": "#EDEDED",
        "primary-fg": "#121212",
        "ring": "#F1A49E",
        "ok": "#4ADE80",
        "ok-bg": "rgba(74, 222, 128, 0.10)",
        "ok-line": "#2D6A49",
        "info": "#C9D2DA",
        "info-bg": "rgba(201, 210, 218, 0.10)",
        "info-line": "#7E8C99",
        "run": "#C9D2DA",
        "run-bg": "rgba(201, 210, 218, 0.12)",
        "run-line": "#C9D2DA",
        "warn": "#D9B45A",
        "warn-bg": "#231E15",
        "warn-line": "#D4A574",
        "err": "#F1A49E",
        "err-bg": "rgba(232, 72, 63, 0.14)",
        "err-line": "#E8483F",
        "blk": "#C4C4C4",
        "blk-bg": "rgba(196, 196, 196, 0.08)",
        "blk-line": "#8A8A8A",
    },
}


def resolve_brand(brand_name="editorial"):
    slug = str(brand_name or "editorial").strip().lower()
    if not slug:
        slug = "editorial"
    base = {k: dict(v) for k, v in EDITORIAL_TOKENS.items()}
    return {
        "brand": slug,
        "source": "editorial",
        "light": base["light"],
        "dark": base["dark"],
    }


def brand_css_block(brand_name="editorial"):
    resolved = resolve_brand(brand_name)
    light_vars = "".join(f"--g-{k}:{v};" for k, v in resolved["light"].items())
    dark_vars = "".join(f"--g-{k}:{v};" for k, v in resolved["dark"].items())
    return (
        f":root{{{light_vars}--g-bg:var(--background,var(--g-paper));--g-fg:var(--g-ink);--g-r:var(--g-radius);--g-sans:var(--g-font);}}\n"
        f"@media (prefers-color-scheme:dark){{:root{{{dark_vars}--g-bg:var(--background,var(--g-paper));--g-fg:var(--g-ink);}}}}"
    )
