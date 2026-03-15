# ⚡ PulseFeed — Real-Time Social Sentiment Dashboard

> A live Twitter/social media sentiment analysis dashboard built with Python streaming + interactive HTML visualizations.

---

## 🧠 What is PulseFeed?

PulseFeed is a real-time data product that simulates ingesting a social media firehose, classifies tweets by sentiment, and visualizes the stream live — all updating every second. It demonstrates:

- **Streaming data architecture** — continuous data pipeline with rolling state
- **Sentiment analysis** — positive / neutral / negative classification with scores
- **Product thinking** — KPI metrics, trending topics, live feed, alert indicators
- **Real-time visualization** — animated charts, bars, donut, live tweet feed

---

## 🗂️ Project Structure

```
PulseFeed/
├── dashboard.html    # Self-contained HTML dashboard (open in any browser)
├── stream.py         # Python streaming simulator → feeds the dashboard
├── data/
│   └── stream.json   # Live state file written by stream.py, read by dashboard
└── README.md
```

---

## 🚀 Quick Start

### Option A — Demo Mode (no Python required)

Just open `dashboard.html` in your browser. The built-in JavaScript simulator runs automatically and streams synthetic tweet data live.

### Option B — Live Python Feed

1. **Install Python 3.8+** (no external packages needed — standard library only)

2. **Run the stream simulator:**
   ```bash
   python stream.py
   ```

3. **Open the dashboard:**
   ```
   dashboard.html   ← open in browser
   ```

The dashboard auto-detects `data/stream.json` and switches from demo mode to live Python mode.

> Both files must be in the **same folder**. Open `dashboard.html` via a local server (e.g. `python -m http.server 8080`) for file fetch to work.

---

## 📊 Dashboard Panels

| Panel | Description |
|-------|-------------|
| **Live Metrics** | Total tweets, tweets/sec, net sentiment score, dominant topic |
| **Sentiment Breakdown** | Animated horizontal bars — Positive / Neutral / Negative % |
| **Trending Topics** | Ranked list of top 6 topics with volume bars |
| **Tweet Volume** | Live bar chart — tweets per second over last 40 ticks |
| **Cumulative Sentiment** | Line chart — running pos/neu/neg totals over time |
| **Topic Pulse** | 8-cell grid — per-topic count + mini sentiment bar |
| **Sentiment Split** | Donut chart — real-time proportion of each sentiment |
| **Live Tweet Feed** | Scrolling stream of individual tweets with scores |

---

## 🔧 How It Works

### Python Stream (`stream.py`)
- Generates synthetic tweets in batches of 3–9 per second
- Each tweet has: handle, text, topic, sentiment label, score (-1 to +1), location, likes, retweets
- Sentiment is **wave-driven** (sinusoidal base + Gaussian noise) to simulate real sentiment cycles
- Writes a JSON snapshot to `data/stream.json` atomically each tick

### Dashboard (`dashboard.html`)
- Polls `data/stream.json` every second (falls back to built-in JS simulator if not found)
- Maintains rolling histories for volume and sentiment charts (last 40 ticks)
- All charts powered by **Chart.js 4.4**
- No build step, no framework — pure HTML/CSS/JS

---

## 📡 Connecting to a Real Twitter API

To replace the simulator with real Twitter data, modify `stream.py`:

```python
# Replace the make_tweet() generator with:
import tweepy

client = tweepy.StreamingClient("YOUR_BEARER_TOKEN")

class Listener(tweepy.StreamingClient):
    def on_tweet(self, tweet):
        # Classify sentiment with transformers or VADER
        score = your_sentiment_model(tweet.text)
        # Build the tweet dict and append to state
        ...
```

Recommended sentiment models:
- `vaderSentiment` — lightweight, rule-based, great for tweets
- `transformers` (cardiffnlp/twitter-roberta-base-sentiment) — state of the art

---

## ⚙️ Configuration

In `stream.py`:

| Variable | Default | Description |
|----------|---------|-------------|
| `TICK_SECONDS` | `1.0` | Seconds between data batches |
| `BATCH_SIZE` | `(3, 9)` | Min/max tweets per tick |
| `TOPICS` | 8 topics | List of tracked hashtag topics |

---

## 📦 Requirements

**Python:** Standard library only (`json`, `random`, `time`, `math`, `pathlib`) — no pip install needed.

**Browser:** Any modern browser (Chrome, Firefox, Safari, Edge). Chart.js loaded from CDN.

---

## 💡 Product Thinking

PulseFeed is designed as a real analyst tool, not just a demo:

- **Net Sentiment Score** — single number summarising the mood of the stream
- **Topic Pulse grid** — per-topic sentiment breakdown, not just volume
- **Sinusoidal wave simulation** — reflects how real sentiment cycles (events, news cycles)
- **Atomic file writes** — prevents the dashboard reading a half-written JSON file
- **Dual-mode** — works as a static demo AND as a live-connected tool

---

## 📄 License

Open source — adapt freely for your own real-time data projects.
