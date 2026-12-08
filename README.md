# LVReadiness — Launch Vehicle Readiness Estimation

**How can engineers assess whether a system is ready when only a few tests are available?**

LVReadiness is research software developed by Yu-Kai Wang, a Ph.D. candidate in Aeronautics and Astronautics at Purdue University. It combines engineering assessments with limited test evidence to estimate launch-vehicle mission-success probability and quantify uncertainty.

The goal is to support safety and reliability decisions before large operational datasets exist: make assessment assumptions explicit, retain disagreement between assessors, and show how test results change the estimated risk.

## How it works

Engineering assessments provide an initial estimate of failure risk. Test outcomes update that estimate and its uncertainty, helping engineers make launch decisions and decide what to test next.

![Framework overview showing how engineering assessments and test outcomes inform failure estimates and launch decisions](docs/figures/frameworkOverview.png)

## Files

The script, input workbooks, and guides are in the [Singular Python Script folder](Singular%20Python%20Script/).

| File | Purpose |
| --- | --- |
| `lvreadiness.py` | Runs the analysis. |
| `Inputs_sheet.xlsx` | Example input workbook. Keep it beside the script. |
| `Indicators_Definition_v2.xlsx` | Reference for the assessment indicators. |
| `requirements.txt` | Python dependencies. |

For a walkthrough, workbook preparation, and help interpreting results, see the [user tutorial](Singular%20Python%20Script/USER_TUTORIAL.md). For the execution diagrams and input and output definitions, see the [technical reference](Singular%20Python%20Script/flowchart_and_inputs_outputs.md).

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
