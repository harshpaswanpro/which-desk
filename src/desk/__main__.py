"""Run a month through the pipeline and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .messages import CHANNELS, DESKS, inbox
from .pipeline import by_keywords, load, score, sort_month

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())
SURE = (0.4, 0.5, 0.6, 0.7, 0.8)


def main():
    box = inbox(C["days"], C["messages_a_day"])
    index = DESKS.index
    pack = lambda ch: [[index(c["guess"]), round(100 * c["sure"])] for c in ch]
    fixed, first, _ = sort_month(box, C["sure"], C["retrain_every"], learn=False)
    out = {"keywords": score(box, by_keywords(box)), "model": score(box, sort_month(box, 0, 7, learn=False)[0]), "check": {}, "learn": {}}
    web = {"desks": DESKS, "channels": CHANNELS, "keywords": pack(by_keywords(box)), "model": pack(fixed), "learn": {}}
    for t in SURE:
        out["check"][t] = score(box, sort_month(box, t, 7, learn=False)[0])
        ch, _, last = sort_month(box, t, C["retrain_every"])
        out["learn"][t] = score(box, ch)
        web["learn"][t] = pack(ch)
        if t == C["sure"]:
            best, brain = ch, last
    week = lambda ch: [100 * sum(c["person"] for c, x in zip(ch, box) if x["day"] // 7 == w) / sum(x["day"] // 7 == w for x in box) for w in range(5)]
    out["person_by_week"] = {"without_learning": week(fixed), "with_learning": week(best)}
    new = [(c, x) for c, x in zip(sort_month(box, 0, 7, learn=False)[0], box) if x["new_words"]]
    out["model_on_new_wording"] = 100 * sum(c["desk"] == x["desk"] for c, x in new) / len(new)
    db = load(box, best, C["repeat_days"])
    again = {x["id"] for x in box if x["again"]}
    out["database"] = {**db, "repeats": len(db["repeats"]), "true_repeats": len(again), "repeats_found": len(again & set(db["repeats"])), "messages": len(box)}
    web.update(messages=[[x["body"], CHANNELS.index(x["channel"]), x["day"], index(x["desk"])] for x in box], repeats=db["repeats"], fault=db["fault"], sure=C["sure"], brain={"bias": brain["bias"], "idf": {p: round(v, 2) for p, v in brain["idf"].items()}, "weights": {p: [round(v, 2) for v in w] for p, w in brain["weights"].items()}})
    (ROOT / "reports/results.json").write_text(json.dumps(out, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps(web, separators=(",", ":")))
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    for k, col, name in (("without_learning", "#8a8f98", "The model stays the same"), ("with_learning", "#3d3a8c", "It learns from the people every week")):
        ax.plot(range(1, 6), out["person_by_week"][k], color=col, lw=2.6, marker="o", ms=5, label=name)
    ax.set(ylim=(0, None), xticks=range(1, 6), xlabel="Week (the last one has only two days)", ylabel="Messages a person must sort, %")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/weeks.png")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
