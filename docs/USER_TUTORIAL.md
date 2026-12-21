# LVReadiness User Tutorial

This tutorial takes you from the supplied Excel workbook to a completed readiness analysis using **`lvreadiness.py`**. It covers the workbook-driven version in the script folder. All assessments are entered in Excel; no built-in survey is involved.

This guide assumes you are downloading the folder from GitHub onto your own computer. You will extract the download, set up Python, run the supplied example, then prepare your own data and interpret the results. Basic familiarity with Excel is enough; the standard workflow does not require changing the analysis code or cloning the repository with Git.

An [editable Word version of this tutorial](USER_TUTORIAL.docx) is also available.

## 1. Understand what you are running

The script combines technical and organizational assessments into uncertain component success probabilities. It combines seven components through a fixed fault tree, then updates the resulting probabilities using observed top-event test outcomes.

The two stages are:

- **Prior:** what the assessment scores and model assumptions imply before using the test results.
- **Posterior:** what those probabilities imply after incorporating the test results.

The main result is a distribution of the top-event **failure probability**, `q_top`. It is not a single pass/fail certification. The script also estimates how much of that distribution satisfies a failure-probability requirement, `q_req`.

Files used in this guide

| File | Your use |
| --- | --- |
| `lvreadiness.py` | Run this script. |
| `Inputs_sheet.xlsx` | Enter assessments and run settings on `Assessments`. |
| [`Indicators_Definition_v2.xlsx`](Indicators_Definition_v2.xlsx) | Consult the indicator definitions when assigning scores; the script does not read this file. |
| `requirements.txt` | Install the required Python libraries. |

Use Excel or another compatible spreadsheet editor to prepare input workbooks and review the results.

## 2. Extract the download and set up Python once

### Prepare the downloaded folder

1. Download the supplied folder or repository archive from GitHub and save it on your computer.
2. If the download is a ZIP file, extract it fully before opening or running its contents. On Windows, right-click the ZIP and choose **Extract All**.
3. Open the extracted folder and locate `lvreadiness.py`. If you downloaded the whole repository, look inside `Singular Python Script`. If the download contains only that folder's contents, you may already be in the correct location.
4. Confirm that `Inputs_sheet.xlsx` and `requirements.txt` are in the **same folder** as `lvreadiness.py`.
5. Put this folder somewhere you can edit files and create subfolders. The script will create `outputs` there, and the setup commands will create `.venv` there.

Throughout this guide, **the script folder** means the extracted folder that directly contains `lvreadiness.py`, regardless of what the downloaded folder is named. Do not run from inside the ZIP or from the parent directory of the script folder. You do not need to download an existing `.venv` or `outputs` folder; these are created on your computer.

Run `lvreadiness.py` in VS Code or from a terminal. Choose one setup method below. For your first run, leave `Inputs_sheet.xlsx` unchanged. On later runs, save the workbook and run the Python file again.

### VS Code

1. Install Python 3.12 and the Microsoft **Python** extension for VS Code. Python 3.11 or newer is supported.
2. In VS Code, choose **File → Open Folder** and open `Singular Python Script` (the folder containing `lvreadiness.py` and `requirements.txt`).
3. Open the Command Palette with **Ctrl+Shift+P** on Windows or Linux, or **Cmd+Shift+P** on macOS.
4. Choose **Python: Create Environment → Venv**. If this folder already has a `.venv`, skip to step 6.
5. Select Python 3.12 and choose `requirements.txt` if prompted.
6. Open `lvreadiness.py`. In the Command Palette, choose **Python: Select Interpreter** and select the `.venv` inside the script folder.
7. Choose **Terminal → New Terminal**. Confirm the prompt shows `(.venv)` and the terminal is in the script folder. Run the following command even if VS Code already installed packages. It checks for missing dependencies and installs them.

   ```sh
   python -m pip install -r requirements.txt
   ```

8. Once installation finishes, return to `lvreadiness.py` and choose **Run Python File in Terminal**.

Repeat step 7 only when you set up a new environment or the requirements change. For later runs with the same interpreter, start at step 8.

If VS Code reports “Failed to create virtual environment” or “spawn EPERM” on Windows, follow the PowerShell steps below to create .venv and install the packages. Then use Python: Select Interpreter to choose `.venv\Scripts\python.exe` and run lvreadiness.py. If .venv is incomplete, close VS Code and rename that folder to an unused backup name before retrying.

#### What the five packages do

| Package | Role in the analysis |
| --- | --- |
| NumPy | Performs numerical calculations and draws Monte Carlo samples. |
| pandas | Organizes assessment data and builds result tables. |
| SciPy | Calculates Beta probability densities for the component plots. |
| Matplotlib | Draws the probability distributions and Fault Tree. |
| openpyxl | Reads Excel inputs and writes formatted results workbooks. |

### Windows PowerShell

Use Python 3.11 or newer. If Python is not installed, install it before continuing, then open a new terminal.

In File Explorer, open the script folder, click its address bar, type `powershell`, and press Enter. This opens PowerShell in that folder. Confirm that the following command lists the three required files:

```powershell
Get-Item .\lvreadiness.py, .\Inputs_sheet.xlsx, .\requirements.txt
```

If you already have PowerShell open elsewhere, enter `cd "PASTE THE FULL PATH TO YOUR SCRIPT FOLDER HERE"`, replacing the quoted placeholder with your own extracted folder's path. Keep the quotation marks if the path contains spaces.

Run `python --version` first. Confirm that it reports Python 3.11 or newer before running:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Confirm the version is at least 3.11 before creating the environment. If `python` is unavailable but the Windows Python launcher is installed, use `py -3 --version` and `py -3 -m venv .venv` instead. Continue with the same `.venv` installation command above.

The `.venv` folder is a local Python environment. The explicit executable path below uses that environment without activating it, so no PowerShell activation-policy change is needed. Installation requires access to a package source and installs NumPy, pandas, SciPy, Matplotlib, and openpyxl.

### macOS or Linux

Open Terminal and move into the extracted script folder. Replace the example path below with the actual path to the folder containing `lvreadiness.py`; the download may have extra parent folders. Run `python3 --version` first. If it reports an older Python, use your supported executable, such as `python3.12`, to create the environment.

```bash
cd "/path/to/extracted/Singular Python Script"
ls lvreadiness.py Inputs_sheet.xlsx requirements.txt
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

### Optional Windows launcher

If you prefer an automated setup, double-click `Run LVReadiness.cmd` in the extracted script folder. It checks Python, sets up the environment, installs missing packages and runs the same lvreadiness.py file. If it stops, read the message above “Press any key” to see which step failed.

## 3. Run the supplied example before editing anything

Leave the supplied workbook unchanged for this first run. In PowerShell, from the standalone-script folder:

```powershell
& ".\.venv\Scripts\python.exe" lvreadiness.py
```

On macOS or Linux:

```bash
./.venv/bin/python lvreadiness.py
```

The program reads the saved workbook, prints a compact top-event summary, and saves figures. Plot windows do not need to open for the run to succeed. You can use **Run Python File in Terminal** in VS Code with the selected interpreter.

The bundled workbook describes the illustrative Company B baseline.

| Setting or count | Supplied example |
| --- | --- |
| Lifecycle phase | `PDR` |
| Total tests, `n_test` | `10` |
| Failed tests, `k_fail` | `3` |
| Requirement, `q_req` | `0.5` |
| Assessment rows | `150` |
| Rows used / excluded | `148` / `2` |
| Distinct raters | `35` |
| Component/rater profiles | `35` |
| Prior draws / posterior resamples | `200000` / `50000` |
| Random seed | `1` |

The example excludes unassessed Excel rows 79 and 121. Both profiles still have technical and organizational scores. You should also see three group warnings at the default 1.0-point cutoff. Section 7.2 explains the values and what to review.

Wait until the terminal prints:

```text
Saved results to .../Singular Python Script/outputs/run_<timestamp>
```

That final message is the completion checkpoint. By default, the folder uses a timestamp from the computer's local clock. A folder containing only some figures may be an interrupted or failed run; folder existence alone does not prove completion.

## 4. Find and check the output

Open the exact folder printed by the run. Its structure is:

```text
outputs/
  run_YYYYMMDD_HHMMSS_mmm/
    results.xlsx
    run_metadata.json
    figures/
      01_top_event_update.png and .svg
      02_fault_tree.png and .svg
      components/
        pool_*.png and pool_*.svg
```

Open `TopEventSummary` in `results.xlsx`, then the two numbered figures. The workbook also has four detail sheets, and the seven component plots are under `figures/components/`. PNG is convenient for viewing. SVG is useful for scalable figures in reports. The workbook stores the full numeric values behind its display formatting. Raw Monte Carlo draws are not exported.

Start with `RunInfo` in `results.xlsx`. Confirm `InputFile`, `InputSheet`, `phase_name`, `n_test`, `k_fail`, `q_req` and `RaterWarningGap`. Check the row counts against the example above. This catches running the wrong script, editing the wrong workbook, or forgetting to save Excel changes.

The Company B baseline gives these rounded values in the `q_top` row of `NodeSummary`:

| Result | Verified example value |
| --- | --- |
| `PriorMean` | `0.613616` |
| `PostMean` | `0.464182` |
| `PostP025` to `PostP975` | `0.246185` to `0.679341` |
| `PostPmeet` at `q_req = 0.5` | `0.6192` |
| Effective sample size | About `84159` out of `200000` |

These are reference values for the supplied data, not acceptance thresholds for your own vehicle. Small numerical differences can occur across environments. The posterior mean failure probability is about 46.4%. About 61.9% of posterior draws satisfy the 50% failure-probability limit. Section 7 explains why those percentages answer different questions.

## 5. Prepare your own input workbook

Back up the supplied workbook before editing it. Preserve the header row on the tab that contains the assessments. The script reads only the selected tab.

For the VS Code Run or Debug button, set `workbook_name` and `worksheet_name` near the top of `lvreadiness.py` in **Section 2**. The defaults are `Inputs_sheet.xlsx` and `Assessments`. Relative paths start beside the script. The terminal prints the workbook and tab in use.

### 5.1 Enter the run-wide settings

On Assessments, edit the yellow cells. Enter scores and rater IDs in E2:F151, the phase in G2:G151, test counts and the failure limit in H2:J2, and status and evidence in K2:L151. Headers, columns A through D and the other cells are locked. For structural changes, work on a copy and choose Review > Unprotect Sheet. No password is required.

| Exact column heading | What to enter | Rule |
| --- | --- | --- |
| `Lifecycle Phase` | `SFR`, `PDR`, `CDR`, `TRR`, or `SVR` | One phase for the entire run. Phase values are case-insensitive. |
| `n_test` | Total number of relevant binary top-event tests | Nonnegative integer. |
| `k_fail` | Number of those tests that failed | Integer from zero through `n_test`. |
| `q_req` | Maximum acceptable top-event failure probability | Number from zero through one. |

In the supplied template, replace all existing phase entries in column G when changing the phase. Leave H3:J151 blank. In a custom workbook, the script accepts one or more entries per setting if all nonblank values agree. Preserve the exact column headings.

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
| `Status` | Choose `Scored` for a numeric score or `Unable to assess` for an unscored row. Optional for older workbooks with numeric scores. |
| `Assessment` | Optional free text for supporting evidence. You can enter `Not enough information`. |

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

Choose `Unable to assess` from the `Status` dropdown and clear `Z` completely. Keep the component, branch, indicator, category, and rater ID filled. The script excludes that row from the averages and reports it in a warning.

When converting a Qualtrics response, derive `Z` and `Status` from the score response. Copy supporting evidence into `Assessment`. Evidence text such as `Not enough information` does not by itself exclude a row.

- A blank score without this status is an error.
- A score of `0` is a real assessment and is included in the average.
- Text such as `N/A` or `Unknown` in `Status` does not exclude a row.
- A row marked `Unable to assess` with a filled score is an error.
- Exclusions must still leave both categories represented in that profile.

Save the workbook before running. Closing it after saving is a useful way to avoid file-access conflicts. Do not replace missing knowledge with zero merely to get past validation.

## 6. Run your analysis and confirm the inputs were used

Run the same command as in Section 3. Each successful run writes a new output folder. Set `run_name` in Section 2 or pass `--run-name "Company B baseline"` to name it. A blank name uses a timestamp. Reusing a name adds a suffix.

Review the terminal for exceptions and warnings, then check these worksheets:

1. **`RunInfo`:** confirm the evidence, phase, requirement, sample counts, input path, and exclusion counts.
2. **`RaterParameters`:** verify each expected component/rater profile appears, with sensible `Z_T`, `Z_O`, `NUsedRows`, and `NExcludedRows`.
3. **`TopEventSummary`:** compare the prior and posterior top-event statistics. Use `NodeSummary` for the detailed values and other nodes.

The script does not save a copy of the input workbook in the run folder. Preserve that input separately before changing it for another scenario.

## 7. Read the results correctly

### 7.1 Start with the top event

The Excel limit q_req is called q_threshold in Python. “Probability above threshold” is the fraction of draws where q_top strictly exceeds the limit. A draw exactly at the limit meets it. With the example limit of 0.50, about 38.1% of posterior draws exceed the limit. The posterior mean failure probability is 46.4%.

Open `TopEventSummary` for the two-row comparison. Its mean, SD, median, 95th percentile, and probability above the threshold come from the `q_top` row in `NodeSummary`. Use that detail sheet for the central interval and probability of meeting the requirement.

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

#### How to read group warnings in the terminal

Each warning identifies an indicator where the group gap exceeds the cutoff. Equation 26 averages the absolute score differences across all distinct pairs for that indicator. The script skips unassessed responses and requires at least two scores.

```text
Group warnings | Threshold (points) = 1

Design Verification
  Model credibility | Group gap 1.20

Assembly and Integration
  Process control | Group gap 1.17

Operation Setup
  External condition criteria | Group gap 1.17
```

For Model credibility, the five scores in Table 5 of the paper are 1, 1, 2, 3 and 3. The 10 distinct pairs have absolute differences totaling 12 points. The group gap is 12 ÷ 10 = 1.20 points, which exceeds the example cutoff of 1.00. A cutoff of 1.20 or higher would suppress this warning.

To investigate, use Find in the Assessments worksheet to locate the indicator. Check the component in column B and compare the evidence in column L across the matching rows. The warning applies to the group as a whole.

Set rater_warning_gap in USER SETTINGS in Section 2 of lvreadiness.py. The cutoff is a software setting separate from Equation 26. It affects only the warnings. Scores, weights and failure probabilities stay unchanged.

#### Component and pooling results

`RaterParameters` contains one row per component/rater pair. `alpha_p` and `beta_p` describe a Beta distribution for component **success** probability. `WeightWithinComponent` is equal for each profile in that component; a rater with more indicator rows does not automatically receive more pooling weight.

`PoolSummary` contains one row per component:

- `PoolMeanP` is the pooled mean **success** probability.
- `WithinRaterVariance` describes the average uncertainty within the individual distributions.
- `BetweenRaterVariance` describes differences between their means.
- `PoolVariance` is their sum.

The component rows in `NodeSummary` use **failure** probabilities, so their means have the opposite direction from `PoolMeanP`: lower failure is better. Small differences from exactly `1 - PoolMeanP` are expected because `NodeSummary` uses sampled values.

The branch rows are `q_dsgn`, `q_impl`, and `q_op`. Their failure probabilities combine the components in each branch through OR gates; `q_top` combines those branches. The code uses products of success probabilities under its independence assumptions. Merely adding a new component row in Excel does not extend the fault tree.

### 7.3 Check effective sample size

Read `EffectiveSampleSize` in `RunInfo` or the terminal. It measures how broadly the prior draws contribute to the weighted update. It is separate from both the number of physical tests and the number of posterior resamples.

The script warns when it falls below 1% of `n_prior` (2,000 at the default 200,000 draws). Increase `n_prior` and inspect stability when this warning occurs. Increasing only `n_posterior` does not create better coverage of the prior. Persistent low effective sample size merits examination of whether the assessment-based prior adequately supports the observed evidence.

### 7.4 Read the figures

In the update plot, compare the area to the right of the dashed limit before and after tests. Component curves use success probability, so farther right means higher success.

| Figure | What to look for |
| --- | --- |
| `01_top_event_update` | Overlaid prior and posterior histograms and the normalized test likelihood. |
| `02_fault_tree` | Prior mean failure probability (SD) at all nodes, with posterior values at the top event. |
| `components/pool_<component>` | Individual rater distributions and the exact pooled prior for component success probability. The plot gives the pooled mean and variance. |

Histogram height is a density, which can exceed one. The area over an interval gives the probability for that interval. The normalized likelihood shows how the test evidence weights different failure probabilities.


#### How tests change the failure estimate

![Blue prior and orange posterior distributions with a dashed limit at 0.50](figures/01_top_event_update.png)

*Compare the area to the right of the dashed line. About 80% of the blue prior draws exceed the 50% failure limit. After 3 failures in 10 tests, about 38% of the orange posterior draws exceed it. The black curve shows which failure probabilities best fit the tests.*

#### How to read the Fault Tree

![Fault Tree with stars on Design Verification and Implementation](figures/02_fault_tree.png)

*Read each row separately. The darkest component is Design Verification (17%). The darkest branch is Implementation (35%).*

Start at the bottom. Each box represents a component. In the example, ★ Design Verification has the highest prior mean failure probability. Its label “Prior 0.17 (0.13)” means an estimated 17% chance of failure before test evidence, with a standard deviation of 13 percentage points.

Follow the lines up to the branches. An OR gate means any one of the connected failures can cause the event above it. Design Verification feeds into Design, but Implementation has the highest branch mean (35%) because branches combine multiple components.

Compare colors within one row only. Each row runs from pale (lowest mean) to dark red (highest mean). A ★ marks each highest value unless all values are equal. Small gaps can look large. Use the printed numbers across rows or runs. The star suggests where to review evidence first and does not indicate a failed requirement.

Finish at the gray top event. “Prior” gives the overall estimate before test evidence and “Post.” gives the updated estimate. In the example, the mean failure probability falls from 61% to 46%.

#### How to compare rater estimates

![Five Design Verification success distributions with a pooled mean of 0.826](figures/pool_design_verification.png)

*Here the horizontal axis measures success. The brown curve gives each rater equal weight. The vertical blue line marks 82.6% mean success, equivalent to 17.4% mean failure. The Fault Tree rounds that value to 0.17.*

## 8. Know which settings to change

All editable Python settings are together in Section 2, just after the imports. Start at USER SETTINGS and stop at END USER SETTINGS. Change the advanced calibration values only when revising the model assumptions.

For ordinary analyses, change the workbook's scores, phase, test counts, and requirement. These settings are read afresh on every run.

The table lists the settings in the order they appear in the script.

| Section | Setting | Default / use |
| --- | --- | --- |
| 2 | `workbook_name`, `worksheet_name` | Default workbook and tab for VS Code Run or Debug. |
| 2 | `run_name` | Optional output-folder name. Leave blank for a timestamp. |
| 2 | `rater_warning_gap` | Show a warning only when the group gap exceeds 1.0 point by default. |
| 2 | `random_seed` | `1`; repeatable random draws in the same environment with identical inputs and ordering. |
| 2 | `n_prior` | `200_000`; increase for greater Monte Carlo coverage, with more time and memory. |
| 2 | `n_posterior` | `50_000`; number of weighted resamples. |
| 2 | `histogram_bins` | 200 bins by default. Only the histogram display changes. |
| 2 | Score mappings and phase multipliers | Advanced calibration values that affect model results. |

For a one-time override, add arguments to the same terminal command used to run the example:

```text
--input "Inputs_scenario_A.xlsx" --sheet "Assessments" --run-name "Scenario A"
```

Keep sample counts as positive integers. Changing only `q_req` changes the requirement summaries, not the likelihood or sampled distributions.

At a fixed profile mean, the lifecycle multiplier changes Beta strength and hence uncertainty. The factors are SFR `0.7`, PDR `1.0`, CDR `1.3`, TRR `1.6`, and SVR `2.0`. A later phase does not directly increase the mapped mean. Technical and organizational mappings, the mean clipping range of `0.01–0.99`, independent component priors, and equal profile weights are assumptions of this implementation.

## 9. Troubleshoot a stopped or questionable run

Read the final exception message in the terminal first. When an error reports Excel row numbers, row 1 is the header, so those numbers refer directly to the worksheet.

| Symptom or message | What to check or do |
| --- | --- |
| `python` is not recognized or opens the Store | Use an installed Python interpreter or `py -3`, then create the local environment. |
| `ModuleNotFoundError` | Run the dependency-install command using the same `.venv` executable you use to launch the script. |
| `numpy` has no attribute `trapezoid` | This script needs NumPy 2.0 or newer; reinstall from `requirements.txt` in the selected environment. |
| `Input workbook not found` | Check `workbook_name` in Section 2 or the path passed with `--input`. |
| Worksheet not found / missing column | Select the intended tab in Section 2 or with `--sheet`. Check the required headers. |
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

The direct likelihood is `q**k_fail * (1 - q)**(n_test - k_fail)`. The update and the plotting curve each check for invalid or zero normalization. Increasing sample counts is not a guaranteed remedy for floating-point underflow.

## 10. Preserve and report a completed analysis

For each scenario, retain the exact input workbook, the version of `lvreadiness.py` used, and the entire output folder. The JSON record stores settings and counts, but not the original assessment rows or installed library versions.

To record the installed packages from PowerShell, run this from the standalone folder and replace the placeholder with the completed run's actual folder name:

```powershell
& ".\.venv\Scripts\python.exe" -m pip freeze > "outputs\run_<timestamp>\environment.txt"
```

Also record the Python version. Keep the seed and environment consistent when comparing runs, and preserve worksheet row order for the closest repeatability. Different software environments can produce small numerical differences.

A useful report records:

- Scenario and lifecycle phase; workbook and code version used.
- Number of raters, profiles, scored indicators, and exclusions.
- Test evidence (`k_fail` out of `n_test`) and the chosen `q_req`.
- `q_top` prior and posterior means, posterior central 95% interval, and `PostPmeet`.
- Sample counts, seed, effective sample size, and any unresolved warnings.
- The assumptions and evidence-selection rationale relevant to interpreting the result.

Suggested reporting sentence, with values filled from your own run:

> Using [phase] assessments and [k_fail] failures in [n_test] tests, the model estimated a posterior mean top-event failure probability of [PostMean], with a central 95% interval of [PostP025, PostP975]. The posterior probability of meeting the requirement q_top ≤ [q_req] was [PostPmeet]. The run used [N] prior draws and [Mpost] posterior resamples, with effective sample size [EffectiveSampleSize].

For implementation details, see the [flowchart and input/output guide](flowchart_and_inputs_outputs.md). For the short setup reference, see the [README](../README.md#quick-start).
