"""Step 5 · Magic Quadrant: where each firm falls, what the course suggests for it, and the drawing.

[COURSE 50 §8.1, adapted] `draw_quadrant` of notebook 50: medians as cuts, the four names in the corners,
"acquisition target?" for a Visionary that is not a large group, "partner?" for a Challenger or a large Visionary.
Our changes, each explained where it is made: firms below the gate of Step 3 drawn in a band under the plot
(no band when `mq` holds only scored firms, as in the course);
deal feasibility (Step 2) and few newest families (Step 4) marked; bubble size = families (kick-off, Step 5);
the x-axis cut at `x_cap` for a far outlier.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.score import NAVY, ORANGE, BLUE, GREY, MID, LIGHT

QUADRANTS = ["Leaders", "Challengers", "Visionaries", "Niche players"]


def quadrant(x, y, xm, ym):
    """[COURSE 50 §8.1] the quadrant of a firm: high = strictly above the median (as in draw_quadrant)."""
    if y > ym:
        return "Leaders" if x > xm else "Challengers"
    return "Visionaries" if x > xm else "Niche players"


def reading(q, large, feasible):
    """[COURSE 50 §8.1, adapted] what the quadrant suggests. Course: a Visionary that is not a large group is an
    "acquisition target?"; a Challenger, or a large Visionary, a "partner?". Ours: a firm the client cannot buy or
    partner with (Step 2) gets no suggestion."""
    if feasible != "yes":
        return "not feasible for the client" if feasible == "no" else feasible
    if q == "Visionaries" and not large:
        return "acquisition target?"
    if q == "Challengers" or (q == "Visionaries" and large):
        return "partner?"
    return ""


def colour_of(row):
    "[COURSE 50 §8.1] orange = acquisition target?, blue = partner?, navy = the others; [OURS] grey = not feasible."
    return {"acquisition target?": ORANGE, "partner?": BLUE, "": NAVY}.get(row["reading"], MID)


def draw_quadrant(mq, xm, ym, x_cap, short, title, path=None, few_label="fewer than 3 newest families", extra=None):
    """[COURSE 50 §8.1, adapted] mq: one row per firm with present, future, families, scored (bool), reading, few
    (bool). Scored firms are placed on both axes; the others (below the gate of Step 3) in a band under the plot,
    at their future score. extra: [OURS] an optional function(ax, positions), drawn before saving (Step 6).
    Returns the position of each firm on the plot."""
    scored, below = mq[mq.scored], mq[~mq.scored]
    fig, ax = plt.subplots(figsize=(11.5, 8.2))
    x_all = mq.future.clip(upper=x_cap)
    pad_x = (x_all.max() - x_all.min()) * 0.08
    ax.set_xlim(x_all.min() - pad_x, x_all.max() + pad_x * 1.6)
    y = scored.present
    pad_y = (y.max() - y.min()) * 0.12
    if len(below):
        band_top = y.min() - pad_y                                 # [OURS] the band of the firms below the gate
        band_y = band_top - pad_y * 1.4
        ax.set_ylim(band_y - pad_y * 1.6, y.max() + pad_y * 1.6)
        ax.axhspan(ax.get_ylim()[0], band_top, color=LIGHT, alpha=0.5, lw=0)
        ax.text(ax.get_xlim()[0], ax.get_ylim()[0], "  not scored in Step 3 (below its gate): placed at their future score",
                va="bottom", ha="left", fontsize=8.5, color=GREY, style="italic")
    else:                                                          # [COURSE 50 §8.1] only the scored firms: no band
        ax.set_ylim(y.min() - pad_y, y.max() + pad_y * 1.6)
        band_top = ax.get_ylim()[0]
    ax.axvline(xm, color=GREY, lw=0.8)
    ax.axhline(ym, color=GREY, lw=0.8)
    x0, x1 = ax.get_xlim()
    y1 = ax.get_ylim()[1]
    for text, xx, yy, ha, va in [("Challengers", x0, y1, "left", "top"), ("Leaders", x1, y1, "right", "top"),
                                 ("Niche players", x0, band_top, "left", "bottom"),
                                 ("Visionaries", x1, band_top, "right", "bottom")]:
        ax.text(xx, yy, f" {text} ", ha=ha, va=va, fontsize=11, color=MID, weight="bold")
    size = 40 + 500 * np.sqrt(mq.families / mq.families.max())    # [OURS] kick-off: bubble size = families
    rows = {f: k % 3 for k, f in enumerate(below.sort_values("future").index)}   # [OURS] the band on 3 rows, to read it
    span_x, span_y = np.diff(ax.get_xlim())[0], np.diff(ax.get_ylim())[0]
    placed, positions = [], {}                                      # [OURS] labels already written (scored firms)
    for f, r in mq.sort_values(["future", "present"], ascending=[True, False]).iterrows():
        xx = min(r.future, x_cap)
        yy = r.present if r.scored else band_y + (rows[f] - 1) * pad_y * 0.55
        c = colour_of(r)
        positions[f] = (xx, yy)
        ax.scatter(xx, yy, s=size[f], color="white" if r.few else c, edgecolor=c, lw=1.6, alpha=0.85, zorder=3)
        if not r.scored and r.reading == "not feasible for the client" and r.future <= x_cap:
            continue                                                # [OURS] band: names of grey firms in the table only
        label = short.get(f, f)
        if r.future > x_cap:
            label += f" ({r.future:.0f} →)"
        if r.scored:                                                # [OURS] the first free place near the point
            h = 0.024 * span_y
            free = lambda ly: not any(abs(px - xx) < 0.09 * span_x and ly - h < py and py - ph < ly
                                      for px, py, ph in placed)
            candidates = [yy + 0.012 * span_y + k * 0.024 * span_y for k in (0, -1, 1, -2, 2, -3, 3)]
            ly = next((c for c in candidates if free(c)), candidates[0])
            ly = ly if ly != candidates[0] else yy + 0.012 * span_y
            placed.append((xx, ly, h))
            xytext, coords = (xx + 0.012 * span_x, ly), "data"
        else:
            xytext, coords = (5, -3), "offset points"
        ax.annotate(label, (xx, yy), xytext=xytext, textcoords=coords, va="top" if r.scored else "baseline",
                    fontsize=7.5 if r.scored else 6.5, color=c, zorder=4, rotation=0 if r.scored else 25,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75) if r.scored else None)
    handles = [plt.scatter([], [], s=60, color=ORANGE, label="acquisition target? (Visionary, not a large group)"),
               plt.scatter([], [], s=60, color=BLUE, label="partner? (Challenger, or large Visionary)"),
               plt.scatter([], [], s=60, color=NAVY, label="other feasible firms"),
               plt.scatter([], [], s=60, color=MID, label="not feasible for the client (CN/RU)"),
               plt.scatter([], [], s=60, color="white", edgecolor=GREY, label=f"hollow: {few_label}")]
    ax.legend(handles=handles, frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    ax.set_yticks([t for t in ax.get_yticks() if band_top < t < ax.get_ylim()[1]])   # [OURS] no y values in the band
    ax.set_xlabel("Completeness of vision · future score (Step 4; 100 = average firm of the shortlist)")
    ax.set_ylabel("Ability to execute · present score (Step 3)")
    ax.set_title(title)
    if extra is not None:
        extra(ax, positions)
    plt.tight_layout()
    if path is not None:
        fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.show()
    return positions
