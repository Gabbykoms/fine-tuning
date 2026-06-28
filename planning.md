# TakeMeter — planning.md
## AI201 Project 3

---

## Community

**Chosen community:** r/nba (Reddit)

r/nba is one of the largest sports communities on Reddit, with millions of active members who post constantly during the NBA season and playoffs. The community is a strong fit for a classification task because discourse quality varies enormously and in recognizable ways: some posts make detailed statistical or tactical arguments, some are pure hot takes with zero supporting reasoning, and some are just raw emotional reactions to in-game moments. Regulars in the community actively distinguish between these modes — they upvote analysis, mock bad takes, and treat reaction posts differently depending on what just happened. The categories map onto something that actually matters to the community.

---

## Labels

**Label 1 — `analysis`**
The post makes a structured argument backed by statistics, historical comparison, or tactical/strategic observation; the evidence is specific and verifiable.

- Example A: "Jokic's assist-to-turnover ratio this postseason (5.1) is the highest for any center in playoff history since at least 1985. His spacing decisions in the pick-and-roll are what make the second unit functional — watch how Braun sets the screen and he's already reading the weak-side."
- Example B: "People sleep on how much the Warriors' offensive rating drops when Draymond sits: -8.4 per 100 possessions this season vs. +3.1 with him on the floor. He's not a scorer but he's the system."

**Label 2 — `hot_take`**
A bold, confident opinion stated without supporting evidence; the claim may or may not be true, but the post asserts rather than argues; heated or provocative framing is common.

- Example A: "LeBron is overrated and always has been. His rings are all asterisked and anyone who disagrees just doesn't watch basketball."
- Example B: "Tatum will never be a top-5 player. He disappears in big moments every single time. He's not built for it mentally."

**Label 3 — `reaction`**
An immediate emotional response to a specific recent event (a game, a trade, a highlight); little to no argument — the post expresses a feeling in the moment.

- Example A: "HOLY SHIT THAT STEPH CURRY HALF-COURT BUZZER BEATER I CANNOT BREATHE"
- Example B: "I can't believe they traded Donovan Mitchell. I'm actually sick. This franchise is cooked."

---

## Hard Edge Cases

**The hardest anticipated boundary:** `analysis` vs. `hot_take` when the post cites a single statistic.

Example: "LeBron is overrated — his playoff win rate against top-seeded opponents is below .500."

This could be `hot_take` (accusatory framing, one cherry-picked stat) or `analysis` (cites verifiable evidence). 

**Decision rule:** If the post provides at least one specific, verifiable piece of evidence AND uses it to reason toward a conclusion (not just to decorate an assertion), label it `analysis`. If the stat is vague, cherry-picked, or used purely for rhetorical effect while the framing remains accusatory or emotional, label it `hot_take`. A one-stat post with accusatory framing defaults to `hot_take`.

**Secondary hard case:** `hot_take` vs. `reaction` for short, emotional takes about a recent game.

Example: "Kyrie was TERRIBLE last night, he's so overrated."

This reads like a reaction but is also a take. Decision rule: if the post is triggered by a specific event and expresses a feeling about it (even negatively), label it `reaction`. If it makes a generalized claim about a player's value or rank without being anchored to a specific moment, label it `hot_take`.

---

## Data Collection Plan

**Source:** r/nba — top posts and comment threads from the past 3 months (regular season + playoffs), collected manually via Reddit's web interface and the Pushshift/Reddit API search.

**Target count per label:**
- `analysis`: ~70 examples (harder to find; requires active search of flair-tagged posts)
- `hot_take`: ~70 examples
- `reaction`: ~70 examples
- Total: **210 examples** (buffer above 200 minimum)

**Strategy if a label is underrepresented:** For `analysis`, search post titles containing terms like "film breakdown", "stats", "per 100", "historically". For `reaction`, sort by "New" during or after a game. If `hot_take` is underrepresented, search comment sections of controversial trade threads.

**Collection note:** Collect all examples first, then label. Do not label while collecting — reading with a labeling mindset biases toward easy cases.

---

## Evaluation Metrics

**Metrics chosen:** Overall accuracy, per-class precision, recall, and F1, plus a confusion matrix.

**Why accuracy alone is not enough:** The task has three classes with roughly equal distribution. A model that predicts the majority class constantly could achieve ~33% accuracy — trivially. More importantly, the cost of confusion is asymmetric: misclassifying `analysis` as `hot_take` is a meaningful failure (you're discounting real reasoning), while confusing `hot_take` with `reaction` matters less for most use cases. Per-class F1 surfaces which specific boundaries the model hasn't learned. The confusion matrix shows directionality — whether the model is, say, over-predicting `reaction` at the expense of `hot_take`.

**Metric priority:** F1 per class is the most diagnostic. Overall accuracy is reported for comparability with the baseline.

---

## Definition of Success

A classifier is genuinely useful for deployment in a community-facing tool (e.g., a browser extension that badges post quality) if:

- **Overall accuracy ≥ 0.72** on the held-out test set
- **F1 ≥ 0.65 for every class** (no class is completely unlearned)
- **Fine-tuned model beats the zero-shot baseline by at least 10 percentage points** in accuracy

"Good enough to deploy" threshold: all three conditions above are met. If the fine-tuned model barely beats the baseline (<5 pp improvement), fine-tuning has not meaningfully helped and the labeling or data volume needs review.

---

## AI Tool Plan

**Label stress-testing (planned):** Before annotating 200 examples, paste the three label definitions and the two decision rules above into Claude and ask it to generate 10 posts that sit at the `analysis`/`hot_take` boundary and 10 that sit at the `hot_take`/`reaction` boundary. If it produces posts I can't classify cleanly in under 5 seconds, I'll tighten the definitions before starting annotation.

**Annotation assistance (planned):** After collecting 210 raw examples, I'll ask Claude to pre-label them using the exact definitions and decision rules above, then I'll review every pre-assigned label individually — correcting any that seem off. I'll track which rows were pre-labeled in a `prelabeled` column in the CSV. Disclosed in the AI usage section of the README.

**Failure analysis (planned):** After Section 4 runs and I have wrong predictions, I'll paste all misclassified examples into Claude and ask: "What do these wrong predictions have in common? Are there patterns by post length, sarcasm, topic, or label pair?" I'll then re-read the examples myself and verify or correct whatever patterns it surfaces before writing the evaluation report.

---

## Hard Annotation Decisions (populated during Milestone 3)

*Three difficult cases encountered during labeling and their decisions.*

1. **"Popovich is the most overhyped coach in NBA history, he's only won because of his talent-filled rosters"** → labeled `hot_take`. The causal framing ("only won because of") mimics analytical reasoning, but no actual stats are cited and the tone is purely accusatory. Applied the decision rule: a one-stat-or-less post with accusatory framing defaults to `hot_take`.

2. **"Can't believe we blew a 20 point lead to the Nets"** → labeled `reaction`. The specific number ("20 point lead") initially read like evidence, but the post is anchored to a specific game and expresses a feeling about it. Applied the decision rule: if the post is triggered by a specific event and expresses a feeling, label it `reaction` regardless of whether a number appears.

3. **"LeBron is the most overhyped player in NBA history, he's never carried a team to a championship without another all-star"** → labeled `hot_take`. The "never carried without another all-star" clause sounds like a verifiable claim, but it is unverified and cherry-picked with no cited source. Applied the decision rule: if the stat is vague or cherry-picked and the framing remains accusatory, label it `hot_take` even if the post superficially resembles analysis.

---

## Stretch Features Considered

- **Inter-annotator reliability:** Will ask a classmate to independently label 30 examples and compute Cohen's kappa. Planned after core pipeline is working.
- **Error pattern analysis:** Will systematically classify all errors by (a) label pair confused, (b) post length, and (c) presence of sarcasm markers.
- **Deployed interface:** If time allows, a Gradio app in Colab that accepts a post and returns label + confidence.
