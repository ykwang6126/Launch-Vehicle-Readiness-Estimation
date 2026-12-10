# LVReadiness: flowchart and inputs/outputs

Guide to [lvreadiness.py](../Singular%20Python%20Script/lvreadiness.py). Section numbers below match the numbered `# %%` headings in the script.

This guide follows the current single-script implementation. Section 7 was removed with the custom plot settings, so numbering jumps from 6 to 8. The diagrams use section numbers rather than line numbers, which move when comments are edited.

The script reads assessment scores, builds probability distributions, runs a Monte Carlo analysis, updates the results using test evidence, and saves figures and tables.

## 1. Execution flowchart

```mermaid
flowchart TD
    Start(["Start lvreadiness.py"])
    Setup["Sections 1–6: import libraries and define paths, sample counts, and mappings"]
    Read["Section 8: read only the selected worksheet"]
    Settings["Sections 9–10: read lifecycle phase, n_test, k_fail, and q_req"]
    Clean["Section 11: clean text, standardize component names, and mark unassessed rows"]
    Valid{"Are inputs valid?"}
    Stop["Stop and report the input error"]
    Profiles["Section 12: for each component and rater, exclude unassessed rows and average T and O scores separately"]
    Beta["Sections 13–15: map scores to mu_T, m_O, and s_O; calculate mu, strength, alpha_p, and beta_p"]
    Component["Section 16: select the next component and give its profiles equal weights"]
    Moments["Calculate mixture mean, within-rater variance, and between-rater variance"]
    Sample["For each prior draw, select a profile and sample its success Beta distribution; convert p to q = 1 - p"]
    More{"More components?"}
    Tree["Section 17: combine component failures through the design, implementation, operation, and top-event OR gates"]
    Likelihood["Section 18: calculate direct likelihoods from top-event test evidence"]
    Supported{"Is the likelihood sum finite and greater than zero?"}
    NoSupport["Stop: likelihoods are zero or invalid"]
    Weights["Divide likelihoods by their sum to obtain posterior weights"]
    Resample["Calculate effective sample size and resample whole rows using the posterior weights"]
    Summary["Section 19: build one summary dictionary per node and combine them into a table"]
    TopEvent["Section 20: select the top-event statistics for the two-row summary"]
    Plots["Sections 21–22: save component pools, the top-event update, and the annotated failure tree"]
    Save["Section 23: save results.xlsx and run_metadata.json"]
    Finish(["Print the output folder and finish"])

    Start --> Setup --> Read --> Settings --> Clean --> Valid
    Valid -- "No" --> Stop
    Valid -- "Yes" --> Profiles --> Beta --> Component --> Moments --> Sample --> More
    More -- "Yes" --> Component
    More -- "No" --> Tree --> Likelihood --> Supported
    Supported -- "No" --> NoSupport
    Supported -- "Yes" --> Weights --> Resample --> Summary --> TopEvent --> Plots --> Save --> Finish
```

The input checks are grouped into one decision to keep the chart readable. In the code, checks occur throughout sections 8–12, including while each rater profile is prepared. Invalid files, missing columns, invalid scores, duplicate indicators, and profiles without both T and O scores stop the run. Rows explicitly marked **Unable to assess** are excluded with a warning; their score cells must be blank. All other assessment rows require a numeric `Z` score from 0 to 4.

The effective sample size check warns if too few prior samples contribute meaningfully to the posterior.

Section 18 calculates the update likelihood directly as `q**k_fail * (1 - q)**(n_test - k_fail)`. A zero total can mean no sample supports the evidence or that the values rounded down to zero with many tests. The update stops on a zero or nonfinite total. Section 22 uses the same direct formula for its plotting curve, normalizing by its numerical area rather than a sum over prior draws. It stops if the area is zero or nonfinite. No logarithms or `np.errstate` are used in these likelihood calculations.

## 2. Input/output chart

```mermaid
flowchart LR
    Excel["Selected Excel workbook and worksheet"]
    Scores["Assessment inputs: Branch, Component, Indicator, Cat, Z, RaterID; optional Status and Assessment"]
    Evidence["Run inputs from the worksheet: Lifecycle Phase, n_test, k_fail, q_req"]
    Settings["Settings in the script: seed, sample counts, score mappings, phase factors, and component order"]
    Program["lvreadiness.py"]
    Tables["results.xlsx: TopEventSummary and four detail worksheets"]
    Figures["figures/: top-event update, failure tree, and 7 component plots; each saved as PNG and SVG"]
    Records["run_metadata.json: run settings and metadata"]
    Console["Terminal: selected input, top-event summary, warnings, effective sample size, and output location"]

    Excel --> Scores
    Excel --> Evidence
    Scores --> Program
    Evidence --> Program
    Settings --> Program
    Program --> Tables
    Program --> Figures
    Program --> Records
    Program --> Console
```

### Workbook inputs

Section 2 sets `workbook_name` and `worksheet_name`. The defaults are [Inputs_sheet.xlsx](../Singular%20Python%20Script/Inputs_sheet.xlsx) and `Assessments`. Terminal options `--input` and `--sheet` override those defaults. [`Indicators_Definition_v2.xlsx`](Indicators_Definition_v2.xlsx) is provided as a reference and is not read by the script.

| Column | Meaning | Used for |
|---|---|---|
| `Branch` | Design, Implementation, or Operation | Check that the component belongs to the correct branch. |
| `Component` | Component being assessed | Group scores and assign the component's fault-tree event. |
| `Indicator` | Name of the assessed indicator | Identify assessments and detect duplicates within a component/rater pair. |
| `Cat` | `T` for technical or `O` for organizational | Separate the two kinds of scores before averaging. |
| `Z` | Score from 0 to 4 | Calculate each profile's average technical and organizational scores. |
| `RaterID` | Person who supplied the assessment | Keep different people's profiles separate. |
| `Status` (optional) | `Scored` or `Unable to assess` in the template dropdown | Exclude an unscored row only when its status is `Unable to assess` and `Z` is blank. |
| `Assessment` (optional) | Supporting evidence or a note from the rater | Reference text. The model uses `Z` and `Status` for scoring and exclusions. |
| `Lifecycle Phase` | SFR, PDR, CDR, TRR, or SVR | Select the strength multiplier `lambda_phase`. |
| `n_test` | Total number of tests | Calculate the evidence likelihood. Must be a nonnegative integer. |
| `k_fail` | Number of failed tests | Calculate the evidence likelihood. Must be an integer from 0 to `n_test`. |
| `q_req` | Maximum acceptable top-event failure probability | Report the probability of meeting or exceeding the requirement. Must be from 0 to 1. |

The lifecycle column heading must be exactly `Lifecycle Phase`. The phase and each test setting may appear once or repeat down the worksheet. All nonblank entries for a setting must agree. Phase values such as `cdr` and `CDR` are compared without regard to capitalization.

### Settings defined in the script

| Setting | Current value | Meaning |
|---|---|---|
| `random_seed` | `1` | Makes Python runs repeatable with the same environment and inputs. |
| `n_prior` | `200_000` | Number of prior probability draws. |
| `n_posterior` | `50_000` | Number of posterior resamples. |
| `score_levels` | `[0, 1, 2, 3, 4]` | Score positions used for linear interpolation. |
| `mu_t_levels` | `[0.40, 0.60, 0.75, 0.88, 0.96]` | Technical score to base mean success probability. |
| `m_o_levels` | `[0.90, 0.99, 1.03, 1.07, 1.10]` | Organizational score to mean multiplier. |
| `s_o_levels` | `[4, 8, 12, 16, 20]` | Organizational score to base Beta strength. |
| `lambda_levels` | `[0.7, 1.0, 1.3, 1.6, 2.0]` | Strength multipliers for SFR, PDR, CDR, TRR, and SVR, respectively. |

### Main intermediate inputs and outputs

| Sections | Receives | Produces |
|---|---|---|
| 8–11: load and clean | Workbook and script settings | Cleaned `input_table`, `phase_name`, `lambda_phase`, `n_test`, `k_fail`, `q_req`. |
| 12: prepare profiles | Assessment rows grouped by component and rater | `rater_table` with `Z_T`, `Z_O`, and input/used/excluded row counts. |
| 13–14: calculate Beta parameters | Profile scores and mapping settings | `mu_T`, `m_O`, `s_O`, `mu`, `strength`, `alpha_p`, `beta_p`. |
| 16: pool and sample | Rater Beta parameters and equal weights | `pool_summary` and `q`, an array with `n_prior` rows and 7 component columns. |
| 17: fault tree | The 7 component failure-probability columns | `q_design`, `q_implementation`, `q_operation`, and `q_top`. |
| 18: Bayesian update | `q_top` and test evidence | Direct likelihoods, normalized `posterior_weights`, `effective_sample_size`, and jointly resampled component/branch/top-event arrays. |
| 19: summarize nodes | Prior and posterior arrays; `q_req` | One dictionary per node, combined into `node_summary`: 11 rows for the 7 components, 3 branches, and top event. |
| 20: summarize the top event | The `q_top` row from `node_summary` | A prior and posterior row for the workbook and terminal. |
| 21–23: plot and save | Parameters, samples, summaries, and settings | Figures, Excel workbook, JSON settings/metadata, and terminal output. |

## 3. Saved output files

Each successful run creates a new folder. Set `run_name` in Section 2 or use `--run-name` to name it. The default uses a timestamp. Reusing a name adds a suffix.

```text
Singular Python Script/
└── outputs/
    └── run_<name-or-timestamp>/
        ├── results.xlsx
        ├── run_metadata.json
        └── figures/
            ├── 01_top_event_update.png / .svg
            ├── 02_failure_tree.png / .svg
            └── components/
                └── seven pool_<component>.png / .svg pairs
```

Each figure has a PNG for viewing and a scalable SVG for reports.

No PDF documents or YAML files are written. `pdf` means probability density in plot labels and `beta_distribution.pdf(...)`. The seven standard component names are converted into filenames with lowercase text, removed periods, and spaces replaced by underscores; the `re` library is not used.

| Worksheet in `results.xlsx` | Contents |
|---|---|
| `TopEventSummary` | Prior and posterior mean, SD, median, 95th percentile, and probability above the failure threshold. |
| `RunInfo` | Input location, tab, run name, timestamp, software version from `CITATION.cff`, settings, evidence, and diagnostics. |
| `RaterParameters` | One row per component/rater profile, including average scores, Beta parameters, row counts, and assigned pooling weight. |
| `PoolSummary` | One row per component: exact-pool mean, variance, and its within- and between-rater contributions. |
| `NodeSummary` | Prior/posterior sample counts, means, standard deviations, medians, percentiles, and top-event requirement probabilities. |

`run_metadata.json` stores the same run settings and metadata as `RunInfo` in one machine-readable text file. Summary and detail worksheet values retain full stored precision. Excel number formats control the displayed precision. The script does not export individual Monte Carlo draws.

## 4. How to read the results

- **`p`** is a component's success/readiness probability. Component-pool plots use this horizontal axis.
- **`q = 1 - p`** is failure probability. Fault-tree arrays and top-event plots use failure probabilities.
- **Prior** means before applying the test evidence. **Posterior** means after applying it.
- Each Monte Carlo row is a possible set of probabilities, not one simulated physical launch.
- The likelihood curve displays the test evidence alone, normalized over the plotting grid. It is not the posterior density.
- `q_req` is a top-event requirement. Requirement probabilities for other nodes are intentionally left blank in Excel.
- The failure tree displays prior mean (SD) at every node and posterior mean (SD) at the top event.

## 5. Detailed flowcharts

### Sections 11–12: clean assessments and prepare profiles

```mermaid
flowchart TD
    A["Check required columns and record original Excel row numbers"]
    B["Remove fully blank assessment rows; standardize component names and Cat values"]
    C["Mark Status = Unable to assess; require its score to be blank"]
    D["Check component coverage, branch assignments, rater IDs, and duplicate indicators"]
    E["Warn about excluded rows; validate the remaining scores are finite and between 0 and 4"]
    F["Choose the next component"]
    G["Group its rows by RaterID, preserving worksheet order"]
    H["Choose the next rater's group and omit unassessed rows"]
    I{"At least one T score and one O score?"}
    J["Stop and report the component and rater"]
    K["Average T scores and O scores separately"]
    L["Append a profile dictionary with Z_T, Z_O, and row counts"]
    M{"More raters in this component?"}
    N{"More components?"}
    O["Combine profile dictionaries into rater_table"]
    A --> B --> C --> D --> E --> F --> G --> H --> I
    I -- "No" --> J
    I -- "Yes" --> K --> L --> M
    M -- "Yes" --> H
    M -- "No" --> N
    N -- "Yes" --> F
    N -- "No" --> O
```

The validation boxes stop with an error if a check fails. The optional `Status` column is not required. If absent, every assessment row must have a valid score. `Unable to assess` is matched without regard to capitalization after trimming text; other status values do not exclude rows.

### Sections 16–18: sample, propagate, and update

```mermaid
flowchart TD
    A["Choose a component and collect its rater Beta parameters"]
    B["Give each of its profiles weight 1 / number of profiles"]
    C["Calculate the exact-pool mean and variance"]
    D["Select a profile for each of the n_prior sample positions"]
    E["For each profile, fill its selected positions with Beta success draws"]
    F["Store q = 1 - p in this component's column"]
    G{"More components?"}
    H["Calculate design, implementation, operation, and top-event failures with OR-gate equations"]
    I["likelihood = q_top^k_fail * (1 - q_top)^(n_test - k_fail)"]
    J{"Likelihood sum finite and positive?"}
    K["Stop: posterior weights cannot be calculated"]
    L["posterior_weights = likelihood / sum of likelihoods"]
    M["Calculate effective sample size; warn if below 1 percent of n_prior"]
    N["Select n_posterior row indices with replacement using the weights"]
    O["Use the same indices for every component, branch, and top-event array"]
    A --> B --> C --> D --> E --> F --> G
    G -- "Yes" --> A
    G -- "No" --> H --> I --> J
    J -- "No" --> K
    J -- "Yes" --> L --> M --> N --> O
```

Equal weights let section 16 use ordinary means for its mixture statistics. Between-rater variance is still included. The selected-profile loop samples directly from the equal-weight mixture. Whole-row resampling in section 18 preserves the associations created by the fault-tree calculation.

## 6. Summary columns and implementation details

Section 19 reads the samples for each node and creates a `summary_row` dictionary. Each key becomes a column heading when the list of dictionaries becomes a DataFrame.

| Column suffix | Meaning |
| --- | --- |
| `NSamples` | Number of probability draws. |
| `Mean` | Average failure probability. |
| `Std` | Population standard deviation (`ddof=0`). |
| `Median` | Middle probability estimate. |
| `P025`, `P95`, `P975` | 2.5th, 95th, and 97.5th percentiles, using the Hazen method. |
| `Pexc` | Fraction of draws with failure probability greater than `q_req`; top event only. |
| `Pmeet` | One minus `Pexc`, meaning failure probability at or below `q_req`; top event only. |

`Prior` prefixes refer to samples before the evidence update; `Post` prefixes refer to the resampled posterior. The 2.5th and 97.5th percentiles delimit the central 95 percent interval of the sampled failure probabilities.

The script uses NumPy, pandas, SciPy, Matplotlib, and openpyxl. SciPy's Beta density is needed for the component plots. Standard-library `json` converts arrays to text for Excel cells and saves the run record; it does not calculate probabilities. The script uses common histogram bin edges for the two overlaid distributions. The failure tree reads all eleven nodes from `NodeSummary`.
