# Standalone Colab notebook

Open `Retail_Sales_Forecasting_Colab_v2.ipynb` through Colab's **File > Upload notebook**, using a Google-hosted CPU runtime. The notebook is standalone: it does not import this repository's demo or companion project modules. GPU/TPU is not required by this recipe. Run cells in stages, not Run All.

## Source data

Obtain `online_retail_II.xlsx` from [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), DOI [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D). Upload it through Colab's Files sidebar to `/content/online_retail_II.xlsx`. The project workbook SHA256 is `bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980`. Keep the historical source check enabled; investigate a mismatch rather than bypassing it.

The dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Changes include transaction routing, cohort selection, daily aggregation, analytical-zero/missing-source rules and temporal evaluation. Raw data and full runtime results are not included. No code license has been selected.

## Environment and workflow

The recorded full run used Python 3.13.18, NumPy 2.5.5, pandas 3.1.1, SciPy 1.16.3, scikit-learn 1.7.2, LightGBM 4.7.0, XGBoost 3.2.0, openpyxl 3.1.5 and matplotlib 3.10.8. It ran on hosted CPU Colab. Full-run peak RAM was not measured, and future resource availability or run duration is not guaranteed.

1. Run the runtime check. Review compatibility before enabling the optional installer. If installing, restart the session before importing the pipeline. Installation changes the temporary runtime, not a local Python environment.
2. Upload the public-source workbook. Start with `RUN_PHASE = 'PREP_ONLY'`. Run sections 1 through 8 in order. Preparation does not train models.
3. For full training, set `RUN_PHASE = 'FULL'` before a new run, restart the session, then rerun from section 1. Do not change the configuration halfway through a run. Section 9 fits 22 candidates at 13 validation origins (286 fits), then freezes predictions and native models. Section 10 selects by exact validation MAE, retaining all exact ties. Section 11 refits the family finalists at 14 test origins (28 fits when there are two finalists). Test does not reselect the winner.
4. Section 12 provides paired baseline comparisons, plots and per-ID diagnostics. Section 13 verifies integrity and creates `model_export.json`, `manifest.json` and `COMPLETE.txt`. Wait for `SELESAI` without a traceback.
5. After a completed FULL run, optionally enable `EXPORT_FULL_RESULTS` in the FULL backup cell. The archive is checked before a browser download starts. For PREP_ONLY, use only the separate preparation exporter after `PREP_COMPLETE.txt` exists. Both exporters default to disabled. Save/download the notebook separately and confirm that the result archive has finished downloading before ending the runtime.

Outputs live in a new timestamped folder under `/content/retail_notebook_runs`. Saving a notebook does not preserve those files. The notebook does not mount Drive, publish files, resume partial fits or update the deployed demo. On interruption, inspect the error and existing stage before rerunning; existing stage folders deliberately prevent silent overwrite. Keep raw workbooks, result archives and complete run folders out of Git.

## Recorded outputs and publication changes

Scientific tables and plots are retained from the completed 28 November 2026 run (Asia/Jakarta). For a safe fresh session, publication resets `RUN_PHASE` to `PREP_ONLY`, disables both exporters and installation, and clears execution counts. Thus the displayed FULL results are a saved report, not outputs of the reset defaults. Setup chatter, stale preparation-download output, browser-download JavaScript and execution metadata were removed. Training, feature, target, selection and metric logic are unchanged. The original downloaded executed notebook and full backup remain separate local records.

The run used 1,497 IDs and selected XGB_R02 in validation, with LGB_R01 as the LightGBM finalist. Test had 146,706 scheduled pairs and 125,748 valid targets (85.71%). Model coverage of 100% means all valid targets, not all scheduled pairs. Horizon 3 had no valid test targets.

| Method, full valid-target set | Test MAE | Test RMSE | Test MASE |
|---|---:|---:|---:|
| XGB_R02, validation-selected | 10.075133 | 40.813544 | 1.779293 |
| LGB_R01 | 10.068253 | 40.787922 | 1.786258 |
| Naive | 10.503117 | 53.490767 | 0.976762 |
| MA2 | 9.885986 | 46.301894 | 0.956810 |

MA2 has lower MAE and MASE than the selected ML model, while XGB_R02 has lower RMSE. Seasonal7 and MA3 also have lower MAE/MASE than both ML finalists on their respective identical paired subsets, but do not cover all valid targets. XGB_R02 beats Naive in per-ID mean MAE for 345 IDs and loses for 1,152; aggregate improvement is not broad product-level improvement. MASE is not an accuracy percentage.

The XGBoost results differ slightly from the earlier frozen demo release (test MAE 10.072375 versus 10.075133 here). The cause has not been established. The method and selected candidate agree, but exact numerical reproduction across these runs is not claimed. The demo model and its published historical metrics have not been replaced.

The final exported models have a 30 November 2011 training cutoff, not a refit through 7 December. Default predictors are origin-day units and horizon only; ID/date are not predictors. Recorded sales are not latent demand. No stock, lead time, service level, costs, uncertainty interval or current-business validation is provided.
