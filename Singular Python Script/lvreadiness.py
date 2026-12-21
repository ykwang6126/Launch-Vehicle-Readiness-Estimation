"""Launch vehicle readiness analysis in one Python script.
Reads an Excel worksheet and runs the Monte Carlo and Bayesian readiness analysis.
Saves plots, result tables, and the settings used for each run.
"""

# %% 1. Imports
from argparse import ArgumentParser
from datetime import datetime
from itertools import combinations
from pathlib import Path
from tempfile import mkdtemp
import json
import math
import warnings  #gives warnings without ending the code

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from scipy.stats import beta as beta_distribution


# %% 2. USER SETTINGS — edit values in this block
# ============================================================================
# For a routine assessment, edit the Excel workbook and leave these defaults.
# Enter the phase, test counts and failure limit (q_req) in that workbook.

# Input and output
workbook_name = "Inputs_sheet.xlsx"  # File beside this script or a full path.
worksheet_name = "Assessments"      # Exact name of the worksheet tab.
run_name = ""                       # Leave blank for a timestamp.

# Group disagreement (Eq. 26)
rater_warning_gap = 1.0  # Flag group gaps above this many score points (0 to 4).

# Simulation and plots
random_seed = 1        # Keep fixed to repeat a run with the same inputs.
n_prior = 200_000      # Number of prior draws. Use a positive integer.
n_posterior = 50_000   # Number of posterior resamples. Use a positive integer.
histogram_bins = 200   # Positive integer. Changes the plot only.

# Advanced calibration — change only when revising the model assumptions.
# Corresponding positions in these arrays describe the same score level.
score_levels = np.array([0, 1, 2, 3, 4], dtype=float)

# Technical score -> base mean of the component success probability.
mu_t_levels = np.array([0.40, 0.60, 0.75, 0.88, 0.96])

# Organizational score -> multiplier on that mean and base Beta strength.
m_o_levels = np.array([0.90, 0.99, 1.03, 1.07, 1.10])
s_o_levels = np.array([4, 8, 12, 16, 20], dtype=float)


# Each phase uses the strength multiplier at the same position below.
phase_levels = ["SFR", "PDR", "CDR", "TRR", "SVR"]
lambda_levels = np.array([0.7, 1.0, 1.3, 1.6, 2.0])

# ============================ END USER SETTINGS =============================
# The remaining sections read the inputs, run the model and save the results.


# %% 3. Read command-line overrides
# Relative workbook paths start beside this script.
script_dir = Path(__file__).resolve().parent
parser = ArgumentParser(description="Estimate launch vehicle readiness from an Excel worksheet.")
parser.add_argument("--input", type=Path, default=Path(workbook_name), help="Excel workbook path")
parser.add_argument("--sheet", default=worksheet_name, help="Excel worksheet tab name")
parser.add_argument("--run-name", default=run_name, help="Optional name for the output folder")
arguments = parser.parse_args()
input_file = (script_dir / arguments.input).resolve()
input_sheet = arguments.sheet
run_name = arguments.run_name.strip()
if len(run_name) > 70 or any(not (char.isalnum() or char in " -_") for char in run_name):
    parser.error("Run names can use up to 70 letters, digits, spaces, hyphens, or underscores.")

# %% 4. Set output paths and timestamp
output_root = script_dir / "outputs"
run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]

# %% 5. Initialize the random number generator
rng = np.random.default_rng(random_seed)


# %% 6. Component and basic-event order
# Keep these lists aligned: each component corresponds to one failure event.
component_order = ["Concept", "Design Verification", "Manufacturing", "Assembly and Integration", "Impl. Verification", "Operation Setup", "Operation Execution",]

basic_event_order = ["q_C", "q_Vd", "q_M", "q_I", "q_Vi", "q_S", "q_E"]


# %% 8. Load the selected worksheet
if not input_file.is_file():
    raise FileNotFoundError(
        f"Input workbook not found: {input_file}. Set workbook_name in section 2 or pass --input."
    )

# Keep blank cells empty and preserve text IDs such as NA.
print(f"Input workbook: {input_file}")
print(f"Worksheet: {input_sheet}")
with pd.ExcelFile(input_file, engine="openpyxl") as workbook:
    if input_sheet not in workbook.sheet_names:
        available_sheets = ", ".join(repr(name) for name in workbook.sheet_names)
        raise ValueError(
            f"Worksheet {input_sheet!r} was not found. Available tabs: {available_sheets}. "
            "Set worksheet_name in section 2 or pass --sheet."
        )
    input_table = pd.read_excel(workbook, sheet_name=input_sheet, dtype=object, keep_default_na=False)

# Clean text once, instead of repeating this for each column later.
# Numbers are converted back where needed.
for column in input_table.columns:
    input_table[column] = input_table[column].fillna("")
    input_table[column] = input_table[column].astype(str)
    input_table[column] = input_table[column].str.strip()


# %% 9. Read the lifecycle phase
# Use the exact worksheet heading instead of searching for spelling variants.
phase_column = "Lifecycle Phase"
if phase_column not in input_table.columns:
    raise ValueError(f"Worksheet {input_sheet!r} needs a Lifecycle Phase column.")

phase_entries = input_table[phase_column].str.upper()
phase_entries = phase_entries[phase_entries != ""]
if phase_entries.empty:
    raise ValueError("Lifecycle phase column is empty.")
if phase_entries.nunique() != 1:
    raise ValueError("Lifecycle phase column must contain one unique phase.")

phase_name = phase_entries.iloc[0]
if phase_name not in phase_levels:
    raise ValueError(f"Unsupported lifecycle phase: {phase_name}")
phase_position = phase_levels.index(phase_name)
lambda_phase = lambda_levels[phase_position]


# %% 10. Reads and validates the test evidence and required failure probability
# A setting can appear once or repeat, but all its nonblank values must agree.
settings = []
for setting_name in ["n_test", "k_fail", "q_req"]:
    if setting_name not in input_table.columns:
        raise ValueError(f"Worksheet {input_sheet!r} is missing column: {setting_name}")

    values = input_table[setting_name]
    values = values[values != ""]
    values = pd.to_numeric(values, errors="coerce")
    if values.empty:
        raise ValueError(f"Column {setting_name} is empty.")
    if not np.isfinite(values).all():
        raise ValueError(f"Column {setting_name} contains a nonnumeric or nonfinite value.")
    if values.nunique() != 1:
        raise ValueError(f"Column {setting_name} must contain one unique value.")

    # All nonblank entries agree, so use the first one.
    settings.append(float(values.iloc[0]))

# Assign the three values in the same order as the loop above.
# q_threshold is the largest acceptable top-event failure probability.
# The workbook calls it q_req. For a 5% limit enter 0.05. Equality meets the limit.
n_test, k_fail, q_threshold = settings

if n_test < 0 or not n_test.is_integer():
    raise ValueError("n_test must be a nonnegative integer.")
if k_fail < 0 or not k_fail.is_integer():
    raise ValueError("k_fail must be a nonnegative integer.")
if k_fail > n_test:
    raise ValueError("k_fail must be <= n_test.")
if not 0 <= q_threshold <= 1:
    raise ValueError("q_req must be between 0 and 1.")
# Python-specific: store the validated whole-number counts as integers.
n_test = int(n_test)
k_fail = int(k_fail)


# %% 11. Cleans and checks the assessment rows
required_columns = ["Branch", "Component", "Indicator", "Cat", "Z", "RaterID"]
for column in required_columns:
    if column not in input_table.columns:
        raise ValueError(f"Worksheet {input_sheet!r} is missing column: {column}")

# Excel row 1 contains headers, so the first data row is row 2.
input_table["SourceRow"] = np.arange(2, len(input_table) + 2)

# Ignore rows with no assessment content, even if they contain run settings.
assessment_columns = required_columns.copy()
if "Status" in input_table.columns:
    assessment_columns.append("Status")

# Check one row at a time and collect the rows whose assessment cells are blank.
empty_rows = []
for row_index in input_table.index:
    assessment_values = input_table.loc[row_index, assessment_columns]
    if (assessment_values == "").all():
        empty_rows.append(row_index)

input_table = input_table.drop(index=empty_rows)
if input_table.empty:
    raise ValueError(f"Worksheet {input_sheet!r} has no assessment rows.")

# Read each component name, recognize its spelling, and write the standard name. Standardizes Spelling
for row_index in input_table.index:
    component_name = input_table.loc[row_index, "Component"]

    # Split into words and join them with one space to remove extra whitespace.
    words = component_name.split()
    component_name = " ".join(words)
    lowercase_name = component_name.lower()

    if lowercase_name in ["concept", "design concept"]:
        component_name = "Concept"

    elif lowercase_name == "design verification":
        component_name = "Design Verification"

    elif lowercase_name == "manufacturing":
        component_name = "Manufacturing"

    elif lowercase_name in [
        "integration",
        "assembly & integration",
        "assembly/integration",
        "assembly and integration",
    ]:
        component_name = "Assembly and Integration"

    elif lowercase_name in [
        "implementation verification",
        "impl. verification",
        "impl verification",
    ]:
        component_name = "Impl. Verification"

    elif lowercase_name in ["operational setup", "operation setup"]:
        component_name = "Operation Setup"

    elif lowercase_name in ["operational execution", "operation execution"]:
        component_name = "Operation Execution"

    input_table.loc[row_index, "Component"] = component_name

input_table["Cat"] = input_table["Cat"].str.upper()
for column in ["Branch", "Component", "Indicator"]:
    if (input_table[column] == "").any():
        raise ValueError(f"Every assessment row needs {column}.")
if not input_table["Cat"].isin(["T", "O"]).all():
    raise ValueError("Cat must be T or O on every assessment row.")

# Only the explicit status 'Unable to assess' excludes a row (ignoring case).
input_table["Unassessed"] = False
if "Status" in input_table.columns:
    status = input_table["Status"].str.lower()
    input_table["Unassessed"] = status == "unable to assess"
score_is_filled = input_table["Z"] != ""
unassessed_row_has_score = input_table["Unassessed"] & score_is_filled
if unassessed_row_has_score.any():
    raise ValueError("Rows marked Unable to assess must have blank Z. Clear the score explicitly.")
input_table["Z"] = pd.to_numeric(input_table["Z"], errors="coerce")


# %% 12. Turns individual indicator scores into one assessment profile for each component and rater
# Average T and O separately for each person and component.
# Coverage checking uses validateComponentCoverage (lines 621-629).
for component in component_order:
    if not (input_table["Component"] == component).any():
        raise ValueError(f"Missing required component: {component}")
if not input_table["Component"].isin(component_order).all():
    raise ValueError(f"Worksheet {input_sheet!r} contains an unknown Component.")
if (input_table["RaterID"] == "").any():
    raise ValueError("RaterID must be filled on every assessment row.")

expected_branches = ["Design", "Design", "Implementation", "Implementation", "Implementation", "Operation", "Operation",]
# Check the assessments before calculating the profile averages.
for component_index in range(len(component_order)):
    component = component_order[component_index]
    expected_branch = expected_branches[component_index]
    component_rows = input_table.loc[input_table["Component"] == component]

    for branch in component_rows["Branch"]:
        if branch.lower() != expected_branch.lower():
            raise ValueError(f"Wrong Branch for component {component}.")

# within the same component. Compare indicator names in lowercase.
assessment_names = input_table[["Component", "RaterID", "Indicator"]].copy()
assessment_names["Indicator"] = assessment_names["Indicator"].str.lower()
duplicate_rows = assessment_names.duplicated()
if duplicate_rows.any():
    duplicate = input_table.loc[duplicate_rows].iloc[0]
    component = duplicate["Component"]
    rater_id = duplicate["RaterID"]
    raise ValueError(f"Duplicate indicator within {component} / {rater_id}.")

excluded_rows = input_table.loc[input_table["Unassessed"] == True]
if not excluded_rows.empty:
    excel_rows = excluded_rows["SourceRow"].tolist()
    warnings.warn(f"Excluded unassessed indicators at Excel rows {excel_rows}.")

scored_input = input_table.loc[input_table["Unassessed"] == False]
bad_rows = []
for row_index in scored_input.index:
    score = scored_input.loc[row_index, "Z"]
    if not np.isfinite(score) or score < 0 or score > 4:
        excel_row = int(scored_input.loc[row_index, "SourceRow"])
        bad_rows.append(excel_row)

if len(bad_rows) > 0:
    raise ValueError(f"Invalid Z at Excel rows {bad_rows}. Scores must be between 0 and 4.")

# Equation 26 measures disagreement on one indicator, not across a component.
def indicator_disagreement(scores):
    """Average the absolute score gap over distinct pairs of raters (Eq. 26)."""
    gaps = [abs(a - b) for a, b in combinations(scores, 2)]
    return np.mean(gaps) if gaps else None


def report_group_gaps(scores, warning_gap):
    """Report indicators whose mean pairwise gap exceeds the cutoff."""
    if not 0 <= warning_gap <= 4:
        raise ValueError("rater_warning_gap must be between 0 and 4.")

    warnings_by_component = {}
    responses = scores.assign(question=scores["Indicator"].str.lower())
    for (component, _, _), answers in responses.groupby(["Component", "Cat", "question"], sort=False):
        group_gap = indicator_disagreement(answers["Z"])
        if group_gap is None or group_gap <= warning_gap:
            continue

        indicator = answers["Indicator"].iloc[0]
        line = f"{indicator} | Group gap {group_gap:.2f}"
        warnings_by_component.setdefault(component, []).append(line)

    if warnings_by_component:
        print(f"\nGroup warnings | Threshold (points) = {warning_gap:g}")
        for component, lines in warnings_by_component.items():
            print(f"\n{component}")
            for line in lines:
                print(f"  {line}")
        print()


report_group_gaps(scored_input, rater_warning_gap)

# Build one summary row (technical score and organizational score) for each component and rater.
profile_rows = []
# Read the component and its branch from the same position in their lists.
for component_index in range(len(component_order)):
    component = component_order[component_index]
    branch = expected_branches[component_index]
    component_rows = input_table.loc[input_table["Component"] == component]

    # groupby gives us one person's ID and all their assessment rows at a time.
    # sort=False keeps raters in their original worksheet order.
    for rater_id, rater_rows in component_rows.groupby("RaterID", sort=False):
        # Leave out assessments marked Unable to assess.
        scored_rows = rater_rows.loc[rater_rows["Unassessed"] == False]

        # Get the technical and organizational scores separately.
        technical_scores = scored_rows.loc[scored_rows["Cat"] == "T", "Z"]
        organizational_scores = scored_rows.loc[scored_rows["Cat"] == "O", "Z"]
        if technical_scores.empty or organizational_scores.empty:
            raise ValueError(f"{component} / {rater_id} needs at least one T and one O score.")

        mean_technical_score = technical_scores.mean()
        mean_organizational_score = organizational_scores.mean()

        # Save the two averages and the number of rows used.
        profile = {
            "Branch": branch,
            "Component": component,
            "RaterID": rater_id,
            "Z_T": mean_technical_score,
            "Z_O": mean_organizational_score,
            "NInputRows": len(rater_rows),
            "NUsedRows": len(scored_rows),
            "NExcludedRows": len(rater_rows) - len(scored_rows),
        }
        profile_rows.append(profile)

rater_table = pd.DataFrame(profile_rows)


# %% 13. converts each rater profile’s average scores into three model parameters (base mean success probability, multiplier, beta-distribution strength) using the mappings defined in section 2
# Work through one component/rater profile at a time.
# .loc[row_index, "column"] reads or writes one cell in the table.
for row_index in rater_table.index:
    technical_score = rater_table.loc[row_index, "Z_T"]
    organizational_score = rater_table.loc[row_index, "Z_O"]

    # np.interp finds the value between the score levels.
    # Example: score 2.5 gives (0.75 + 0.88) / 2 = 0.815.
    base_success_probability = np.interp(technical_score, score_levels, mu_t_levels)

    organizational_multiplier = np.interp(organizational_score, score_levels, m_o_levels)
    base_strength = np.interp(organizational_score, score_levels, s_o_levels)

    # Save these values in the rater parameter table.
    rater_table.loc[row_index, "mu_T"] = base_success_probability
    rater_table.loc[row_index, "m_O"] = organizational_multiplier
    rater_table.loc[row_index, "s_O"] = base_strength


# %% 14. Calculate the Beta distribution for each rater profile
# These distributions describe component SUCCESS probability p.
# Failure probability will later be calculated as q = 1 - p.

for row_index in rater_table.index:
    base_success_probability = rater_table.loc[row_index, "mu_T"]
    organizational_multiplier = rater_table.loc[row_index, "m_O"]
    base_strength = rater_table.loc[row_index, "s_O"]

    mean_success_probability = base_success_probability * organizational_multiplier

    # Keep the mean between 0.01 and 0.99.
    if mean_success_probability < 0.01:
        mean_success_probability = 0.01
    elif mean_success_probability > 0.99:
        mean_success_probability = 0.99

    # At a fixed mean, a larger strength gives a narrower Beta distribution.
    strength = base_strength * lambda_phase

    mean_failure_probability = 1 - mean_success_probability
    alpha = mean_success_probability * strength
    beta = mean_failure_probability * strength

    # Save this profile's calculated values in the table.
    rater_table.loc[row_index, "mu"] = mean_success_probability
    rater_table.loc[row_index, "strength"] = strength
    rater_table.loc[row_index, "alpha_p"] = alpha
    rater_table.loc[row_index, "beta_p"] = beta

# %% 15. Report the run settings
print(f"Lifecycle phase: {phase_name} (strength multiplier {lambda_phase:.2f})")
print(f"Test evidence: {k_fail} failures in {n_test} tests, threshold {q_threshold:g}")
print(f"Assessment rows: {len(input_table)}; component/rater profiles: {len(rater_table)}")


# %% 16. combines the rater distributions for each component and generates its prior Monte Carlo samples, before using test evidence.
# Each column holds one component's failure probabilities.
# Each row represents one possible combination of component probabilities.
#ombines the rater distributions for each component and generates that component’s prior probability samples
number_of_components = len(component_order)
q = np.zeros((n_prior, number_of_components))
pool_summary_rows = []

for component_index in range(number_of_components):
    # 1. Get the profiles for this component.
    component = component_order[component_index]
    belongs_to_component = rater_table["Component"] == component
    component_profiles = rater_table.loc[belongs_to_component]
    number_of_profiles = len(component_profiles)

    if number_of_profiles == 0:
        raise ValueError(f"Component {component} has no usable assessments.")

    # 2. Give each profile equal weight.
    profile_weight = 1 / number_of_profiles
    weights = np.full(number_of_profiles, profile_weight)
    rater_table.loc[belongs_to_component, "WeightWithinComponent"] = profile_weight

    # Use arrays so multiplication is element by element.
    means = component_profiles["mu"].to_numpy()
    alphas = component_profiles["alpha_p"].to_numpy()
    betas = component_profiles["beta_p"].to_numpy()

    # 3. Calculate the pool mean and variance.
    # With equal weights, a weighted average is just the ordinary mean.
    strengths = alphas + betas
    variance_denominator = strengths**2 * (strengths + 1)
    profile_variances = alphas * betas / variance_denominator

    pool_mean = np.mean(means)
    within_rater_variance = np.mean(profile_variances)
    differences_from_pool_mean = means - pool_mean
    between_rater_variance = np.mean(differences_from_pool_mean**2)
    pool_variance = within_rater_variance + between_rater_variance

    # 4. Select a rater profile for each sample, then draw its success probability.
    selected_profiles = rng.choice(number_of_profiles, size=n_prior, replace=True, p=weights)
    success_samples = np.zeros(n_prior)

    for profile_index in range(number_of_profiles):
        uses_this_profile = selected_profiles == profile_index
        number_of_draws = np.count_nonzero(uses_this_profile)
        if number_of_draws > 0:
            alpha = alphas[profile_index]
            beta = betas[profile_index]
            draws = rng.beta(alpha, beta, size=number_of_draws)
            success_samples[uses_this_profile] = draws

    q[:, component_index] = 1 - success_samples

    # 5. Save this component's summary.
    component_summary = {
        "BasicEvent": basic_event_order[component_index],
        "Branch": component_profiles.iloc[0]["Branch"],
        "Component": component,
        "NProfiles": number_of_profiles,
        "PoolMeanP": pool_mean,
        "WithinRaterVariance": within_rater_variance,
        "BetweenRaterVariance": between_rater_variance,
        "PoolVariance": pool_variance,
        "MeanZT": component_profiles["Z_T"].mean(),
        "MeanZO": component_profiles["Z_O"].mean(),
    }
    pool_summary_rows.append(component_summary)

pool_summary = pd.DataFrame(pool_summary_rows)


# %% 17. Calculate the branch and top-event failure probabilities
# q[:, 0] means all sample rows from the first component column.
q_concept = q[:, 0]
q_design_verification = q[:, 1]
q_manufacturing = q[:, 2]
q_integration = q[:, 3]
q_implementation_verification = q[:, 4]
q_operation_setup = q[:, 5]
q_operation_execution = q[:, 6]

# An OR gate fails if any of its inputs fail:
# failure probability = 1 - probability that all inputs succeed.
q_design = 1 - (1 - q_concept) * (1 - q_design_verification)
q_implementation = 1 - (1 - q_manufacturing) * (1 - q_integration) * (1 - q_implementation_verification)
q_operation = 1 - (1 - q_operation_setup) * (1 - q_operation_execution)
q_top = 1 - (1 - q_design) * (1 - q_implementation) * (1 - q_operation)

# %% 18. updates the prior samples using the observed test results, producing posterior samples.
# The likelihood is q_top**k_fail * (1 - q_top)**(n_test - k_fail).
if not np.isfinite(q_top).all() or (q_top < 0).any() or (q_top > 1).any():
    raise ValueError("Failure-probability samples must be finite and within [0, 1].")

number_of_successes = n_test - k_fail
likelihood = q_top**k_fail * (1 - q_top)**number_of_successes
total_likelihood = np.sum(likelihood)

# With many tests, direct likelihoods can become too small to represent.
if not np.isfinite(total_likelihood) or total_likelihood <= 0:
    raise ValueError("Likelihoods are zero or invalid. Cannot calculate posterior weights.")

posterior_weights = likelihood / total_likelihood

effective_sample_size = 1 / np.sum(posterior_weights**2)
if effective_sample_size < 0.01 * n_prior:
    warnings.warn("Posterior effective sample size is low. Increase n_prior.")

# Select whole rows so the components and branches stay paired with q_top.
posterior_indices = rng.choice(n_prior, size=n_posterior, replace=True, p=posterior_weights)
q_posterior = q[posterior_indices, :]
q_design_posterior = q_design[posterior_indices]
q_implementation_posterior = q_implementation[posterior_indices]
q_operation_posterior = q_operation[posterior_indices]
q_top_posterior = q_top[posterior_indices]


# %% 19. Summarize prior and posterior samples for the 11 fault-tree nodes
node_names = basic_event_order + ["q_dsgn", "q_impl", "q_op", "q_top"]
prior_nodes = np.column_stack((q, q_design, q_implementation, q_operation, q_top))
posterior_nodes = np.column_stack((q_posterior, q_design_posterior, q_implementation_posterior, q_operation_posterior, q_top_posterior,))
node_summary_rows = []
for node_index in range(len(node_names)):
    # 1. Get this node's name and its prior and posterior samples.
    node_name = node_names[node_index]
    prior_samples = prior_nodes[:, node_index]
    posterior_samples = posterior_nodes[:, node_index]

    # 2. Calculate requirement probabilities only for the top event.
    # np.nan leaves the other nodes' requirement results blank.
    prior_exceeds = np.nan
    posterior_exceeds = np.nan
    if node_name == "q_top":
        # Probability above threshold = fraction of draws strictly over the limit.
        # This measures uncertainty about meeting the requirement, not the failure rate.
        prior_exceeds = np.mean(prior_samples > q_threshold)
        posterior_exceeds = np.mean(posterior_samples > q_threshold)

    # 3. Build one summary row. Keys are column names; values are results.
    # Use the Hazen method for sample percentiles.
    summary_row = {
        "Node": node_name,
        "PriorNSamples": len(prior_samples),
        "PostNSamples": len(posterior_samples),
        "PriorMean": np.mean(prior_samples),
        "PriorStd": np.std(prior_samples, ddof=0),
        "PriorMedian": np.median(prior_samples),
        "PriorP025": np.percentile(prior_samples, 2.5, method="hazen"),
        "PriorP95": np.percentile(prior_samples, 95, method="hazen"),
        "PriorP975": np.percentile(prior_samples, 97.5, method="hazen"),
        "PriorPexc": prior_exceeds,
        "PriorPmeet": 1 - prior_exceeds,
        "PostMean": np.mean(posterior_samples),
        "PostStd": np.std(posterior_samples, ddof=0),
        "PostMedian": np.median(posterior_samples),
        "PostP025": np.percentile(posterior_samples, 2.5, method="hazen"),
        "PostP95": np.percentile(posterior_samples, 95, method="hazen"),
        "PostP975": np.percentile(posterior_samples, 97.5, method="hazen"),
        "PostPexc": posterior_exceeds,
        "PostPmeet": 1 - posterior_exceeds,
    }
    node_summary_rows.append(summary_row)

# Combine the dictionaries into a table with one row per node.
node_summary = pd.DataFrame(node_summary_rows)

# %% 20. Summarize top-event failure probability for the workbook and terminal
top_event = node_summary.iloc[-1]
top_event_summary = pd.DataFrame([
    {
        "Belief": belief,
        "Mean": top_event[f"{prefix}Mean"],
        "SD": top_event[f"{prefix}Std"],
        "Median": top_event[f"{prefix}Median"],
        "95th percentile": top_event[f"{prefix}P95"],
        "Probability above threshold": top_event[f"{prefix}Pexc"],
    }
    for belief, prefix in (("Prior", "Prior"), ("Posterior", "Post"))
])


# %% 21. creates the output folders and plots the success-probability distributions for each component.
output_root.mkdir(exist_ok=True)
folder_name = f"run_{run_name or run_stamp}"
run_dir = output_root / folder_name
try:
    run_dir.mkdir()
except FileExistsError:
    run_dir = Path(mkdtemp(prefix=f"{folder_name}_", dir=output_root))
tables_file = run_dir / "results.xlsx"
figures_dir = run_dir / "figures"
component_figures_dir = figures_dir / "components"
figures_dir.mkdir()
component_figures_dir.mkdir()

# We draw these figures here, after all analysis calculations are finished.
# The horizontal axis is SUCCESS probability p, not failure probability q.
success_grid = np.linspace(0.001, 0.999, 1500)

for component_index in range(number_of_components):
    # 1. Get this component's rater profiles and pool summary.
    component = component_order[component_index]
    component_profiles = rater_table.loc[rater_table["Component"] == component]
    pool_results = pool_summary.iloc[component_index]

    # 2. Create an empty plot and start the combined density at zero.
    # figure is the whole picture; axes is the plotting area inside it.
    figure, axes = plt.subplots()
    pool_density = np.zeros(len(success_grid))

    # 3. Draw each rater's curve and add their contribution to the pool.
    for row_index in component_profiles.index:

        profile = component_profiles.loc[row_index]
        rater_id = profile["RaterID"]
        alpha = profile["alpha_p"]
        beta = profile["beta_p"]
        weight = profile["WeightWithinComponent"]

        # Evaluate the Beta density at the plotting points in success_grid.
        rater_density = beta_distribution.pdf(success_grid, alpha, beta)
        axes.plot(success_grid, rater_density, label=rater_id)

        weighted_density = weight * rater_density
        pool_density = pool_density + weighted_density

    # 4. Draw the combined distribution.
    axes.plot(success_grid, pool_density, label="Exact equal-weight linear pool",)

    # 5. Mark the mean of the exact pool and label the plot.
    pool_mean = pool_results["PoolMeanP"]
    pool_variance = pool_results["PoolVariance"]
    axes.axvline(pool_mean, label="Pool mean")
    axes.set_xlabel(r"Component success probability ($p_j$)")
    axes.set_ylabel("Probability density")
    axes.set_title(
        f"{component} — prior success probability\n"
        f"Pooled mean = {pool_mean:.3f}, pooled variance = {pool_variance:.4f}"
    )
    axes.legend()
    figure.tight_layout()

    # 6. Make the filename from the standard component name.
    # Example: "Design Verification" becomes "pool_design_verification".
    safe_component_name = component.lower()
    safe_component_name = safe_component_name.replace(".", "")
    safe_component_name = safe_component_name.replace(" ", "_")
    figure_name = "pool_" + safe_component_name

    # 7. Save both copies and close this plot before starting the next one.
    png_file = component_figures_dir / f"{figure_name}.png"
    svg_file = component_figures_dir / f"{figure_name}.svg"
    figure.savefig(png_file)
    figure.savefig(svg_file)
    plt.close(figure)


# %% 22. Plot the top-event update and the fault tree
# Use common bin edges and draw the two histograms as separate overlays.
prior_color = "#377EB8"
posterior_color = "#DC832A"
ink = "#233241"
histogram_edges = np.linspace(0, 1, histogram_bins + 1)

# Normalize the likelihood over the plotting grid for comparison with the densities.
failure_grid = np.linspace(0, 1, 2000)
grid_likelihood = failure_grid**k_fail * (1 - failure_grid)**number_of_successes
likelihood_area = np.trapezoid(grid_likelihood, failure_grid)
if not np.isfinite(likelihood_area) or likelihood_area <= 0:
    raise ValueError("Plotting likelihoods are zero or invalid. Cannot normalize the curve.")

figure, axes = plt.subplots(figsize=(8.5, 5.0), layout="constrained")
axes.set_axisbelow(True)
axes.grid(alpha=0.20)
axes.hist(q_top, bins=histogram_edges, density=True, color=prior_color, alpha=0.40, label="Prior")
axes.hist(
    q_top_posterior, bins=histogram_edges, density=True,
    color=posterior_color, alpha=0.40, label="Posterior",
)
axes.axvline(q_threshold, color="#823955", linestyle="--", label=f"Limit {q_threshold:g}")
axes.plot(
    failure_grid, grid_likelihood / likelihood_area,
    color="#252525", linewidth=1.8, label="Normalized likelihood",
)
axes.set(
    xlim=(0, 1),
    xlabel=r"Top-event failure probability ($q_{top}$)",
    ylabel="Density / normalized likelihood",
    title=f"Top-event probability update · {k_fail} failures in {n_test} tests",
)
axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncols=4, frameon=False)
figure.savefig(figures_dir / "01_top_event_update.png", dpi=180)
figure.savefig(figures_dir / "01_top_event_update.svg")
plt.close(figure)

# These groups match the OR gates used in section 17. Each node displays its
# own sampled statistics, including the dependence after posterior resampling.
tree_groups = [
    ("q_dsgn", "Design", [("q_C", "Concept"), ("q_Vd", "Design\nverification")]),
    (
        "q_impl", "Implementation",
        [
            ("q_M", "Manufacturing"),
            ("q_I", "Assembly &\nintegration"),
            ("q_Vi", "Implementation\nverification"),
        ],
    ),
    ("q_op", "Operations", [("q_S", "Operation\nsetup"), ("q_E", "Operation\nexecution")]),
]

tree_figure, tree_axes = plt.subplots(figsize=(15, 5.3))
tree_figure.subplots_adjust(left=0.025, right=0.975, top=0.84, bottom=0.11)
tree_figure.suptitle("Fault Tree", fontsize=20, fontweight="bold", color=ink, y=0.97)
tree_figure.text(
    0.5, 0.895, "Failure probability: mean (SD) · Compare reds within each row only · ★ Highest prior mean in row",
    ha="center", va="center", fontsize=11, color=ink,
)
tree_axes.set(xlim=(0, 7), ylim=(0, 4.4))
tree_axes.set_axis_off()
statistics_by_node = node_summary.set_index("Node")


# Stretch each row's range separately so small component differences remain visible.
branch_nodes = [node for node, _, _ in tree_groups]
relative_risk = {}
highest_nodes = set()
for row_nodes in (branch_nodes, basic_event_order):
    means = statistics_by_node.loc[row_nodes, "PriorMean"]
    low, high = means.min(), means.max()
    if high == low:
        # No variation: give everyone the same pale fill and omit the star.
        relative_risk.update(dict.fromkeys(row_nodes, 0.0))
    else:
        relative_risk.update(((means - low) / (high - low)).to_dict())
        highest_nodes.update(means.index[means == high])


failure_colors = LinearSegmentedColormap.from_list(
    "failure_probability", ["#fffafa", "#ffdbdd", "#ff8188", "#c01532", "#74001b"]
)


def draw_tree_node(node, label, x, y, width, show_posterior=False):
    """Draw the prior summary and optionally the posterior summary."""
    stats = statistics_by_node.loc[node]
    # Keep the overall result neutral so the two diagnostic rows stand out.
    if node == "q_top":
        fill = "#F2F4F7"
        text_color = ink
    else:
        fill = failure_colors(relative_risk[node])
        text_color = "white" if relative_risk[node] >= 0.65 else "#100608"
        if node in highest_nodes:
            label = "★ " + label

    tree_axes.add_patch(FancyBboxPatch(
        (x - width / 2, y - 0.48), width, 0.96,
        boxstyle="round,pad=0.025,rounding_size=0.08",
        facecolor=fill, edgecolor="#A7B6C3", linewidth=1, zorder=2,
    ))
    tree_axes.text(x, y + 0.22, label, ha="center", va="center",
                   fontsize=9.5, fontweight="bold", color=text_color, zorder=3)
    prior_y = y - 0.07 if show_posterior else y - 0.20
    tree_axes.text(x, prior_y, f"Prior  {stats.PriorMean:.2f} ({stats.PriorStd:.2f})",
                   ha="center", va="center", fontsize=8.3, color=text_color, zorder=3)
    if show_posterior:
        tree_axes.text(x, y - 0.29, f"Post.  {stats.PostMean:.2f} ({stats.PostStd:.2f})",
                       ha="center", va="center", fontsize=8.3, color=text_color, zorder=3)


def connect_tree_nodes(parent_x, parent_y, child_xs, child_y):
    """Connect a parent to the inputs of its OR gate."""
    level = (parent_y + child_y) / 2
    line_options = dict(color="#748796", linewidth=1.1, zorder=1)
    tree_axes.plot([parent_x, parent_x], [parent_y - 0.48, level], **line_options)
    tree_axes.plot([min(child_xs), max(child_xs)], [level, level], **line_options)
    for child_x in child_xs:
        tree_axes.plot([child_x, child_x], [level, child_y + 0.48], **line_options)
    tree_axes.text(
        parent_x, level, "OR", ha="center", va="center", fontsize=8, color=ink,
        bbox=dict(facecolor="white", edgecolor="#A7B6C3", boxstyle="round,pad=0.22"),
        zorder=3,
    )


root_y, branch_y, component_y = 3.82, 2.19, 0.56
branch_positions = [1.0, 3.5, 6.0]
connect_tree_nodes(3.5, root_y, branch_positions, branch_y)
draw_tree_node("q_top", "Top event", 3.5, root_y, 1.48, show_posterior=True)
next_component_x = 0.5
for (node, label, components), branch_x in zip(tree_groups, branch_positions):
    child_positions = [next_component_x + index for index in range(len(components))]
    connect_tree_nodes(branch_x, branch_y, child_positions, component_y)
    draw_tree_node(node, label, branch_x, branch_y, 1.28)
    for (component_node, component_label), component_x in zip(components, child_positions):
        draw_tree_node(component_node, component_label, component_x, component_y, 0.90)
    next_component_x += len(components)
tree_figure.savefig(figures_dir / "02_fault_tree.png", dpi=180)
tree_figure.savefig(figures_dir / "02_fault_tree.svg")
plt.close(tree_figure)


# %% 23. Save the result tables and run settings
# This dictionary holds the values for one row of the RunInfo worksheet.
citation_file = script_dir.parent / "CITATION.cff"
software_version = None
if citation_file.is_file():
    for line in citation_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("version:"):
            software_version = line.partition(":")[2].strip().strip("\"'")
            break

run_information = {
    "RunStamp": run_stamp,
    "RunName": run_name,
    "InputFile": str(input_file),
    "OutputFolder": str(run_dir),
    "N": n_prior,
    "Mpost": n_posterior,
    "n_test": n_test,
    "k_fail": k_fail,
    "q_req": q_threshold,
    "RaterWarningGap": rater_warning_gap,
    "phase_name": phase_name,
    "lambda_phase": float(lambda_phase),
    "InputMode": "linear_pool",
    "InputSheet": input_sheet,
    "PoolingMethod": "exact_equal_weight_linear_pool",
    "EffectiveSampleSize": float(effective_sample_size),
    "SoftwareVersion": software_version,
    "Seed": random_seed,
    "ScoreLevels": json.dumps(score_levels.tolist()),
    "MuTLevels": json.dumps(mu_t_levels.tolist()),
    "MOLevels": json.dumps(m_o_levels.tolist()),
    "SOLevels": json.dumps(s_o_levels.tolist()),
    "PhaseLevels": ",".join(phase_levels),
    "LambdaLevels": json.dumps(lambda_levels.tolist()),
    "MeanClipMin": 0.01,
    "MeanClipMax": 0.99,
    "PoolingWeights": "equal_within_component",
    "NInputRows": len(input_table),
    "NUsedRows": int(rater_table["NUsedRows"].sum()),
    "NExcludedRows": int(rater_table["NExcludedRows"].sum()),
    "NRaters": int(rater_table["RaterID"].nunique()),
    "NProfiles": len(rater_table),
    "Implementation": "Python",
    "FigureFormats": "PNG,SVG",
}
run_info = pd.DataFrame([run_information])

def format_results_sheet(sheet, header_row=1):
    """Style the worksheet while preserving the underlying numeric values."""
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = f"B{header_row + 1}"
    sheet.row_dimensions[header_row].height = 31
    header_fill = PatternFill("solid", fgColor="233E53")
    stripe_fill = PatternFill("solid", fgColor="F0F5F8")
    bottom_rule = Border(bottom=Side(style="thin", color="CAD8E2"))
    for column in sheet.iter_cols(min_row=header_row):
        heading, *cells = column
        heading.fill = header_fill
        heading.font = Font(name="Calibri", color="FFFFFF", bold=True, size=11)
        heading.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        text_width = max((len(cell.value) for cell in cells if isinstance(cell.value, str)), default=0)
        width = max(13, min(max(len(str(heading.value)) + 4, text_width + 3), 46))
        sheet.column_dimensions[heading.column_letter].width = width
        for cell in cells:
            cell.font = Font(name="Calibri", color="233241", size=11)
            cell.border = bottom_rule
            if (cell.row - header_row) % 2 == 0:
                cell.fill = stripe_fill
            if cell.data_type == "n":
                cell.alignment = Alignment(horizontal="right", vertical="center", indent=1)
                if header_row > 1:
                    cell.number_format = "0.00"
                elif isinstance(cell.value, float) and cell.value != 0:
                    magnitude = abs(cell.value)
                    places = max(0, 2 - math.floor(math.log10(magnitude)))
                    cell.number_format = "0.00E+00" if places > 6 else "0" + ("." + "0" * places if places else "")
            else:
                cell.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
            lines = math.ceil(len(cell.value) / max(1, width - 6)) if isinstance(cell.value, str) else 1
            row_dimension = sheet.row_dimensions[cell.row]
            row_dimension.height = max(row_dimension.height or 0, 21, 16 * lines + 5)


with pd.ExcelWriter(tables_file, engine="openpyxl") as workbook:
    top_event_summary.to_excel(workbook, sheet_name="TopEventSummary", index=False, startrow=2)
    for name, table in (
        ("RunInfo", run_info),
        ("RaterParameters", rater_table),
        ("PoolSummary", pool_summary),
        ("NodeSummary", node_summary),
    ):
        table.to_excel(workbook, sheet_name=name, index=False)
        format_results_sheet(workbook.sheets[name])

    summary_sheet = workbook.sheets["TopEventSummary"]
    format_results_sheet(summary_sheet, header_row=3)
    summary_sheet.merge_cells("A1:F1")
    summary_sheet["A1"] = "Top-event failure probability"
    summary_sheet["A1"].font = Font(name="Calibri", color="233241", size=16, bold=True)
    summary_sheet.row_dimensions[1].height = 27
    summary_sheet.merge_cells("A2:F2")
    summary_sheet["A2"] = f"{k_fail} failures in {n_test} tests · Failure-probability threshold {q_threshold:g}"
    summary_sheet["A2"].font = Font(name="Calibri", color="52697B", size=11)
    summary_sheet.row_dimensions[2].height = 22

metadata_file = run_dir / "run_metadata.json"
metadata_text = json.dumps(run_information, indent=2, allow_nan=False)
metadata_file.write_text(metadata_text + "\n", encoding="utf-8")

print(f"\nTop-event failure probability (threshold {q_threshold:g})")
print(top_event_summary.to_string(index=False, float_format=lambda value: f"{value:.2f}"))
print(f"Posterior effective sample size: {effective_sample_size:.2f} of {n_prior}")
print(f"\nSaved results to {run_dir}")
print("  Distributions: figures/01_top_event_update.png")
print("  Summary table: results.xlsx -> TopEventSummary")
print("  Fault Tree: figures/02_fault_tree.png")
