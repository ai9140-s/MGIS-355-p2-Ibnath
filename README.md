# mgis355-p2: Who gets the discount popup?

The app predicts which visitors to an online store are least likely to buy on their own, so a marketing manager can aim a limited number of discount popups at them. It serves a decision made on every visit, not a dashboard to browse.

- **App:** https://popup-ibnath.streamlit.app/
- **Video:** https://drive.google.com/file/d/1MnA8lSRYCpx7gUV9e1PdfCx5myu1qffF/view?usp=drive_link

## Files

| File | What it is |
|---|---|
| `app.py` | Streamlit app; loads `model.joblib` with `@st.cache_resource`, never retrains |
| `model.ipynb` | Load → check → split → baselines → models → reading the model → threshold → weakest segment → leakage check → verification |
| `model.joblib`, `app_meta.json` | Trained model and the numbers the app shows (written by the notebook) |
| `data/online_shoppers_intention.csv` | UCI data, unchanged |
| `data/test_predictions.csv` | Test-month predictions used by the app's threshold slider |
| `model_card.md`, `data.md`, `verification.md`, `disclosure.md` | Write-ups |

## Run it

```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute model.ipynb   # rebuilds model.joblib + app_meta.json
streamlit run app.py
```
