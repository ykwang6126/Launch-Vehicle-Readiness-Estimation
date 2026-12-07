# Launch readiness survey

`lvreadiness_survey.py` is a separate desktop survey with a full copy of the model from `lvreadiness.py`. The original script and input workbook are unchanged. The copied calculations, random seed, sample counts, and 200-bin histogram settings are retained.

## Start

From the research folder, using the existing Python environment:

```powershell
& '.\Python\.venv\Scripts\python.exe' '.\Singular Python Script\lvreadiness_survey.py'
```

Alternatively, use the environment described in README.md: install `requirements.txt`, then run `python lvreadiness_survey.py`. The desktop form uses Tkinter, included in standard Windows Python installations. Keep `Indicators_Definition_v2.xlsx` beside the new script. This version runs locally on one computer; it is not a hosted survey service.

## Complete an assessment

1. Enter the lifecycle phase, total tests, failed tests, and required failure probability. These settings apply to the whole assessment and start blank.
2. Enter a rater ID. Answer each of the 30 questions using its displayed evidence examples and score descriptions, or select **Unable to assess**. No scores are preselected.
3. Use **Previous question / Next question** to review responses. **Add rater** starts another set of answers; the rater navigation buttons return to earlier raters. Remove an accidentally added rater with **Remove rater**.
4. **Save draft** stores settings, all raters, responses, and a snapshot of the questionnaire as JSON. **Load draft** restores them. Drafts can be incomplete. Share saved drafts only with people who should see the responses.
5. Select **Run analysis** when ready. Each rater must answer all questions and provide at least one numeric technical and organizational score in every component, as required by the original model. “Unable to assess” is excluded, never scored as zero.

The form passes a validated DataFrame directly to the copied model; there is no intermediate Excel input step. The run uses a snapshot taken when you click the button. Each run creates a new folder under `survey_outputs` with the 12 PNG/SVG charts, `results.xlsx`, `run_metadata.json`, `survey_responses.json`, and `survey_model_input.csv`. The last two files preserve the exact survey and rows used. Analysis errors leave answers in the form so a draft can still be saved.

You can also rerun a completed saved survey without the GUI:

```powershell
& '.\Python\.venv\Scripts\python.exe' '.\Singular Python Script\lvreadiness_survey.py' --responses 'C:\path\to\completed_survey.json'
```

## Question source and category mapping

All wording and score interpretations are loaded from the definitions workbook. Where the overview explicitly provides a guiding question, it is used as the main question. Otherwise the detailed guiding question is used. If the overview and detailed questions differ, both are shown verbatim. Descriptions and evidence examples are also shown. Structural changes or a saved questionnaire that differs from the current workbook cause an explicit error rather than silently remapping responses.

The definitions workbook does not specify T/O categories. The explicit `SECTIONS` mapping preserves the historical input model's classifications through the updated terminology. In workbook indicator order:

| Component | Categories (T = technical, O = organizational) |
| --- | --- |
| Concept | T, T, O, O |
| Design Verification | T, T, T, O, O |
| Manufacturing | T, T, O, O |
| Assembly and Integration | T, T, O, O |
| Implementation Verification | T, T, O, O |
| Operation Setup | T, T, T, T, O |
| Operation Execution | T, T, O, O |

In particular, **Organizational heritage** retains the historical **Heritage = T** classification, and **Setup Procedure Control** retains **Procedure readiness = T**. These choices preserve existing model behavior; they are not classifications stated in the definitions workbook. The code comment and this table make them available for methodological review. Current definition names are passed into the model; its averaging uses component, rater, and category rather than requiring legacy indicator names.

The copied model retains its existing numerical limitations, including direct likelihood calculations that can underflow for large test counts. The UI reports model errors rather than silently changing the method.

## Verification

From this directory, run `python -m unittest test_survey -v` with the same environment. Tests cover exact question extraction, incomplete drafts, score and setting validation, multiple raters, excluded responses, full output generation, and equality of numerical result tables between the original and copied model on identical inputs.
