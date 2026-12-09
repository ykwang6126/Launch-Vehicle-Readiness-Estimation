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
  lvreadiness.py                 Analysis script
  Inputs_sheet.xlsx              Example input workbook
  Indicators_Definition_v2.xlsx  Indicator definitions
  requirements.txt              Python dependencies
  USER_TUTORIAL.md                User walkthrough
  USER_TUTORIAL.docx              Editable tutorial
  flowchart_and_inputs_outputs.md
docs/
  mathematical_model.md          Equations and assumptions
  figures/                       Framework diagram
```

Keep `Inputs_sheet.xlsx` next to `lvreadiness.py`.

- [User tutorial](Singular%20Python%20Script/USER_TUTORIAL.md) for setup, workbook preparation, and interpreting results.
- [Technical reference](Singular%20Python%20Script/flowchart_and_inputs_outputs.md) for the execution flow and input and output definitions.
- [Mathematical model](docs/mathematical_model.md) for score mapping, rater pooling, the fault tree, and the update with test evidence.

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

For later runs, use the last command for your operating system. The script saves its results in `Singular Python Script/outputs/`.

## Citation

Wang, Yu-Kai. (2026). *LVReadiness: Probabilistic Launch Vehicle Readiness and Mission-Success Assessment* (Version 0.1.0). GitHub.

GitHub’s **Cite this repository** feature uses [CITATION.cff](CITATION.cff). A preferred citation to the associated SciTech paper will be added when the paper is publicly available.

## Contributor

Dhrupath Chalil Rakheesh

## License

LVReadiness is released under the [MIT License](LICENSE).
