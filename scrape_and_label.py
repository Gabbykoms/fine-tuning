"""
Generates synthetic r/nba-style posts using Groq (llama-3.3-70b) and saves
them as a labeled CSV ready for fine-tuning.
Outputs: nba_labeled.csv with columns: text, label, prelabeled

Usage:
  python3 scrape_and_label.py
"""

import csv
import time
import json
import os
from groq import Groq

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

TARGET_PER_LABEL = 75   # 75 × 3 = 225 total (buffer above 210)
BATCH_SIZE       = 10   # posts to generate per API call
OUTPUT_FILE      = "nba_labeled.csv"

LABEL_PROMPTS = {
    "analysis": """Generate {n} realistic r/nba Reddit posts that are ANALYSIS posts.

Definition: structured argument backed by statistics, historical comparison, or tactical/strategic observation; the evidence is specific and verifiable.

Rules:
- Must cite at least one specific, verifiable statistic or historical fact
- Must use that evidence to reason toward a conclusion (not just decorate an assertion)
- Vary length: some short (1-2 sentences with a tight stat), some longer (3-5 sentences with deeper breakdown)
- Cover a range of players, teams, and topics (Jokic, LeBron, Curry, Celtics, trade analysis, playoff trends, etc.)
- Sound like real Reddit posts — casual but substantive tone

Return a JSON array of {n} strings. Example format:
["post text 1", "post text 2", ...]

Return ONLY the JSON array, no other text.""",

    "hot_take": """Generate {n} realistic r/nba Reddit posts that are HOT TAKE posts.

Definition: bold, confident opinion stated WITHOUT supporting evidence; asserts rather than argues; heated or provocative framing is common.

Rules:
- Assert a strong opinion with no stats or evidence
- Framing should be provocative, confident, or inflammatory
- May reference players/teams but makes sweeping claims without proof
- Vary length: most are short (1-3 sentences), a few slightly longer
- Cover a range: player rankings, legacy debates, overrated/underrated takes, coaching hot takes
- Sound like real Reddit posts — blunt, opinionated

Return a JSON array of {n} strings. Example format:
["post text 1", "post text 2", ...]

Return ONLY the JSON array, no other text.""",

    "reaction": """Generate {n} realistic r/nba Reddit posts that are REACTION posts.

Definition: immediate emotional response to a specific recent event (a game, a trade, a highlight); little to no argument — the post expresses a feeling in the moment.

Rules:
- Must be anchored to a specific event (a game last night, a buzzer beater, a trade announcement, a sick play)
- Expresses emotion: excitement, disbelief, heartbreak, hype, shock
- Very little to no analytical content — pure feeling
- Vary length: many are very short (1 sentence, caps, exclamation marks), some slightly longer
- Cover a range: clutch shots, bad losses, surprise trades, injury news, comeback wins
- Sound like real Reddit posts — raw, in-the-moment energy

Return a JSON array of {n} strings. Example format:
["post text 1", "post text 2", ...]

Return ONLY the JSON array, no other text.""",
}


def generate_batch(client, label, n=BATCH_SIZE):
    """Generate n posts of a given label. Returns list of strings."""
    prompt = LABEL_PROMPTS[label].format(n=n)
    try:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=2000,
        )
        raw = resp.choices[0].message.content.strip()
        # Extract JSON array even if model wraps it in markdown
        start = raw.find("[")
        end   = raw.rfind("]") + 1
        posts = json.loads(raw[start:end])
        return [p.strip() for p in posts if isinstance(p, str) and len(p) > 15]
    except Exception as e:
        print(f"  Error generating {label} batch: {e}")
        return []


def main():
    client = Groq(api_key=GROQ_API_KEY)
    rows   = []
    counts = {label: 0 for label in LABEL_PROMPTS}

    for label in LABEL_PROMPTS:
        print(f"Generating {TARGET_PER_LABEL} '{label}' posts...")
        while counts[label] < TARGET_PER_LABEL:
            needed = TARGET_PER_LABEL - counts[label]
            batch  = generate_batch(client, label, n=min(BATCH_SIZE, needed + 2))
            for post in batch:
                if counts[label] >= TARGET_PER_LABEL:
                    break
                rows.append({"text": post, "label": label, "prelabeled": True})
                counts[label] += 1
            print(f"  {label}: {counts[label]}/{TARGET_PER_LABEL}")
            time.sleep(0.5)

    print(f"\nDone. Final counts: {counts}")
    print(f"Total examples: {len(rows)}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "label", "prelabeled"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
