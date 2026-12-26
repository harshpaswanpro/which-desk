# Which desk?

> **Which team should answer this message?** A model with a person on the unsure ones gets 98% right. A keyword list gets 62%.

Customers write from a website, two marketplaces and a shop. Each message has to reach the right team. This project is a small data pipeline that does it: PostgreSQL cleans the messages, a machine learning model chooses a desk, and a person decides when the model is unsure.

**[Open the mail room](https://harshpaswanpro.github.io/which-desk/)** and type your own message to see where it goes.

![A coral pink post hall: glass air tubes run from a brass reading machine to six cabinets, and a message waits on a paper slip.](assets/hall.jpg)

Sort ten messages yourself, type your own words and watch the capsule fly to a desk, or run the whole month.

![A whole month: capsules fill six glass jars, one for each desk.](assets/month.jpg)

## What it found

2,114 made-up messages in 30 days, in English and Hinglish, with typing mistakes:

| Who chooses the desk | At the right desk | Sorted by a person |
|---|---|---|
| A keyword list | 62% | 0% |
| The model alone | 87% | 0% |
| Model, and a person when it is under 60% sure | 97% | 22% |
| The same, and it learns from those people every week | 98% | 10% |

- **The model alone looks good but hides a weakness.** On wording it was never taught, it is right only 68% of the time.
- **It usually knows when it is unsure**, so asking a person catches most of the mistakes.
- **Learning every week halves the hand work**, because each message a person sorts becomes a new example.
- **SQL found one cause behind many complaints.** One product and size gave 47% of all size messages; the next one gave 4%. I planted this fault to check that the query finds it.

![Messages a person must sort, by week](assets/weeks.png)

## How it works

1. **Load.** Messages go into one PostgreSQL table (`sql/1_tables.sql`).
2. **Clean.** SQL reads `#FR-10234`, `fr10234` and `Order 10234` as the same order (`sql/2_clean.sql`).
3. **Read.** A logistic regression on words and parts of words gives a desk and how sure it is (`src/desk/model.py`).
4. **Ask.** Under 60% sure, a person chooses. Those messages are added to the examples, and the model is trained again every 7 days (`src/desk/pipeline.py`).
5. **Join.** A second message about the same order and matter within 3 days joins the first one (`sql/3_queue.sql`). It found 305 of the 314 repeats, with no false ones.
6. **Report.** `sql/4_size_fault.sql` looks for one product and size with far too many size messages.

`src/desk/api.py` is a small FastAPI service, so another system can send a message and get a desk back. The web page runs the same model in the browser, in a 3D post hall made in code with three.js (`web/room.js`).

```
docker run -d -p 5432:5432 -e POSTGRES_USER=desk -e POSTGRES_PASSWORD=desk postgres:16
pip install -e ".[dev]"
python -m desk         # runs the month, writes reports/, assets/weeks.png and web/data.json
uvicorn desk.api:app   # POST /message {"body": "where is my order"}
pytest -q
npm install && npm run build
```

## Limits

Every message, order and product is made up from sentences I wrote. I had no company data. Half of the first messages use wording the model was not taught, and new wording is added every week. Real customers write in many more ways, so real results would be lower and learning would be slower.

The results count a person as always right. The database password above is for a local test only.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
