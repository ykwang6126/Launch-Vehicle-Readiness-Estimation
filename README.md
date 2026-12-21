# LVReadiness — Launch Vehicle Readiness Estimation

**How can engineers assess whether a system is ready when only a few tests are available?**

LVReadiness is research software developed by Yu-Kai Wang, a Ph.D. candidate in Aeronautics and Astronautics at Purdue University. It combines engineering assessments with limited test evidence to estimate launch-vehicle mission-success probability and quantify uncertainty.

The goal is to support safety and reliability decisions before large operational datasets exist: make assessment assumptions explicit, retain disagreement between assessors, and show how test results change the estimated risk.

## How it works

Engineering assessments provide an initial estimate of failure risk. Test outcomes update that estimate and its uncertainty, helping engineers make launch decisions and decide what to test next.

![Framework overview showing how engineering assessments and test outcomes inform failure estimates and launch decisions](docs/figures/frameworkOverview.png)

## Repository layout

```text
Singular Python Script/
  lvreadiness.py
  requirements.txt
  Inputs_sheet.xlsx
  Run LVReadiness.cmd  (optional Windows launcher)
docs/
  Indicators_Definition_v2.xlsx
  USER_TUTORIAL.md
  USER_TUTORIAL.docx
  flowchart_and_inputs_outputs.md
  mathematical_model.md
  figures/
```

The bundled example is the illustrative Company B baseline, with three failures in ten tests. Keep `Inputs_sheet.xlsx` next to `lvreadiness.py`. Use the [indicator definitions](docs/Indicators_Definition_v2.xlsx) when preparing assessments.

- User tutorial in [Markdown](docs/USER_TUTORIAL.md) or [Word](docs/USER_TUTORIAL.docx) for setup, workbook preparation, and interpreting results.
- [Technical reference](docs/flowchart_and_inputs_outputs.md) for the execution flow and input and output definitions.
- [Mathematical model](docs/mathematical_model.md) for the equations and notation from the SciTech paper.

## Quick Start

Run [lvreadiness.py](Singular%20Python%20Script/lvreadiness.py) in VS Code or a terminal. Choose one setup method below. Use the supplied workbook unchanged for the first run.

All editable Python settings are together in Section 2, just after the imports. Start at USER SETTINGS and stop at END USER SETTINGS. Change the advanced calibration values only when revising the model assumptions.

Download and extract the repository. We recommend **Python 3.12 with a project virtual environment (`.venv`)**. Python 3.12 is the version we tested. If you need Python, install a [supported version](https://www.python.org/downloads/) (3.11 or newer).

Run `lvreadiness.py` in VS Code or from a terminal. Choose one setup method below. For your first run, leave `Inputs_sheet.xlsx` unchanged. On later runs, save the workbook and run the Python file again.

### Run in VS Code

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

[VS Code Python environment guide](https://code.visualstudio.com/docs/python/environments)

**Only see Python 3.9 on a Mac?** Use a [macOS installer from Python.org](https://www.python.org/downloads/macos/), then quit and reopen VS Code. If VS Code still cannot find the newer Python, use the terminal setup below.

### Run on Windows

Open PowerShell in `Singular Python Script`. Run `python --version` first and confirm it reports Python 3.11 or newer, then run:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" lvreadiness.py
```

### Run on macOS or Linux

Open a terminal in `Singular Python Script`. Run `python3 --version` first. If it reports an older Python, use your supported executable, such as `python3.12`, to create the environment.

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python lvreadiness.py
```

If VS Code cannot find Python after a Python.org install on a Mac, use its full path for the first command. For Python 3.12, this is:

```bash
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -m venv .venv
```

After installing the packages with the second command, use **Python: Select Interpreter** in VS Code and choose `.venv/bin/python` in the script folder. Use **Enter Interpreter Path** if needed.

For later runs, use the last command for your operating system. To select a different file or Excel tab in VS Code, edit `workbook_name` and `worksheet_name` in **Section 2** of `lvreadiness.py`. The defaults are `Inputs_sheet.xlsx` and `Assessments`. From a terminal you can also add `--input "My case.xlsx" --sheet "Assessments"` to the run command.

### Optional Windows launcher

If you prefer an automated setup, double-click `Run LVReadiness.cmd` in the extracted script folder. It checks Python, sets up the environment, installs missing packages and runs the same lvreadiness.py file. If it stops, read the message above “Press any key” to see which step failed.

## Prepare your own assessment

Save a copy of [Inputs_sheet.xlsx](Singular%20Python%20Script/Inputs_sheet.xlsx). On **Assessments**, edit the yellow cells. Headers, indicator definitions and other cells are protected against accidental edits.

| Cells | What to enter |
| --- | --- |
| E2:F151 | Score from 0 to 4 and rater ID. Leave the score blank for “Unable to assess”. |
| G2:G151 | The same lifecycle phase throughout. Replace all existing phase entries when changing phases. |
| H2, I2, J2 | Total tests, failures and maximum acceptable failure probability. Enter 0.05 for a 5% limit. |
| K2:L151 | Status and supporting evidence. |

Save the workbook. If you renamed it, set `workbook_name` in Section 2 or pass `--input`. Run the Python file again.

## Read the terminal warnings

The example excludes unassessed rows 79 and 121. At the default cutoff of 1.0 rubric point, three indicators also trigger group warnings. Model credibility scores 1.20, Process control 1.17 and External condition criteria 1.17.

For each indicator, [Equation 26](docs/mathematical_model.md#indicator-disagreement) averages absolute score differences across distinct pairs of raters who provided scores. A warning appears only when the group gap **exceeds** `rater_warning_gap` in Section 2. Review the evidence for that indicator. The software does not flag individuals or change their weights. See [the worked example](docs/USER_TUTORIAL.md#how-to-read-group-warnings-in-the-terminal).

## Results

Wait for **Saved results to** in the terminal. Open that folder and check `RunInfo` in `results.xlsx` for the inputs and `RaterWarningGap`. The run also saves `run_metadata.json`.

The Excel field `q_req` is called `q_threshold` in Python. **Probability above threshold** is the fraction of top-event failure probability draws strictly above that limit. Equality meets the requirement. In the example, the posterior mean failure probability is 46.4%, while 38.1% of posterior draws exceed the 50% limit.

Each run creates a folder under `Singular Python Script/outputs/`. To name the folder, set `run_name` in Section 2 or pass `--run-name "Scenario A"` in the terminal. Leave the name blank to use a timestamp. Reusing a name creates a separate folder with a suffix.

Start with these three outputs:

| Output | What it shows |
| --- | --- |
| `figures/01_top_event_update.png` | Prior and posterior failure-probability distributions with the normalized test likelihood. |
| `results.xlsx` → `TopEventSummary` | Mean, standard deviation, median, 95th percentile, and probability of exceeding the threshold before and after testing. |
| `figures/02_fault_tree.png` | Prior mean (SD) at all nodes, with posterior mean (SD) also shown at the top event. |

Both figures are also available as SVG. Individual rater and exact-pool curves are under `figures/components/`.

### How to read the plots

#### How tests change the failure estimate

![Blue prior and orange posterior distributions with a dashed limit at 0.50](docs/figures/01_top_event_update.png)

*Compare the area to the right of the dashed line. About 80% of the blue prior draws exceed the 50% failure limit. After 3 failures in 10 tests, about 38% of the orange posterior draws exceed it. The black curve shows which failure probabilities best fit the tests.*

#### How to read the Fault Tree

![Fault Tree with stars on Design Verification and Implementation](docs/figures/02_fault_tree.png)

*Read each row separately. The darkest component is Design Verification (17%). The darkest branch is Implementation (35%).*

1. Start at the bottom. Each box represents a component. In the example, ★ Design Verification has the highest prior mean failure probability. Its label “Prior 0.17 (0.13)” means an estimated 17% chance of failure before test evidence, with a standard deviation of 13 percentage points.

2. Follow the lines up to the branches. An OR gate means any one of the connected failures can cause the event above it. Design Verification feeds into Design, but Implementation has the highest branch mean (35%) because branches combine multiple components.

3. Compare colors within one row only. Each row runs from pale (lowest mean) to dark red (highest mean). A ★ marks each highest value unless all values are equal. Small gaps can look large. Use the printed numbers across rows or runs. The star suggests where to review evidence first and does not indicate a failed requirement.

4. Finish at the gray top event. “Prior” gives the overall estimate before test evidence and “Post.” gives the updated estimate. In the example, the mean failure probability falls from 61% to 46%.

#### How to compare rater estimates

![Five Design Verification success distributions with a pooled mean of 0.826](docs/figures/pool_design_verification.png)

*Here the horizontal axis measures success. The brown curve gives each rater equal weight. The vertical blue line marks 82.6% mean success, equivalent to 17.4% mean failure. The Fault Tree rounds that value to 0.17.*

## Citation

Wang, Yu-Kai. (2026). *LVReadiness: Probabilistic Launch Vehicle Readiness and Mission-Success Assessment* (Version 0.2.0). GitHub.

GitHub’s **Cite this repository** feature uses [CITATION.cff](CITATION.cff). A preferred citation to the associated SciTech paper will be added when the paper is publicly available.

## Contributor

Dhrupath Chalil Rakheesh

## License

LVReadiness is released under the [MIT License](LICENSE).
