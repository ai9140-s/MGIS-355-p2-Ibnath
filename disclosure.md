# Disclosure: use of an AI agent (Claude)

## What the agent did

- **Helped me write the code** in `model.ipynb` and `app.py`.
- **Ran the checks**: computed the results, ran the notebook twice to confirm identical numbers, and traced the two numbers in `verification.md`.
- **Drafted the write-ups**: `model_card.md`, `data.md` and `verification.md`, using my decisions and the notebook's results.
- **Proposed three modeling details that I reviewed and kept**:
  - the rule "keep logistic regression unless the random forest adds at least 5% more value"
  - leaving `Month` out of the features
  - setting the cutoff at the probability 30% of training visitors fall under
- **Suggested the example cost numbers** ($100 order, 10% discount, popup saves 1 in 5 leavers). I adopted them as stated assumptions.
- **Built the app and deployed it with me**: built the Streamlit app, and walked me through putting it on GitHub and Streamlit Cloud.

## What I did
- **Made the main project decisions at the checkpoint, before any model was built**:
  - the decision: a discount popup shown mid-visit to each visitor, for a marketing manager
  - the grain: one row per session
  - the target: a purchase in that session
  - flagging `PageValues` as suspicious
  - the split by month
  - that a missed leaver is the worse mistake
- **Chose visitor type as the baseline column.**
- **Chose the popup-budget framing.** When the first results showed that "popup for everyone" beat every model, I chose a 30% popup cap. The other options were reporting "the model adds no value" as-is, or using `PageValues`.
- **Kept the 125 duplicate rows** after seeing they were one-page bounces by different visitors.
- **Ran the data load and the full notebook myself** on my laptop, ran the app locally, and checked the numbers matched (for example $25,690 for logistic regression).
- **Chose the app's look**: clean e-commerce, white and teal, plus which charts to add.
- **Uploaded the files to GitHub and deployed the app myself.**

## Where I overrode it
- **The class materials.** Compared what agent built to what I learnt in class
  - a `DummyClassifier` baseline fitted first
  - `min_samples_leaf=10`, with train vs. test AUC
  - odds multipliers to read the model
  - a threshold table with precision and recall
- **The duplicates.** The agent's notebook had dropped the 125 duplicates. Session 20 says dropping a row is a business question, so I had them checked. They were all one-page bounces by different visitors, so I kept them.
- **The look of the app.** The first version had emojis and a tinted header box. I had them removed to make it cleaner.

## Where it was wrong
- **It dropped the 125 duplicates without asking whether they were real visitors.** The course treats that as a business decision, not a cleaning step.
- **Its first notebook gave the visitor-type baseline a value of $0.** The baseline has only two values, so no probability cutoff could land on 30%. It had to be compared to the model by ranking instead.
- **Its first app rounded the cutoff to 0.06 instead of 0.057.** That changed the count of discounted buyers shown. This was caught when tracing numbers for `verification.md` and corrected.
