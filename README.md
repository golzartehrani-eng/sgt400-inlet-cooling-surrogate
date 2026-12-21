# Machine learning for thermal-limit assessment and constraint-aware inlet-air cooling analysis of a Siemens SGT-400 gas turbine

Code accompanying the manuscript

> R. Golzar Tehrani, M. Nejatolahi, *Machine Learning for Thermal-Limit Assessment and Constraint-Aware Inlet-Air Cooling Analysis of a Siemens SGT-400 Gas Turbine* (submitted to *Energy*).

Repository: https://github.com/golzartehrani-eng/sgt400-inlet-cooling-surrogate

Archived version: **DOI to be added after the Zenodo release** (see `docs/RELEASE_CHECKLIST.md`).

![Workflow](figures/Fig1_workflow.png)

The study uses a six-input multilayer perceptron (MLP) trained on field operating data to predict INTERDUCT TEMP AVR and EXIT TEMP, reconstructs the operating indicator T LIMIT with the plant relationship `T LIMIT = INTERDUCT TEMP AVR + 1.182 (EXIT TEMP - INLET TEMP)`, and evaluates virtual inlet-air temperature reductions. The results are **model-based (surrogate) results; they are not experimental cooling trials**.

## What is in this repository

| Path | Content |
|---|---|
| `code/sensitivity_stability.py` | Validation and robustness analyses of Sections 7.1, 7.5 and 8 (see table below) |
| `code/main_analysis.ipynb` | Main modelling notebook (model benchmark, thermal MLP, operating-state MLP, 1-10 degC scenarios, cooling envelope) - **add your own notebook here** |
| `data/README_data.md` | Description of the two datasets and the variables |
| `figures/Fig1_workflow.png` | Workflow figure (Fig. 1 of the manuscript) |
| `docs/` | Availability statement and release checklist |

## Which command reproduces which result

| Command | Reproduces | Approx. run time |
|---|---|---|
| `python code/sensitivity_stability.py --part table9 --data_dir data` | Table 9 (chronological 80/20 test on Dataset 2) | < 1 min |
| `python code/sensitivity_stability.py --part dataset2 --data_dir data` | Section 7.5: seed noise floor and period A vs B response | ~3 min |
| `python code/sensitivity_stability.py --part diurnal --data_dir data` | Table 10: day vs night ensembles, reductions of 1, 2, 3, 5, 10 degC (principal dataset) | ~2 min |
| `python code/sensitivity_stability.py --part life` | Section 8, Table 16: Monte Carlo propagation and break-even analysis (no data needed) | seconds |
| `python code/sensitivity_stability.py --part all --data_dir data` | all of the above | ~7 min |

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Data

The operating data are the property of the plant operator. See `data/README_data.md` for the files that the scripts expect (`1_final.csv`, `2.csv`) and for their availability.

## Important notes on reproducibility

* The `diurnal` part uses a simplified MAD outlier filter and therefore yields 2862 cleaned records, not the 2831 of the manuscript. To reproduce the manuscript values exactly, replace the two lines marked `NOTE` in `run_diurnal` by the cleaned data frame of the main notebook. The expected differences are small.
* All random seeds are fixed. Results are reproducible on the same package versions; different scikit-learn or NumPy versions can change the last digits of an MLP result.
* The five-input configuration of the Dataset 2 tests (FLOW not used) differs from the six-input configuration of the principal dataset, as stated in Section 7.1 of the manuscript.
* The assumed parameter ranges of the creep-life analysis (Section 8) are assumptions, not measured distributions.

## Scope and limitations

The surrogate describes the relationship between the measured operating state and the thermal states inside the operating range covered by the training data. It is not a forecasting model, and the 1 degC response was not stationary between the two chronological halves of Dataset 2 (Section 7.5 of the manuscript). Component-life values are scenarios only; blade-metal temperature, stress and a validated life assessment are outside this study.

## License

Code: MIT License (see `LICENSE`). The license applies to the code only; the operating data, procurement records and OEM documents are not covered by it.

## How to cite

See `CITATION.cff`.
