# Retail Sales Forecasting

A portfolio project that compares seven-day retail sales forecasts with simple baselines and provides an interactive Streamlit demo. It uses Online Retail II, a historical dataset from one UK online retailer.

## Current release

The `demo/` folder is ready to deploy. It contains a historical results viewer and a form that runs a saved XGBoost model on a new input. The model is a fixed snapshot with a training cutoff of **30 November 2011**. It is not a model trained on current business data.

The standalone end-to-end notebook and Docker environment are **not included yet**. This repository does not currently reproduce model training from raw data. They will be added separately; the demo is not a substitute for them.

## What the model predicts

Given the recorded target units for one ID on an origin date, the model estimates units for each of the next seven days. Its two predictors are the origin-day target value and the forecast horizon (1–7). Product identity and calendar date are not predictors. The same unit input produces the same forecast for any ID or origin date; the date only labels the output days.

The target follows the project's transaction-routing rules. It sums positive `Quantity` values in accepted transactions, without netting returns or including unresolved/excluded transactions. Missing source days stay missing. A zero under the analytical rules does not prove zero customer demand.

## Frozen evaluation results

XGB_R02 was selected during validation, before final test evaluation. The final evaluation covers 1 September–7 December 2011: 146,706 scheduled identity–origin–horizon pairs, of which 125,748 (85.71%) could be scored. Methods below use the same eligible pairs.

| Method | MAE, target units | RMSE, target units | MASE |
|---|---:|---:|---:|
| XGBoost, selected model | 10.0724 | 40.8090 | 1.7789 |
| Two-day moving average | 9.8860 | 46.3019 | 0.9568 |
| Last observed origin-day value | 10.5031 | 53.4908 | 0.9768 |

Lower values are better. MASE is not an accuracy percentage. XGBoost improves MAE over the origin-day baseline, but does not beat the two-day moving average on MAE. Benefits are uneven across IDs. There are no eligible targets at horizon3, which does not mean zero forecast error.

The evaluation used periodic refitting. The interactive form uses one fixed model snapshot, so those evaluation scores do not establish accuracy for arbitrary new inputs or future businesses.

## Repository layout

```text
retail-sales-forecasting/
├── README.md
├── .gitignore
└── demo/
    ├── app.py
    ├── cloud_data.py
    ├── requirements.txt
    ├── README.md
    ├── ATTRIBUTION.md
    └── assets/
        ├── XGB_R02.json
        ├── replay.parquet
        ├── summary.json
        ├── golden.json
        └── manifest.json
```

`replay.parquet` contains selected derived view fields, not transaction-level raw data. `summary.json` contains selected existing evaluation results. The native model bytes are unchanged. The manifest records source and distributed-file hashes. Seven golden rows check exact predictions when the model is loaded. The app does not train, tune, process raw XLSX, or recalculate aggregate test scores.

## Run the demo

Use Python3.13 in a separate virtual environment. From the repository root:

```bash
python -m pip install -r demo/requirements.txt
python -m streamlit run demo/app.py
```

The demo has four tabs: new forecast, evaluation summary, historical predictions, and limitations. See [demo details](demo/README.md).

### Streamlit Community Cloud

Select this repository, branch `main`, main file `demo/app.py`, and Python3.13 in Advanced settings. Dependencies are in `demo/requirements.txt`. The app resolves its assets relative to its own file, so it does not depend on a Windows folder or a raw dataset download at startup.

No live URL is listed yet: this release has been tested locally on Linux, but hosting still needs to be completed and checked.

## Data source and license

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository.
[Dataset page](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [DOI:10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D)

The dataset is licensed under [CC BY4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Changes include transaction filtering, cohort selection, daily aggregation, analytical-zero/missing-source rules, and temporal evaluation. See [attribution and changes](demo/ATTRIBUTION.md).

The raw workbook is not distributed in this repository. It can be obtained from the UCI dataset page. Raw placement and from-zero reproduction instructions will accompany the future notebook, rather than implying that the demo alone can train a model.

## Limits

This is an educational simulation, not an operational inventory system. Recorded sales are not latent demand. There is no stock position, lead time, service-level target, or cost model to turn predictions into purchase quantities. The app does not supply uncertainty intervals, prove profit gains, or establish suitability for current businesses. Decimal predictions are model estimates, not fractional items to order. Missing data are never silently replaced with zero.
