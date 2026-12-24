"""Made-up customer messages for a made-up comfort brand. No real customer wrote any of these.
Each desk has sentences the model may learn from and other sentences kept back for the test."""
import random

DESKS = ["size", "delivery", "refund", "broken", "question", "other"]
PRODUCTS = ["cloud slides", "arch sandals", "gel insoles", "office chair", "neck pillow", "knee sleeve"]
SIZED = ["cloud slides", "arch sandals", "gel insoles", "knee sleeve"]
CHANNELS = ["website", "amazon", "flipkart", "store"]

LEARN = {
 "size": ["the {p} are too small for me, need one size bigger", "ordered size {s} but it is tight", "please exchange {p} for size {t}", "size {s} is loose, can I get a smaller one", "{p} chhota hai, bada size chahiye", "my toes hang out of the {p}, wrong size", "want to change size from {s} to {t}", "fitting is not right, need bigger size", "the {p} run small, exchange please", "size chart is wrong, {s} does not fit", "bada size bhej do please", "too big for my foot, need size {t}", "how do I exchange for a larger size", "{p} size mismatch, please send {t}"],
 "delivery": ["where is my order", "order not delivered yet, it has been {n} days", "tracking has not moved for {n} days", "abhi tak delivery nahi hui", "my {p} are late, when will they arrive", "courier says delivered but I got nothing", "delivery date passed, still waiting", "please tell me the delivery status of my {p}", "parcel stuck at hub since {n} days", "order kab aayega", "delivery boy did not come", "shipment is delayed again", "I need the {p} by friday, is it shipped", "wrong tracking link, cannot find my parcel"],
 "refund": ["I want my money back", "refund not received after {n} days", "please cancel my order and refund", "returned the {p} but no refund yet", "paisa wapas chahiye", "how long does the refund take", "pickup done, amount not credited", "I was charged twice, refund one payment", "return the {p}, I do not need it", "cancel karna hai, refund kab milega", "money deducted but order failed", "refund status please", "please arrange return pickup for {p}", "refund came to the wrong account"],
 "broken": ["the {p} broke in {n} days", "strap came off the {p}", "received a damaged product", "sole is coming apart", "stitching opened after one wash", "{p} toot gaya", "very bad quality, it is torn", "the box was open and the {p} were damaged", "wheel of the chair is broken", "glue marks and a crack on the {p}", "gel is leaking from the insoles", "defective piece received", "product kharab nikla", "the {p} have a hole already"],
 "question": ["are the {p} good for flat feet", "can I wash the {p} in a machine", "do you have the {p} in black", "is the {p} good for heel pain", "what is the difference between {p} and the other one", "kya ye knee pain ke liye theek hai", "do you have a shop in pune", "is cash on delivery available", "how much weight can the chair take", "can I use the {p} while driving", "is there a warranty on the {p}", "when will the {p} be back in stock", "which one is better for standing all day", "does the {p} come with a cover"],
 "other": ["thank you, great service", "I love the {p}", "please stop sending me messages", "very happy with the {p}", "ok thanks", "bahut accha product hai", "want to talk about bulk orders for my office", "I am a creator, want to work with you", "please update my phone number", "good morning", "five stars from me", "do you have any job openings", "change my address in the account", "best purchase this year"],
}
UNSEEN = {
 "size": ["heel is slipping out, I think I need a {t}", "it pinches, can you send the next size up", "I usually wear {s} but this one feels much smaller", "ek number bada mil sakta hai kya", "the {p} are half an inch longer than my foot", "swap my {s} for a {t} please"],
 "delivery": ["been waiting {n} days, no update from the courier", "it says out for delivery since monday", "parcel kahan hai", "nobody has brought my {p} so far", "will my package reach before the weekend", "app shows delivered, nothing at my door"],
 "refund": ["you took the {p} back last week, where is my payment", "I changed my mind, take it back", "mera paisa kab aayega", "amount still not in my bank", "do not want this anymore, reverse the payment", "the return was picked up and I have heard nothing about the money"],
 "broken": ["one side has split open", "the {p} fell apart on the first walk", "foam has gone flat and the cover ripped", "do din mein hi phat gaya", "it arrived cracked", "the buckle snapped"],
 "question": ["would these help with back pain", "is it safe to put them in the washing machine", "any store near me in bangalore", "ye barish mein pehen sakte hain kya", "what material is the {p} made of", "how high can the chair go"],
 "other": ["really comfortable, my mother loves it", "keep up the good work", "unsubscribe me", "we want 200 pieces for our staff", "I got a new mobile number, please note it", "hello"],
}


def typo(r, t):
    if len(t) < 6:
        return t
    i = r.randrange(1, len(t) - 1)
    return r.choice([t[:i] + t[i + 1:], t[:i] + t[i] + t[i:], t[:i - 1] + t[i] + t[i - 1] + t[i + 1:]])


def write(r, sentences, desk, bad=None):
    s = r.randint(6, 10)
    p = r.choice(PRODUCTS if desk != "size" else SIZED)
    if desk == "size" and bad and r.random() < 0.45:
        p, s = bad
    t = r.choice(sentences[desk]).format(p=p, s=s, t=s + 1, n=r.randint(2, 12))
    for _ in range(r.choice([0, 0, 1, 1, 2])):
        t = typo(r, t)
    return t, p, s


def training(n=1800):
    r = random.Random(4)
    out = []
    for i in range(n):
        d = DESKS[i % len(DESKS)]
        out.append((write(r, LEARN, d)[0], d))
    return out


def order_text(r, k):
    return r.choice([f"#FR-{k}", f"fr{k}", f"Order {k}", f"FR {k}", str(k)])


def inbox(days=30, a_day=60):
    """A month of messages as they arrive: mixed formats, and some customers who write twice.
    Half of the wording is new to the model. One product and size is planted as a real sizing fault."""
    r, out, k = random.Random(9), [], 10200
    share = [0.26, 0.24, 0.18, 0.12, 0.13, 0.07]
    for day in range(days):
        for _ in range(a_day):
            k += 1
            d = r.choices(DESKS, share)[0]
            new = r.random() < 0.5
            fresh = {q: v[:2 + day // 7] for q, v in UNSEEN.items()}     # new ways to say it keep turning up every week
            t, p, s = write(r, fresh if new else LEARN, d, ("cloud slides", 8))
            c = r.choice(CHANNELS)
            row = {"channel": c, "day": day, "order_text": order_text(r, k), "body": t, "product": p, "size": str(s) if p in SIZED else "", "desk": d, "new_words": new, "again": False}
            out.append(row)
            if r.random() < 0.18:     # the same customer writes again somewhere else
                t2, _, _ = write(r, LEARN, d)
                out.append({**row, "channel": r.choice([x for x in CHANNELS if x != c]), "day": min(days - 1, day + r.randint(0, 2)), "order_text": order_text(r, k), "body": t2, "new_words": False, "again": True})
    out.sort(key=lambda x: x["day"])
    for i, x in enumerate(out):
        x["id"] = i + 1
    return out
