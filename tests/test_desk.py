import json
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from desk.api import app
from desk.messages import LEARN, UNSEEN, inbox, training
from desk.model import choose, train
from desk.pipeline import by_keywords, load, score, sort_month

ROOT = Path(__file__).resolve().parents[1]
BOX = inbox(days=16)


@pytest.fixture(scope="module")
def model():
    return train(training())


def test_test_sentences_are_never_taught_at_the_start():
    assert all(not set(LEARN[d]) & set(UNSEEN[d]) for d in LEARN)


def test_model_beats_the_keyword_list():
    ch, _, _ = sort_month(BOX, 0, 7, learn=False)
    assert score(BOX, ch)["right"] > score(BOX, by_keywords(BOX))["right"] + 15


def test_learning_leaves_less_work_for_people():
    a, _, _ = sort_month(BOX, 0.6, 7, learn=False)
    b, _, _ = sort_month(BOX, 0.6, 7)
    assert score(BOX, b)["person"] < 0.75 * score(BOX, a)["person"]


def test_database_reads_order_numbers_and_joins_repeats():
    ch, _, _ = sort_month(BOX, 0.6, 7)
    r = load(BOX, ch, 3)
    again = {x["id"] for x in BOX if x["again"]}
    assert r["orders"] == 16 * 60
    assert len(again & set(r["repeats"])) > 0.9 * len(again)
    assert len(set(r["repeats"]) - again) < 0.05 * len(again)
    assert r["fault"][0][:2] == ["cloud slides", 8]


def test_web_address_sends_unsure_messages_to_a_person():
    c = TestClient(app)
    assert c.post("/message", json={"body": "where is my order"}).json()["desk"] == "delivery"
    assert c.post("/message", json={"body": "xyzzy"}).json()["desk"] == "person"


def test_web_page_agrees_with_python(model):
    texts = [x["body"] for x in BOX[:300]] + ["", "My slippers are TOO tight!!", "नमस्ते 42"]
    js = "import{choose}from'./web/model.js';let s='';for await(const d of process.stdin)s+=d;const[m,t]=JSON.parse(s);console.log(JSON.stringify(t.map(x=>{const r=choose(m,x);return[r.desk,r.sure]})))"
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], input=json.dumps([model, texts]), cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    from desk.messages import DESKS
    for (k, p), t in zip(got, texts):
        d, q = choose(model, t)
        assert DESKS[k] == d and p == pytest.approx(q)
