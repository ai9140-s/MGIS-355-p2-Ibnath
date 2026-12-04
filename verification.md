# Verification log

A check is one number traced back to its source and confirmed independently (course review, card 12). Matching a number to the same column or the same code it came from proves nothing new.

## 1. Two traced numbers

| App number | Where in the app | App shows | Traced in notebook (section 11) | Match? |
|---|---|---|---|---|
| Value of popups at the chosen cutoff | "How good is this?" tab, slider at default | $16,990 (899 popups, 19.0%) | $16,990 (899 popups, 19.0%) | Yes |
| "Other" visitors in training vs. test months | "When not to trust it" tab | 1 training, 84 test | 1 Feb–Oct, 84 Nov–Dec | Yes |

**How each was traced without reusing the app's code.**

- **Value of popups.** I re-read the raw CSV and rebuilt the test rows from scratch, without using the notebook's `test` table. I reloaded `model.joblib` and the threshold from disk, then summed the dollars with a plain loop: +$20 for each leaver shown the popup, −$10 for each buyer shown it. The app instead uses saved test predictions and NumPy masks.
- **"Other" visitors.** I counted the months straight from the raw file with `value_counts`. Of the 85 "Other" visits, 62 fall in December, 22 in November, and 1 in June. The app reads its numbers from the training/test tables saved by the notebook.

**A mismatch I caught along the way.** The first version of the app rounded the slider's default cutoff to 0.06. The app then showed 2 fewer discounted buyers than the notebook, even though the dollar total happened to match. I changed the slider to start at the exact cutoff, and now every number matches.

## 2. Leakage check: `PageValues`

`PageValues` was my most suspicious feature at the checkpoint. I refit logistic regression with it added back.

| | Test AUC | Value at the 30% cap |
|---|---|---|
| Without `PageValues` (final model) | 0.689 | $25,690 |
| With `PageValues` | 0.824 | $26,440 |

A big jump is not proof of leakage, and no jump would not prove it innocent. Here the evidence points to leakage:

- **How the number is built.** UCI defines it as the average value of the pages a visitor saw *before completing a transaction*. Pages earn value from purchases, and the most valuable ones are the cart and checkout pages. A session that reaches checkout is a session that is already buying.
- **The pattern in the data.** When `PageValues` is 0, 3.9% of sessions bought. When it is above 0, 56.3% bought.
- **The time test.** The popup fires mid-visit, but the session's final `PageValues` includes pages the visitor has not reached yet.
- **Where the jump shows up.** AUC rises a lot, but the dollar value at the cap rises only $750 (3%). `PageValues` mostly helps recognize visitors who are already checking out, at the *top* of the ranking. The popup goes to the *bottom* 30%, where it adds little.

**Conclusion.** This is most likely leakage, not innocent strength, so it stays out. Leaving it out costs about $750 on the test months.

There is one counter-argument. The value of pages the visitor has *already* seen is known mid-visit. A version built only from pages seen so far could be fair to use, but this dataset only records the session total.
