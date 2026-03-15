"""
PulseFeed — Real-Time Sentiment Stream Simulator
=================================================
Simulates a live Twitter/social media firehose.
Writes streaming JSON to data/stream.json (read by the dashboard).

Run:  python stream.py
Stop: Ctrl+C
"""

import json, random, time, math, os, pathlib
from datetime import datetime, timezone

# ── Config ────────────────────────────────────────────────────────────────────
OUT_DIR      = pathlib.Path("data")
STREAM_FILE  = OUT_DIR / "stream.json"
TICK_SECONDS = 1.0        # new batch every second
BATCH_SIZE   = (3, 9)     # min/max tweets per tick

OUT_DIR.mkdir(exist_ok=True)

# ── Vocabulary ────────────────────────────────────────────────────────────────
TOPICS = ["AI", "Climate", "Sports", "Politics", "Tech", "Music", "Finance", "Health"]

POSITIVE_PHRASES = [
    "absolutely love this", "incredible work", "best decision ever",
    "so excited about", "amazing progress on", "huge fan of",
    "this is brilliant", "outstanding results", "couldn't be happier",
    "thrilled to announce", "game changer for", "mind blowing stuff about",
    "fantastic news on", "totally impressed by",
]
NEGATIVE_PHRASES = [
    "deeply concerned about", "this is terrible", "really disappointed by",
    "huge problem with", "can't believe how bad", "this needs to stop",
    "outraged by", "totally failing at", "serious issues with",
    "frustrating situation around", "very worried about", "broken system for",
    "unacceptable behavior around", "major setback for",
]
NEUTRAL_PHRASES = [
    "reading about", "just saw a thread on", "anyone following",
    "thoughts on", "new article about", "interesting take on",
    "today's update on", "live coverage of", "roundup of news on",
    "quick take on", "latest from", "discussion happening around",
]

HANDLES = [
    "@alex_j", "@priya_m", "@techscout", "@newswatcher", "@dailydave",
    "@lunacodes", "@ben_talks", "@riya_dev", "@marketnerd", "@socialpulse",
    "@voxtrends", "@mia_writes", "@opensrc42", "@feedwatcher", "@blobfish99",
    "@data_daily", "@notatroll", "@helenvibes", "@kai_stream", "@anon_user",
]

LOCATIONS = ["New York", "London", "Mumbai", "Berlin", "Tokyo",
             "São Paulo", "Sydney", "Toronto", "Paris", "Singapore"]

EMOJIS_POS = ["🚀", "🔥", "✨", "💯", "👏", "🎉", "💪", "🌟", "😍", "🙌"]
EMOJIS_NEG = ["😤", "😡", "💔", "🚨", "⚠️", "😰", "👎", "🤯", "😢", "❌"]
EMOJIS_NEU = ["👀", "📰", "🤔", "💭", "📊", "🗞️", "🔍", "📌", "💬", "🧵"]

# ── State ─────────────────────────────────────────────────────────────────────
state = {
    "total_tweets":   0,
    "sentiment_counts": {"positive": 0, "neutral": 0, "negative": 0},
    "topic_counts":   {t: 0 for t in TOPICS},
    "topic_sentiment": {t: {"positive": 0, "neutral": 0, "negative": 0} for t in TOPICS},
    "volume_history": [],       # [{ts, count}]
    "sentiment_history": [],    # [{ts, pos, neu, neg}]
    "recent_tweets":  [],       # last 30
    "trending": {},             # topic -> score
    "peak_hour":      0,
    "start_time":     datetime.now(timezone.utc).isoformat(),
}


def sentiment_label(score: float) -> str:
    if score >= 0.2:  return "positive"
    if score <= -0.2: return "negative"
    return "neutral"


def make_tweet(tick: int) -> dict:
    """Generate one realistic synthetic tweet."""
    topic     = random.choice(TOPICS)
    # Simulate waves: sentiment drifts over time with noise
    base_wave = math.sin(tick / 30) * 0.3
    score     = base_wave + random.gauss(0, 0.45)
    score     = max(-1.0, min(1.0, score))
    label     = sentiment_label(score)

    if label == "positive":
        phrase = random.choice(POSITIVE_PHRASES)
        emoji  = random.choice(EMOJIS_POS)
    elif label == "negative":
        phrase = random.choice(NEGATIVE_PHRASES)
        emoji  = random.choice(EMOJIS_NEG)
    else:
        phrase = random.choice(NEUTRAL_PHRASES)
        emoji  = random.choice(EMOJIS_NEU)

    text = f"{emoji} {phrase} #{topic} — {random.choice(['thread', 'update', 'take', 'news', ''])}"

    return {
        "id":        random.randint(10**15, 10**16),
        "handle":    random.choice(HANDLES),
        "text":      text.strip(),
        "topic":     topic,
        "sentiment": label,
        "score":     round(score, 3),
        "location":  random.choice(LOCATIONS),
        "likes":     random.randint(0, 2400),
        "retweets":  random.randint(0, 800),
        "ts":        datetime.now(timezone.utc).isoformat(),
    }


def run():
    tick = 0
    print("▶  PulseFeed stream running — open dashboard.html in your browser")
    print("   Writing →", STREAM_FILE)
    print("   Stop with Ctrl+C\n")

    while True:
        batch_size = random.randint(*BATCH_SIZE)
        tweets     = [make_tweet(tick) for _ in range(batch_size)]
        ts_label   = datetime.now(timezone.utc).strftime("%H:%M:%S")

        # Update state
        state["total_tweets"] += batch_size
        for tw in tweets:
            s = tw["sentiment"]
            t = tw["topic"]
            state["sentiment_counts"][s] += 1
            state["topic_counts"][t]     += 1
            state["topic_sentiment"][t][s] += 1

        # Rolling histories (keep last 60 ticks)
        sc = state["sentiment_counts"]
        state["volume_history"].append({"ts": ts_label, "count": batch_size})
        state["sentiment_history"].append({
            "ts":  ts_label,
            "pos": state["sentiment_counts"]["positive"],
            "neu": state["sentiment_counts"]["neutral"],
            "neg": state["sentiment_counts"]["negative"],
        })
        if len(state["volume_history"])   > 60: state["volume_history"].pop(0)
        if len(state["sentiment_history"]) > 60: state["sentiment_history"].pop(0)

        # Recent tweets (keep last 30)
        state["recent_tweets"] = (tweets + state["recent_tweets"])[:30]

        # Trending score = weighted recent volume
        for t in TOPICS:
            state["trending"][t] = round(
                state["topic_counts"][t] * random.uniform(0.9, 1.1), 1
            )

        # Write atomic snapshot
        payload = {**state, "tick": tick, "last_updated": ts_label}
        tmp = STREAM_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload))
        tmp.replace(STREAM_FILE)

        total = state["total_tweets"]
        pos_pct = state["sentiment_counts"]["positive"] / max(total, 1) * 100
        print(f"  tick {tick:>4}  |  +{batch_size} tweets  |  total={total:,}  |  "
              f"😊 {pos_pct:.0f}%  |  top={max(state['topic_counts'], key=state['topic_counts'].get)}")

        tick += 1
        time.sleep(TICK_SECONDS)


if __name__ == "__main__":
    run()
