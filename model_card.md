# Model card: who gets the discount popup

| Framing field | |
|---|---|
| **Decision** | Show this visitor a discount popup mid-visit, or not. Popups are capped at 30% of visitors. |
| **Decider** | The online store's marketing manager. The rule is applied automatically, once per visit, thousands of times a month. |
| **Pivot** | If the popup cap is removed, showing everyone the popup beats this model, and the model is not needed. |
| **Metric** | Dollars: +$20 for each popup that reaches a visitor who would have left, −$10 for each popup to a visitor who would have bought anyway. |
| **Threshold** | Show the popup if P(buy) < 0.057. |

| Field | |
|---|---|
| **Unit of prediction** | One row per website session (one visit by one visitor). |
| **Target** | `Revenue` = 1 if the visitor completed a purchase in that session. A purchase in a later visit does not count. |
| **Data** | UCI Online Shoppers Purchasing Intention (Sakar & Kastro, 2018), CC BY 4.0. Real data. 12,330 sessions over one year: Feb, Mar, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec (no January or April). The 125 exact duplicates are kept: they are all one-page bounces by different users (see data.md). |
| **Features** | Each is marked with whether it is known at prediction time. VisitorType: yes. OperatingSystems, Browser, Region, TrafficType: yes. Weekend, SpecialDay: yes. Page counts and seconds on account, info, and product pages: partly (data has end-of-visit totals). BounceRates, ExitRates: partly. |
| **Excluded on purpose** | `PageValues`: likely leakage (see verification.md). `Month`: the test months never appear in training. `Revenue`: the target. |
| **Split** | Time split. Train on Feb–Oct (7,605 sessions, 12.3% bought); test on Nov–Dec (4,725 sessions, 20.7% bought). A random split would mix months and flatter the model. |
| **Baseline** | Two baselines. **Dummy** (`most_frequent`): 79.3% accuracy, but it identifies 0 of 976 buyers. Random popups to 30% are worth $19,573. **Visitor-type rule** (the better one): new visitors 23.3%, returning 10.7%. With popups for the 30% least likely to buy, it is worth **$19,690** (test AUC 0.530). |
| **Model** | Logistic regression, worth **$25,690** with the same 30% of popups (test AUC 0.689, train 0.747). That is **$6,000 (30%) more than the better baseline**. A random forest (`min_samples_leaf=10`) scored $26,020 (test AUC 0.703, train 0.922), only 1.3% more and with a large train/test gap, so I kept logistic regression. Strongest signal: each standard deviation higher exit rate multiplies the odds of buying by 0.21. This describes the data; it does not mean exit rate causes anything. |
| **Threshold and cost** | I assumed a $100 average order and a 10% discount, so each buyer shown the popup costs $10. I assumed the popup saves 1 in 5 leavers, so each leaver reached is worth $20. These are assumptions, not measurements. Under these costs, popups for everyone would be cheapest if there were no cap. So the 30% cap sets the threshold: P(buy) < **0.057**, the cutoff 30% of training visitors fall below. On Nov–Dec it reaches 19.0% of visitors (866 leavers, 33 buyers), worth $16,990. Precision 96.3%, recall 23.1%. |
| **Where it is weakest** | New visitors: AUC **0.669** on 754 test visits. "Other" visitors: only 1 training row. |
| **Do not use it for** | Deciding who gets a *bigger* discount, judging individual customers, or any month without re-setting the cutoff first. Holiday traffic already pulled popups down from 30% to 19%. |
| **What would change the recommendation** | Removing the popup cap, which makes popups for everyone win at the assumed $10/$20 costs. Or the model's gain over the visitor-type rule at the cap dropping below about 5%. |

*Built with help from Claude (AI); see disclosure.md.*
