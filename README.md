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

Download and extract the repository, then open the `Singular Python Script` folder in your terminal. Use Python 3.11 or newer.

### Run on Windows

In PowerShell, run the following commands:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" lvreadiness.py
```

### Run on macOS or Linux

In Terminal, run the following commands:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python lvreadiness.py
```

For later runs, use the last command for your operating system. To select a different file or Excel tab in VS Code, edit `workbook_name` and `worksheet_name` in **Section 2** of `lvreadiness.py`. The defaults are `Inputs_sheet.xlsx` and `Assessments`. From a terminal you can also add `--input "My case.xlsx" --sheet "Assessments"` to the run command.

## Results

Each run creates a folder under `Singular Python Script/outputs/`. Leave `run_name` blank in Section 2 for a timestamp, or enter a name such as `Company B baseline`. The terminal equivalent is `--run-name "Company B baseline"`. Reusing a name creates a separate folder with a suffix.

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
