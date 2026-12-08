# LVReadiness standalone script: end-to-end user tutorial

This tutorial takes you from the supplied Excel workbook to a completed readiness analysis using **`lvreadiness.py`**. It covers the workbook-driven version in this folder. All assessments are entered in Excel; no built-in survey is involved.

This guide assumes you are downloading the folder from GitHub onto your own computer. You will extract the download, set up Python, run the supplied example, then prepare your own data and interpret the results. Basic familiarity with Excel is enough; the standard workflow does not require changing the analysis code or cloning the repository with Git.

An [editable Word version of this tutorial](USER_TUTORIAL.docx) is also available.

## 1. Understand what you are running

The script combines technical and organizational assessments into uncertain component success probabilities. It combines seven components through a fixed fault tree, then updates the resulting probabilities using observed top-event test outcomes.

The two stages are:

- **Prior:** what the assessment scores and model assumptions imply before using the test results.
- **Posterior:** what those probabilities imply after incorporating the test results.

The main result is a distribution of the top-event **failure probability**, `q_top`. It is not a single pass/fail certification. The script also estimates how much of that distribution satisfies a failure-probability requirement, `q_req`.

Keep these files together:

| File | Your use |
| --- | --- |
| `lvreadiness.py` | Run this script. |
| `Inputs_sheet.xlsx` | Enter assessments and run settings on `MATLAB_Input`. |
| `Indicators_Definition_v2.xlsx` | Consult the indicator definitions when assigning scores; the script does not read this file. |
| `requirements.txt` | Install the required Python libraries. |

The script does not need MATLAB, the modular Python package elsewhere in the project, or `lvreadiness_survey.py`. Excel or another compatible spreadsheet editor is useful for editing and viewing workbooks; Python reads and writes the files itself.

## 2. Extract the download and set up Python once

### Prepare the downloaded folder

1. Download the supplied folder or repository archive from GitHub and save it on your computer.
2. If the download is a ZIP file, extract it fully before opening or running its contents. On Windows, right-click the ZIP and choose **Extract All**.
3. Open the extracted folder and locate `lvreadiness.py`. If you downloaded the whole repository, look inside `Singular Python Script`. If the download contains only that folder's contents, you may already be in the correct location.
4. Confirm that `Inputs_sheet.xlsx` and `requirements.txt` are in the **same folder** as `lvreadiness.py`. Keep the reference workbook and documentation there as well.
5. Put this folder somewhere you can edit files and create subfolders. The script will create `outputs` there, and the setup commands will create `.venv` there.

Throughout this guide, **the script folder** means the extracted folder that directly contains `lvreadiness.py`, regardless of what the downloaded folder is named. Do not run from inside the ZIP or from the parent directory of the script folder. You do not need to download an existing `.venv` or `outputs` folder; these are created on your computer.

### Windows PowerShell

Use Python 3.11 or newer. If Python is not installed, install it before continuing, then open a new terminal.

In File Explorer, open the script folder, click its address bar, type `powershell`, and press Enter. This opens PowerShell in that folder. Confirm that the following command lists the three required files:

```powershell
Get-Item .\lvreadiness.py, .\Inputs_sheet.xlsx, .\requirements.txt
```

If you already have PowerShell open elsewhere, enter `cd "PASTE THE FULL PATH TO YOUR SCRIPT FOLDER HERE"`, replacing the quoted placeholder with your own extracted folder's path. Keep the quotation marks if the path contains spaces.

Then run:

```powershell
python --version
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Confirm the version is at least 3.11 before creating the environment. If `python` is unavailable but the Windows Python launcher is installed, use `py -3 --version` and `py -3 -m venv .venv` instead. Continue with the same `.venv` installation command above.

The `.venv` folder is a local Python environment. The explicit executable path below uses that environment without activating it, so no PowerShell activation-policy change is needed. Installation requires access to a package source and installs NumPy, pandas, SciPy, Matplotlib, and openpyxl.

### macOS or Linux

Open Terminal and move into the extracted script folder. Replace the example path below with the actual path to the folder containing `lvreadiness.py`; the download may have extra parent folders. Use Python 3.11 or newer.

```bash
cd "/path/to/extracted/Singular Python Script"
ls lvreadiness.py Inputs_sheet.xlsx requirements.txt
python3 --version
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

### Optional: VS Code

After creating the environment, open the extracted script folder in VS Code. Run **Python: Select Interpreter** from the Command Palette and select this folder's `.venv` interpreter. Use the terminal command in the next section to run the whole file. Running individual `# %%` sections out of order can leave variables missing or retain stale results.

## 3. Run the supplied example before editing anything

Leave the supplied workbook unchanged for this first run. In PowerShell, from the standalone-script folder:

```powershell
& ".\.venv\Scripts\python.exe" lvreadiness.py
```

On macOS or Linux:

```bash
./.venv/bin/python lvreadiness.py
```

There are no interactive questions and no command-line options for selecting inputs. The program reads the saved workbook, prints tables, and saves figures automatically. Plot windows do not need to open for the run to succeed.

The supplied workbook inspected for this tutorial contains:

| Setting or count | Supplied example |
| --- | --- |
| Lifecycle phase | `CDR` |
| Total tests, `n_test` | `3` |
| Failed tests, `k_fail` | `1` |
| Requirement, `q_req` | `0.5` |
| Assessment rows | `47` |
| Rows used / excluded | `46` / `1` |
| Distinct raters | `7` |
| Component/rater profiles | `12` |
| Prior draws / posterior resamples | `200000` / `50000` |
| Random seed | `1` |

An expected warning identifies **Excel row 46** as an excluded, unassessed indicator. This is intentional in the example and does not stop execution. The affected profile still has both a usable technical score and usable organizational scores.

Wait until the terminal prints:

```text
Saved figures, tables, and run settings to:
.../Singular Python Script/outputs/run_<timestamp>
```

That final message is the completion checkpoint. The timestamp is generated using the computer's local clock. A folder containing only some figures may be an interrupted or failed run; folder existence alone does not prove completion.

## 4. Find and check the output

Open the exact folder printed by the run. Its structure is:

```text
outputs/
  run_YYYYMMDD_HHMMSS_mmm/
    results.xlsx
    run_metadata.json
    figures/
      pool_*.png and pool_*.svg       (7 component plots, 2 formats each)
      01_prior_q_top.png and .svg
      02_posterior_q_top.png and .svg
      03_prior_vs_posterior.png and .svg
      04_prior_posterior_likelihood.png and .svg
      05_legacy_vs_exact_pool.png and .svg
```

A complete run has five worksheets in `results.xlsx`, one JSON run record, and **24 image files** representing 12 plots. PNG is convenient for viewing; SVG is useful for scalable figures in reports. Raw Monte Carlo samples are not exported.

Start with `RunInfo` in `results.xlsx`. Confirm `InputFile`, `InputSheet`, `phase_name`, `n_test`, `k_fail`, and `q_req`. Check the row counts against the example above. This catches running the wrong script, editing the wrong workbook, or forgetting to save Excel changes.

The supplied example was run successfully while preparing this tutorial on December 2, 2026. The `q_top` row gave these rounded values:

| Result | Verified example value |
| --- | --- |
| `PriorMean` | `0.376694` |
| `PostMean` | `0.370522` |
| `PostP025` to `PostP975` | `0.180643` to `0.584246` |
| `PostPmeet` at `q_req = 0.5` | `0.8861` |
| Effective sample size | About `197302` out of `200000` |

These are reference values for the supplied data, not acceptance thresholds for your own vehicle. Small numerical differences can occur across environments. In this example, the posterior mean failure probability is about 37.1%, and about 88.6% of posterior draws satisfy the example's 50% failure-probability limit. Section 7 explains why those percentages answer different questions. The completed run also contained all five worksheets and all 24 figure files.

## 5. Prepare your own input workbook

Back up the supplied workbook before editing it. Keep the working file named `Inputs_sheet.xlsx` beside `lvreadiness.py`. Open the **`MATLAB_Input`** worksheet and preserve its header row. Other worksheets are not read.

The default input location is relative to the script, not the terminal's current directory. Saving a workbook under a new name does not make the script use it automatically.

### 5.1 Enter the run-wide settings

| Exact column heading | What to enter | Rule |
| --- | --- | --- |
| `Lifecycle Phase` | `SFR`, `PDR`, `CDR`, `TRR`, or `SVR` | One phase for the entire run. Phase values are case-insensitive. |
| `n_test` | Total number of relevant binary top-event tests | Nonnegative integer. |
| `k_fail` | Number of those tests that failed | Integer from zero through `n_test`. |
| `q_req` | Maximum acceptable top-event failure probability | Number from zero through one. |

The simplest layout puts these four settings in the first data row and leaves the rest of their columns blank. Repeated entries are allowed only if every nonblank value in each setting column agrees. Use the exact headers, including the space and capitalization in `Lifecycle Phase`.

For example, `n_test = 10`, `k_fail = 2`, and `q_req = 0.05` means two failures in ten tests and a failure-probability requirement of 5%. Enter `0.05`, not `5`, for that requirement.

For a run without test evidence, use `n_test = 0` and `k_fail = 0`. The weights are then uniform. Posterior summaries can still differ slightly from prior summaries because the program resamples a finite number of rows.

Use evidence corresponding to the modeled top event. The input format has no component-test column or separate evidence setting for each branch. Document how you selected the tests outside the workbook if that rationale matters to your study.

### 5.2 Enter one indicator assessment per row

| Exact column heading | What to enter |
| --- | --- |
| `Branch` | The component's branch from the next table. |
| `Component` | One of the seven component names below. |
| `Indicator` | A nonblank indicator name. |
| `Cat` | `T` for technical or `O` for organizational. |
| `Z` | Numeric assessment score from 0 to 4, inclusive. Decimal scores are accepted. |
| `RaterID` | A consistent, nonblank identifier for the assessor, such as `R01`. |
| `Status` | Optional; use `Unable to assess` only when the score cannot be provided. |

Use these standard component names and branch assignments:

| Branch | Component | Output node |
| --- | --- | --- |
| Design | Concept | `q_C` |
| Design | Design Verification | `q_Vd` |
| Implementation | Manufacturing | `q_M` |
| Implementation | Assembly and Integration | `q_I` |
| Implementation | Impl. Verification | `q_Vi` |
| Operation | Operation Setup | `q_S` |
| Operation | Operation Execution | `q_E` |

All seven components are required. Raters may assess different subsets of components, but **every component/rater pair present in the workbook must retain at least one scored `T` row and one scored `O` row**. A different rater's organizational score cannot complete a profile missing its own organizational score.

Keep a rater's ID spelling and capitalization consistent: `R01` and `r01` form different groups. Within one component/rater pair, each indicator name must be unique, even across `T` and `O`. Indicator duplicates are compared without regard to capitalization. Different raters can assess the same indicator.

For example, these rows form one valid profile, but are only an illustration; a complete workbook still needs all seven components:

| Branch | Component | Indicator | Cat | Z | RaterID | Status |
| --- | --- | --- | --- | --- | --- | --- |
| Design | Concept | Physical feasibility | T | 3 | R01 | |
| Design | Concept | Robustness | T | 4 | R01 | |
| Design | Concept | Engineering capability | O | 3 | R01 | |

This profile has `Z_T = (3 + 4) / 2 = 3.5` and `Z_O = 3`. Technical and organizational scores are averaged separately. Consult the reference workbook for the meaning of individual indicators; the script validates labels and numeric bounds, but does not check scores against that reference workbook.

### 5.3 Handle an indicator that cannot be assessed

Enter `Unable to assess` in `Status` and clear `Z` completely. Keep the component, branch, indicator, category, and rater ID filled. The script excludes that row from the averages and reports it in a warning.

- A blank score without this status is an error.
- A score of `0` is a real assessment and is included in the average.
- Text such as `N/A` or `Unknown` in `Status` does not exclude a row.
- A row marked `Unable to assess` with a filled score is an error.
- Exclusions must still leave both categories represented in that profile.

Save the workbook before running. Closing it after saving is a useful way to avoid file-access conflicts. Do not replace missing knowledge with zero merely to get past validation.

## 6. Run your analysis and confirm the inputs were used

Run the same command as in Section 3. Each successful run writes a new timestamped output folder.

Review the terminal for exceptions and warnings, then check these worksheets:

1. **`RunInfo`:** confirm the evidence, phase, requirement, sample counts, input path, and exclusion counts.
2. **`RaterParameters`:** verify each expected component/rater profile appears, with sensible `Z_T`, `Z_O`, `NUsedRows`, and `NExcludedRows`.
3. **`NodeSummary`:** find `q_top` and read the prior and posterior results as described below.

The script does not save a copy of the input workbook in the run folder. Preserve that input separately before changing it for another scenario.

## 7. Read the results correctly

### 7.1 Start with the top event

In `NodeSummary`, find the row where `Node` is `q_top`.

| Column | Meaning |
| --- | --- |
| `PriorMean` / `PostMean` | Mean top-event failure probability before / after evidence. |
| `PriorMedian` / `PostMedian` | Median of the corresponding probability distribution. |
| `PriorStd` / `PostStd` | Spread of the sampled probabilities. |
| `PostP025` and `PostP975` | Bounds of the central 95% posterior interval for failure probability. |
| `PostP95` | The 95th percentile, a one-sided upper summary; it is not the upper bound of the central 95% interval. |
| `PostPmeet` | Estimated posterior probability that `q_top <= q_req`. |
| `PostPexc` | Estimated posterior probability that `q_top > q_req`; equals `1 - PostPmeet`. |

The `Prior` versions have the same interpretation before incorporating test outcomes. Requirement columns are blank for components and branches because `q_req` applies only to the top event.

For illustration, if `q_req = 0.05` and `PostPmeet = 0.80`, then 80% of the posterior draws have failure probability at or below 5%. This does **not** mean the launch has an 80% probability of success. `1 - PostMean` is the corresponding model-based mean success probability; it answers a different question. This illustration is not a result from the supplied workbook.

The interval describes uncertainty about a probability. Monte Carlo rows are possible sets of probabilities, not individual physical launches. Neither a chosen requirement nor a high `PostPmeet` independently validates the model.

### 7.2 Inspect components and pooling

`RaterParameters` contains one row per component/rater pair. `alpha_p` and `beta_p` describe a Beta distribution for component **success** probability. `WeightWithinComponent` is equal for each profile in that component; a rater with more indicator rows does not automatically receive more pooling weight.

`PoolSummary` contains one row per component:

- `PoolMeanP` is the pooled mean **success** probability.
- `WithinRaterVariance` describes the average uncertainty within the individual distributions.
- `BetweenRaterVariance` describes differences between their means.
- `PoolVariance` is their sum.
- `MomentMatchedAlpha` and `MomentMatchedBeta` describe a reporting approximation. The actual Monte Carlo draws use the original mixture of profile distributions.

The component rows in `NodeSummary` use **failure** probabilities, so their means have the opposite direction from `PoolMeanP`: lower failure is better. Small differences from exactly `1 - PoolMeanP` are expected because `NodeSummary` uses sampled values.

The branch rows are `q_dsgn`, `q_impl`, and `q_op`. Their failure probabilities combine the components in each branch through OR gates; `q_top` combines those branches. The code uses products of success probabilities under its independence assumptions. Merely adding a new component row in Excel does not extend the fault tree.

### 7.3 Check effective sample size

Read `EffectiveSampleSize` in `RunInfo` or the terminal. It measures how broadly the prior draws contribute to the weighted update. It is separate from both the number of physical tests and the number of posterior resamples.

The script warns when it falls below 1% of `n_prior` (2,000 at the default 200,000 draws). Increase `n_prior` and inspect stability when this warning occurs. Increasing only `n_posterior` does not create better coverage of the prior. Persistent low effective sample size merits examination of whether the assessment-based prior adequately supports the observed evidence.

### 7.4 Read the figures

| Figure | What to look for |
| --- | --- |
| `pool_<component>` | Individual raters and the pooled prior on the success-probability axis. Separation among rater curves shows disagreement. |
| `01_prior_q_top` | Assessment-based uncertainty in failure probability. |
| `02_posterior_q_top` | Uncertainty after applying test evidence. |
| `03_prior_vs_posterior` | Direction and size of the change following evidence. |
| `04_prior_posterior_likelihood` | Prior, posterior, and the normalized likelihood from test evidence. The likelihood curve alone is not a posterior. |
| `05_legacy_vs_exact_pool` | Comparison of the two methods' prior top-event distributions. |

Histogram height is a probability density, not a probability at that exact horizontal value. Density can exceed one. The label `pdf` means probability density function, not an exported PDF document.

`PoolingComparison` compares averaging profile scores first against the primary **Exact equal-weight linear pool** method. It includes prior and posterior summary values, while figure 05 shows the priors. The methods use separate random draws, so small differences can include simulation noise. This comparison does not replace the primary analysis in `NodeSummary`.

## 8. Know which settings to change

For ordinary analyses, change the workbook's scores, phase, test counts, and requirement. These settings are read afresh on every run.

Advanced settings live in the numbered sections of `lvreadiness.py`:

| Section | Setting | Default / use |
| --- | --- | --- |
| 2 | `input_file`, `input_sheet` | Select a differently named input workbook or worksheet if needed. |
| 3 | `random_seed` | `1`; repeatable random draws in the same environment with identical inputs and ordering. |
| 3 | `n_prior` | `200_000`; increase for greater Monte Carlo coverage, with more time and memory. |
| 3 | `n_posterior` | `50_000`; number of weighted resamples. |
| 4–5 | Score mappings and phase multipliers | Model assumptions; changes alter the meaning of the analysis. |
| 22 | `histogram_bins` | `200`; affects histogram display, not computed summaries. |

For example, to use a separate scenario workbook beside the script, change the existing assignment in Section 2 to:

```python
input_file = script_dir / "Inputs_scenario_A.xlsx"
```

Record that code change with your results. There is no `--input` option. Keep sample counts as positive integers. Changing only `q_req` changes the requirement summaries, not the likelihood or sampled distributions.

At a fixed profile mean, the lifecycle multiplier changes Beta strength and hence uncertainty. The factors are SFR `0.7`, PDR `1.0`, CDR `1.3`, TRR `1.6`, and SVR `2.0`. A later phase does not directly increase the mapped mean. Technical and organizational mappings, the mean clipping range of `0.01–0.99`, independent component priors, and equal profile weights are assumptions of this implementation.

## 9. Troubleshoot a stopped or questionable run

Read the final exception message in the terminal first. When an error reports Excel row numbers, row 1 is the header, so those numbers refer directly to the worksheet.

| Symptom or message | What to check or do |
| --- | --- |
| `python` is not recognized or opens the Store | Use an installed Python interpreter or `py -3`, then create the local environment. |
| `ModuleNotFoundError` | Run the dependency-install command using the same `.venv` executable you use to launch the script. |
| `numpy` has no attribute `trapezoid` | This script needs NumPy 2.0 or newer; reinstall from `requirements.txt` in the selected environment. |
| `Input workbook not found` | Check Section 2 and the workbook's actual filename and location beside the script. |
| Worksheet not found / missing column | Restore `MATLAB_Input` and the exact required headers. |
| Phase or setting must contain one unique value | Remove conflicting repeated settings. A run uses one phase and one evidence set. |
| `Invalid Z at Excel rows ...` | Use numeric scores in `[0, 4]`, or explicitly mark unassessed rows and leave their scores blank. |
| `Rows marked Unable to assess must have blank Z` | Clear the score or correct the status. |
| Missing or unknown component / wrong branch | Check all seven names and their branch assignments in Section 5. |
| `Duplicate indicator within ...` | Remove the duplicate or correct the indicator/rater attribution. Case-only differences do not make indicator names unique. |
| `needs at least one T and one O score` | Check that specific component/rater pair after exclusions. |
| Low posterior effective sample size | Increase `n_prior`, rerun, and compare the stability of relevant summaries. |
| Likelihoods are zero or invalid | Check the evidence. Large counts can cause numerical underflow in the direct likelihood calculation, or samples may not support the evidence. A code-level numerical review may be needed; do not change real test counts to force a run through. |
| Plotting likelihoods are zero or invalid | The likelihood curve failed normalization. Treat the output folder as incomplete; final workbook and metadata exports occur after plotting. |
| Permission or file-access error | Save and close workbooks, check write access to the script folder, and rerun. |
| Results seem unchanged after editing Excel | Save the workbook, confirm `InputFile` in the new run, and open the newly printed output folder. |

The direct likelihood is `q**k_fail * (1 - q)**(n_test - k_fail)`. The main update, the comparison update, and the plotting curve each check for invalid or zero normalization. Increasing sample counts is not a guaranteed remedy for floating-point underflow.

## 10. Preserve and report a completed analysis

For each scenario, retain the exact input workbook, the version of `lvreadiness.py` used, and the entire output folder. The JSON record stores settings and counts, but not the original assessment rows or installed library versions.

To record the installed packages from PowerShell, run this from the standalone folder and replace the placeholder with the completed run's actual folder name:

```powershell
& ".\.venv\Scripts\python.exe" -m pip freeze > "outputs\run_<timestamp>\environment.txt"
```

Also record the Python version. Keep the seed and environment consistent when comparing runs, and preserve worksheet row order for the closest repeatability. Identical seeds do not reproduce MATLAB's exact random draws, and cross-version numerical identity is not guaranteed.

A useful report records:

- Scenario and lifecycle phase; workbook and code version used.
- Number of raters, profiles, scored indicators, and exclusions.
- Test evidence (`k_fail` out of `n_test`) and the chosen `q_req`.
- `q_top` prior and posterior means, posterior central 95% interval, and `PostPmeet`.
- Sample counts, seed, effective sample size, and any unresolved warnings.
- The assumptions and evidence-selection rationale relevant to interpreting the result.

Suggested reporting sentence, with values filled from your own run:

> Using [phase] assessments and [k_fail] failures in [n_test] tests, the model estimated a posterior mean top-event failure probability of [PostMean], with a central 95% interval of [PostP025, PostP975]. The posterior probability of meeting the requirement q_top ≤ [q_req] was [PostPmeet]. The run used [N] prior draws and [Mpost] posterior resamples, with effective sample size [EffectiveSampleSize].

For implementation details, see the [flowchart and input/output guide](flowchart_and_inputs_outputs.md). For the short setup reference, see the [README](README.md).
