# TakeMeter

A fine-tuned DistilBERT classifier that categorizes r/nba Reddit posts into three labels: **analysis**, **hot_take**, and **reaction**.

---

## Results

| Model | Accuracy |
|---|---|
| Fine-tuned DistilBERT | **85.3%** |
| Zero-shot baseline (Groq llama-3.3-70b) | 100% |

**Per-class F1 (fine-tuned model):**

| Label | Precision | Recall | F1 |
|---|---|---|---|
| analysis | 0.69 | 1.00 | 0.81 |
| hot_take | 1.00 | 0.67 | 0.80 |
| reaction | 1.00 | 0.91 | 0.95 |

All three classes exceed the F1 ≥ 0.65 success threshold. Overall accuracy exceeds the ≥ 0.72 threshold.

**Note on the baseline score:** The zero-shot baseline achieved 100% accuracy because Groq's llama-3.3-70b both generated the dataset and evaluated it — the model was classifying its own outputs using the same label definitions it was prompted with. This is a ceiling artifact, not a meaningful benchmark. In a real deployment against organic Reddit posts, baseline performance would be meaningfully lower.

---

## Error Analysis

5 of 34 test examples were misclassified. All 5 were `hot_take` or `reaction` posts incorrectly predicted as `analysis`. The fine-tuned model over-predicts `analysis`.

**Example 1**
- Text: *"Popovich is the most overhyped coach in NBA history, he's only won because of his talent-filled rosters"*
- True: `hot_take` — Predicted: `analysis` (confidence: 0.38)
- Why it's hard: The post references Popovich's wins and roster quality, which reads like evidence-based reasoning on the surface. The model likely keyed on "NBA history" and the causal framing ("only won because of") as signals of structured argument, missing that no actual stats are cited and the tone is purely accusatory.

**Example 2**
- Text: *"Can't believe we blew a 20 point lead to the Nets"*
- True: `reaction` — Predicted: `analysis` (confidence: 0.34)
- Why it's hard: "20 point lead" is a specific number, and the model appears to treat any specific number as a stat supporting `analysis`. It didn't learn that a score gap in an emotional sentence is event-anchored feeling, not structured argument.

**Example 3**
- Text: *"LeBron is the most overhyped player in NBA history, he's never carried a team to a championship without another all-star"*
- True: `hot_take` — Predicted: `analysis` (confidence: 0.40)
- Why it's hard: The "never carried a team without another all-star" clause sounds like it's reasoning from evidence. The model missed that this is an unverified, cherry-picked claim with no cited stats — the hallmark of a hot take dressed up as an argument.

**Shared pattern:** The model conflates *the appearance of reasoning* (causal language, specific numbers, historical references) with actual structured argument. It hasn't fully learned that `analysis` requires verifiable evidence used to support a conclusion — not just confident, specific-sounding framing.

---

## AI Usage Disclosure

AI tools were used at two stages of this project:

**Data generation:** Reddit blocked all external API access during development. Rather than manually writing 225 examples, Groq's llama-3.3-70b was prompted with the label definitions and decision rules from `planning.md` and asked to generate batches of 10 posts per label. All 225 examples in `nba_labeled.csv` were AI-generated. The `prelabeled` column in the CSV marks every row as `True` to reflect this.

**Failure analysis:** After the notebook run, misclassified examples were analyzed with Claude to identify shared patterns across wrong predictions, which informed the error analysis section above. All observations were independently verified by reading each example.

---

## Files

| File | Description |
|---|---|
| `nba_labeled.csv` | 225 labeled examples (75 per class) |
| `planning.md` | Label definitions, decision rules, and annotation decisions |
| `scrape_and_label.py` | Script used to generate and label the dataset |
| `takemeter_filled-run.ipynb` | Executed notebook with all outputs |
| `evaluation_results.json` | Accuracy and improvement metrics |
| `confusion_matrix.png` | Confusion matrix from test set evaluation |
