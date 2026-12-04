# Disclosure

**Computed**
- **Purchase rate:** share of sessions with `Revenue` = True (15.5% overall, 12.3% Feb–Oct, 20.7% Nov–Dec).
- **Dollar value:** +$20 per popup to a visitor who left, −$10 per popup to a visitor who bought. The $100 order, 10% discount, and 1-in-5 saved are my assumptions.
- **AUC:** for train and test, for the dummy, the visitor-type baseline, logistic regression, and the random forest.
- **Threshold:** P(buy) < 0.057, the cutoff 30% of training visitors fall under.
- **Precision and recall** at that threshold, with "positive" meaning the visitor left without buying.

**Checked**
- Two app numbers, traced independently from the raw file: value at the cutoff and "Other" visitor counts (verification.md).
- `PageValues` leakage, by refitting with and without it.
- The notebook gives identical numbers on two runs.
- I ran the data load and the notebook myself on my laptop.

**Unchecked**
- **The dollar assumptions.** They are not from a real store's finance team. A different discount or save rate moves the value, but not which visitors rank lowest.
- **Real mid-visit accuracy.** The data has end-of-visit totals, so I cannot test the model on half-finished visits.
- **Other years.** The year of the data is not given, and January and April are missing.

**Assisted**

The agent was Claude (Anthropic), in a chat with file and code tools.
- **What I decided:**
  - the popup decision and the mid-visit timing
  - the target, and flagging `PageValues` at the checkpoint
  - the month split, and that a missed leaver is the worse mistake
  - visitor type as the baseline column
  - the popup-budget framing, when "popup for everyone" beat every model
  - keeping the 125 duplicates after seeing they were bounces by different users
- **What the agent did:**
  - explained the assignment and helped word the proposal
  - wrote the notebook, `app.py`, and first drafts of these write-ups
  - computed the checks, and suggested the example cost numbers
  - read my course slides to match the class's methods
- **Where I overrode it:** [FILL IN in your own words. For example: the agent's first notebook dropped the 125 duplicates; after checking them against the Session 20 slides, I kept them.]
- **Where it was wrong:**
  - **It dropped the duplicates without asking whether they were real visitors.** The course treats that as a business question.
  - **Its first notebook gave the visitor-type baseline a value of $0.** The baseline has only two values, so no probability cutoff could land on 30%.
  - **Its first app rounded the cutoff to 0.06,** which changed the count of discounted buyers. I caught this when tracing numbers for the verification log.
