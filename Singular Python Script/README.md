# LVReadiness standalone Python script

Run `lvreadiness.py` in VS Code or a terminal. Try the supplied example first. For your own assessment, edit the yellow cells on the **Assessments** tab of `Inputs_sheet.xlsx`, save the workbook and rerun the script.

Section 2 groups the editable defaults between **USER SETTINGS** and **END USER SETTINGS**. Set `workbook_name`, `worksheet_name` and `run_name` there or use `--input`, `--sheet` and `--run-name`. A blank run name uses a timestamp.

The group warning cutoff (`rater_warning_gap`, default 1.0 rubric point) controls which indicators appear in the terminal. The failure probability limit (`q_req` in J2) controls the exceedance probabilities reported in `results.xlsx`. See [group warnings](../README.md#read-the-terminal-warnings) and [the illustrated plot guide](../README.md#how-to-read-the-plots).

- **Set up and run the script** using the VS Code or terminal setup in the [Quick Start](../README.md#quick-start).
- **Work through the example or prepare your own data** with the [user tutorial](../docs/USER_TUTORIAL.md).
- **Look up indicator definitions** in the [indicator reference workbook](../docs/Indicators_Definition_v2.xlsx).
- **See the workflow and input and output definitions** in the [technical reference](../docs/flowchart_and_inputs_outputs.md).
