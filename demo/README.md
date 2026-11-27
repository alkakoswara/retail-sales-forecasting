# Retail forecast demo

Four tabs: new seven-day forecast simulation, frozen evaluation summary, historical results viewer, and limitations. Indonesian UI; XGBoost fixed snapshot from30 November2011. Not an inventory recommendation.

Run with Python3.13 after installing requirements into a separate environment:

    streamlit run demo/app.py

For Streamlit Community Cloud, select demo/app.py and Python3.13. Do not copy raw workbook, .venv, full S14 output folder, training snapshots or practice notebooks into this repo.

assets/ contains only selected replay fields, selected existing evaluation scores, one unchanged native model, seven golden verification rows and a provenance manifest. No fitting, raw-data processing or aggregate scoring occurs at app startup. Numeric inputs/predictions are not silently rounded or clipped. New input is one day's target units and forecast horizon; dates and identities are not predictors. The model does not read a full history. Validation scores from rolling evaluation do not establish current fixed-model accuracy.

See ATTRIBUTION.md for the dataset source, license and changes. This repository is a demo distribution, not the complete from-zero training notebook or Docker training environment.
