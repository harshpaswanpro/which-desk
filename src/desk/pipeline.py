"""Raw messages in, desk queues out. PostgreSQL holds the data and SQL cleans it."""
import os
from pathlib import Path

import psycopg

from .messages import training
from .model import choose, keywords, train

SQL = Path(__file__).resolve().parents[2] / "sql"
URL = os.environ.get("DATABASE_URL", "postgresql://desk:desk@localhost:5432/desk")


def sort_month(box, sure, every, learn=True):
    """Go through the month day by day. Messages a person sorted become lessons at the next retraining."""
    rows = training()
    m = first = train(rows)
    out, lessons = [], []
    for x in box:
        if learn and x["day"] and x["day"] % every == 0 and lessons and lessons[-1][2] < x["day"]:
            rows += [(t, d) for t, d, _ in lessons]
            lessons = []
            m = train(rows)
        desk, p = choose(m, x["body"])
        person = p < sure
        if person:
            lessons.append((x["body"], x["desk"], x["day"]))
        out.append({"id": x["id"], "guess": desk, "sure": p, "person": person, "desk": x["desk"] if person else desk})
    return out, first, m


def load(box, choices, repeat_days, url=URL):
    with psycopg.connect(url) as db:
        db.execute((SQL / "1_tables.sql").read_text())
        with db.cursor().copy("COPY raw_messages FROM STDIN") as c:
            for x in box:
                c.write_row([x[k] for k in ("id", "channel", "day", "order_text", "body", "product", "size")])
        db.execute((SQL / "2_clean.sql").read_text())
        with db.cursor().copy("COPY desk_choice FROM STDIN") as c:
            for x in choices:
                c.write_row([x["id"], x["desk"], x["sure"], x["person"]])
        db.execute((SQL / "3_queue.sql").read_text().replace("%(repeat_days)s", str(int(repeat_days))))
        repeats = [r[0] for r in db.execute("SELECT id FROM desk_queue WHERE is_repeat ORDER BY id")]
        fault = db.execute((SQL / "4_size_fault.sql").read_text()).fetchall()
        orders = db.execute("SELECT count(DISTINCT order_text), count(DISTINCT order_id) FROM raw_messages JOIN clean_messages USING (id)").fetchone()
    return {"repeats": repeats, "fault": [[a, b, c, float(d)] for a, b, c, d in fault], "order_spellings": orders[0], "orders": orders[1]}


def score(box, choices):
    n = len(box)
    return {"right": 100 * sum(c["desk"] == x["desk"] for c, x in zip(choices, box)) / n, "person": 100 * sum(c["person"] for c in choices) / n}


def by_keywords(box):
    return [{"id": x["id"], "guess": keywords(x["body"]), "sure": 1.0, "person": False, "desk": keywords(x["body"])} for x in box]
