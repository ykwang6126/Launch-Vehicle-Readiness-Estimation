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
docs/
  Indicators_Definition_v2.xlsx
  USER_TUTORIAL.md
  USER_TUTORIAL.docx
  flowchart_and_inputs_outputs.md
  mathematical_model.md
  figures/
```

The bundled example is the illustrative Company B baseline, with three failures in ten tests. Keep `Inputs_sheet.xlsx` next to `lvreadiness.py`. Use the [indicator definitions](docs/Indicators_Definition_v2.xlsx) when preparing assessments.

- [User tutorial](docs/USER_TUTORIAL.md) for setup, workbook preparation, and interpreting results.
- [Technical reference](docs/flowchart_and_inputs_outputs.md) for the execution flow and input and output definitions.
- [Mathematical model](docs/mathematical_model.md) for the equations and notation from the SciTech paper.

## Quick Start

Download and extract the repository. We recommend **Python 3.12 with a project virtual environment (`.venv`)**. Python 3.12 is the version we tested. If you need Python, install a [supported version](https://www.python.org/downloads/) (3.11 or newer).

### Run in VS Code

1. Install the Microsoft **Python** extension. Open the `Singular Python Script` folder in VS Code.
2. In the Command Palette (**⌘⇧P** on macOS or **Ctrl+Shift+P** on Windows/Linux), choose **Python: Create Environment → Venv** and pick Python 3.12. Choose `requirements.txt` if asked. Use **Venv** instead of **Quick Create** to choose the Python version yourself.
3. Open `lvreadiness.py`. Choose your environment with **Python: Select Interpreter**, then click **▶ Run Python File in Terminal**.

**Already set up?** If you have Python 3.11 or newer and the packages in `requirements.txt` are already installed for that interpreter, skip step 2. In step 3, select your existing interpreter. Once selected, you can use the Run button for later runs.

**No dependency prompt?** Quick Create can install packages automatically. If the script reports a missing module, select your environment in VS Code, open a new VS Code terminal in `Singular Python Script`, and run `python -m pip install -r requirements.txt`. [VS Code Python environment guide](https://code.visualstudio.com/docs/python/environments)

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

## Results

Each run creates a folder under `Singular Python Script/outputs/`. To name the folder, set `run_name` in Section 2 or pass `--run-name "Scenario A"` in the terminal. Leave the name blank to use a timestamp. Reusing a name creates a separate folder with a suffix.

Start with these three outputs:

| Output | What it shows |
| --- | --- |
| `figures/01_top_event_update.png` | Prior and posterior failure-probability distributions with the normalized test likelihood. |
| `results.xlsx` → `TopEventSummary` | Mean, standard deviation, median, 95th percentile, and probability of exceeding the threshold before and after testing. |
| `figures/02_failure_tree.png` | Prior mean (SD) at all nodes, with posterior mean (SD) also shown at the top event. |

Both figures are also available as SVG. Individual rater and exact-pool curves are under `figures/components/`.

## Citation

Wang, Yu-Kai. (2026). *LVReadiness: Probabilistic Launch Vehicle Readiness and Mission-Success Assessment* (Version 0.2.0). GitHub.

GitHub’s **Cite this repository** feature uses [CITATION.cff](CITATION.cff). A preferred citation to the associated SciTech paper will be added when the paper is publicly available.

## Contributor

Dhrupath Chalil Rakheesh

## License

LVReadiness is released under the [MIT License](LICENSE).
