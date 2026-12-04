# Data note

**Source:** [Online Shoppers Purchasing Intention Dataset](https://archive.ics.uci.edu/dataset/468), UCI Machine Learning Repository. Sakar, C. & Kastro, Y. (2018). https://doi.org/10.24432/C5F88Q

**License:** Creative Commons Attribution 4.0 (CC BY 4.0). Sharing and adapting are allowed with credit, which is given above.

**How I got it:** I downloaded the zip from the UCI page and unzipped it. The file is `online_shoppers_intention.csv`, stored unchanged in `data/`.

**Size:** 12,330 rows × 18 columns: 17 candidate features plus the target `Revenue`. Each row is one session, and UCI says each session belongs to a different user over a one-year period. No column identifies a person. `isnull()` finds 0 missing values.

**Target:** `Revenue` (True/False) = whether the session ended in a purchase. It was recorded, not computed by anyone from the other columns. Base rate: 15.5% (1,908 of 12,330).

## Three problems the file hid, and what I did

| # | Problem | How I found it | What I did |
|---|---|---|---|
| 1 | **125 exact duplicate rows.** | `raw.duplicated().sum()` | **Kept them.** I looked at what the duplicates contain: every one is a one-page bounce (1–2 product pages, 0 seconds, bounce and exit rate 0.2, no purchase). UCI says each session is a different user, and many visitors bounce off one page the same way. So these are real, different visitors, like the Telco duplicates in Session 20, not copied rows like the Audi file in Session 17. Dropping them would remove real bounces and make visitors look more likely to buy. |
| 2 | **Month spelled two ways.** "June" is spelled out, while every other month is abbreviated ("Feb", "Mar", …). | `raw["Month"].unique()` | Renamed "June" to "Jun". January and April are missing entirely, so only 10 months are present. |
| 3 | **Numbers posing as categories.** `OperatingSystems`, `Browser`, `Region`, and `TrafficType` are codes (1, 2, 3…), not amounts. Browser 10 is not "more" than browser 2, the same way store 101 + 102 means nothing. | Checking the counts (8 to 20 distinct values each) | Converted them to text and one-hot encoded them. Rare codes (under 20 training rows) are grouped together. |

**Also noticed:**
- The "Other" visitor type appears **once** in Feb–Oct but **84 times** in Nov–Dec, so the model has barely seen it.
- Purchase rates shift by month: 25.4% in November vs. about 10–12% in March, May, and December. That's why the test months buy more (20.7%) than the training months (12.3%).
