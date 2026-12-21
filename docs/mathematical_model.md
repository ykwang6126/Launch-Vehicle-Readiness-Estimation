# Mathematical model

This guide explains how LVReadiness turns assessment scores into estimates of mission success and updates those estimates with test evidence.

## Nomenclature

| Symbol | Meaning |
| --- | --- |
| $i$, $j$, $k$, $r$ | Monte Carlo draw, basic event, indicator, and rater indices. In equation (22), $k$ indexes the draws summed for normalization. |
| $M$, $N$, $R$ | Number of basic events, Monte Carlo draws, and retained raters for a component, respectively. |
| $p_{success}$ | Overall mission success probability. |
| $p_{dsgn}$, $p_{impl}$, $p_{op}$ | Design, implementation, and operational success probabilities. |
| $p_C$, $p_{V,d}$ | Concept adequacy and design verification probabilities. |
| $p_M$, $p_I$, $p_{V,i}$ | Manufacturing, assembly and integration, and implementation verification probabilities. |
| $p_S$, $p_E$ | Operational setup and execution success probabilities. |
| $Z_{k,jr}^{(T)}$, $Z_{k,jr}^{(O)}$ | Technical and organizational scores for indicator $k$, component $j$, and rater $r$. |
| $Z_{T,jr}$, $Z_{O,jr}$ | Mean technical and organizational scores for component $j$ and rater $r$. |
| $\mu_{T,jr}$, $m_{O,jr}$, $s_{O,jr}$ | Technical baseline success probability, organizational modifier, and organizational base strength. The mapping table omits the component and rater indices. |
| $\mu_{jr}$, $s_{jr}$, $\lambda_{\mathrm{phase}}$ | Prior mean success probability, prior strength, and lifecycle strength multiplier. |
| $p_{jr}$, $\alpha_{jr}^{(p)}$, $\beta_{jr}^{(p)}$ | Rater-specific success probability and its two Beta shape parameters. |
| $p$, $f_r(p)$, $f(p)$ | Component success probability, rater-specific prior density, and pooled prior density. |
| $\omega_r$ | Rater $r$'s weight within a component's pool. |
| $\alpha_r^{(p)}$, $\beta_r^{(p)}$, $\mu_r$, $s_r$, $V_r$ | Beta shape parameters, mean, strength, and variance for rater $r$ after omitting the component index. |
| $\bar{\mu}$, $V_{\mathrm{within}}$, $V_{\mathrm{between}}$, $V_{\mathrm{pool}}$ | Pooled mean, within-rater variance, between-rater variance, and total pooled variance. |
| $p_j^{(i)}$, $q_j^{(i)}$ | Success and failure probabilities for basic event $j$ in draw $i$. |
| $q_{top,pri}$, $q_{top,post}$, $q_{top,pri}^{(i)}$ | Prior and posterior top-event failure distributions, and top-event failure probability in prior draw $i$. |
| $N_t$, $K_t$ | Number of test trials and observed failures. |
| $L$, $L_i$, $w_i$ | Test likelihood function, its value at prior draw $i$, and that draw's normalized posterior weight. |
| $\mu_{post}$, $\sigma_{post}$ | Posterior mean and standard deviation of the top-event failure probability. |
| $\mathrm{ESS}$ | Effective sample size of the weighted Monte Carlo draws. |

## Success probability decomposition

![Success tree showing mission success above design, implementation, and operations, with seven basic events across the three branches](figures/success_tree.jpg)

*Success tree from Figure 3 of the SciTech paper.*

The success tree has three branches: design, implementation, and operations. Its seven basic events are concept adequacy, design verification, manufacturing, assembly and integration, implementation verification, operational setup, and operational execution.

$$
p_{success} = p_{dsgn} \cdot p_{impl} \cdot p_{op} \qquad (1)
$$

$$
p_{dsgn} = p_C \cdot p_{V,d} \qquad (2)
$$

$$
p_{impl} = p_M \cdot p_I \cdot p_{V,i} \qquad (3)
$$

$$
p_{op} = p_S \cdot p_E \qquad (4)
$$

## Indicator scores and prior parameters

For component $j$ and rater $r$, average the technical and organizational indicators separately. The index $k$ identifies an indicator.

$$
Z_{T,jr} = \mathrm{mean}(Z_{k,jr}^{(T)}) \qquad (5)
$$

$$
Z_{O,jr} = \mathrm{mean}(Z_{k,jr}^{(O)}) \qquad (6)
$$

The technical score gives the baseline $\mu_{T,jr}$. The organizational score gives the modifier $m_{O,jr}$ and the base strength $s_{O,jr}$. The prior mean is clipped to the interval $[0.01, 0.99]$. The lifecycle factor $\lambda_{\mathrm{phase}}$ scales the prior strength.

$$
\mu_{jr} = \mathrm{clip}(\mu_{T,jr} \cdot m_{O,jr}) \qquad (7)
$$

$$
s_{jr} = s_{O,jr} \cdot \lambda_{\mathrm{phase}} \qquad (8)
$$

**Table 1. Mapping from qualitative score levels to parameter values**

| Parameter | L0 | L1 | L2 | L3 | L4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| $\mu_T$ | 0.40 | 0.60 | 0.75 | 0.88 | 0.96 |
| $m_O$ | 0.90 | 0.99 | 1.03 | 1.07 | 1.10 |
| $s_O$ | 4 | 8 | 12 | 16 | 20 |

**Table 2. Lifecycle scaling factor for confidence strength**

| Lifecycle phase | Strength multiplier |
| --- | ---: |
| SFR (System Functional Review) | 0.7 |
| PDR (Preliminary Design Review) | 1.0 |
| CDR (Critical Design Review) | 1.3 |
| TRR (Test Readiness Review) | 1.6 |
| SVR (System Verification Review) | 2.0 |

The superscript $(p)$ denotes success space. For a given mean, greater strength produces a narrower Beta prior.

$$
p_{jr} \sim \mathrm{Beta}\left(\alpha_{jr}^{(p)}, \beta_{jr}^{(p)}\right) \qquad (9)
$$

$$
\alpha_{jr}^{(p)} = \mu_{jr}s_{jr} \qquad (10)
$$

$$
\beta_{jr}^{(p)} = (1-\mu_{jr})s_{jr} \qquad (11)
$$

## Rater pooling

For a given component, $R$ counts raters who supplied at least one technical and one organizational score. Each retained rater receives weight $\omega_r=1/R$. The paper omits the component index in the pooling equations. The rater's prior density is $f_r(p)$ and its mean, strength, and variance are $\mu_r$, $s_r$, and $V_r$.

$$
f(p) = \sum_{r=1}^R \omega_r f_r(p) \qquad (12)
$$

$$
V_r = \frac{\alpha_r^{(p)}\beta_r^{(p)}}{\left(\alpha_r^{(p)}+\beta_r^{(p)}\right)^2\left(\alpha_r^{(p)}+\beta_r^{(p)}+1\right)}
    = \frac{\mu_r(1-\mu_r)}{s_r+1} \qquad (13)
$$

$$
\bar{\mu} = \sum_{r=1}^R \omega_r \mu_r \qquad (14)
$$

$$
V_{\mathrm{within}} = \sum_{r=1}^R \omega_r V_r \qquad (15)
$$

$$
V_{\mathrm{between}} = \sum_{r=1}^R \omega_r \left(\mu_r-\bar{\mu}\right)^2 \qquad (16)
$$

$$
V_{\mathrm{pool}} = V_{\mathrm{within}}+V_{\mathrm{between}} \qquad (17)
$$

The mixture retains uncertainty within raters' priors and differences between their means. For each draw and component, sample a rater according to the pooling weights, then sample the selected Beta prior.

## Uncertainty propagation

Independently draw from each pooled prior in iteration $i$. Convert each basic-event success probability to failure probability and combine the $M$ events. The model in the paper has seven basic events.

$$
q_j^{(i)} = 1-p_j^{(i)} \qquad (18)
$$

$$
q_{top,pri}^{(i)} = 1-\prod_{j=1}^M \left(1-q_j^{(i)}\right) \qquad (19)
$$

The $N$ draws approximate the prior distribution of the top-event failure probability. The independence assumption applies to the Monte Carlo draws for the basic events.

## Belief updating with test evidence

The update uses $N_t$ comparable trials with $K_t$ observed failures. It assumes conditionally independent binary outcomes and a constant failure probability across the trials. Test outcomes must apply to the assessed element in its mission role and current configuration.

$$
q_{top,post} \propto q_{top,pri} \times L \qquad (20)
$$

$$
L_i = p\left(K_t \mid N_t,q_{top,pri}^{(i)}\right)
    = \binom{N_t}{K_t}\left(q_{top,pri}^{(i)}\right)^{K_t}
      \left(1-q_{top,pri}^{(i)}\right)^{N_t-K_t} \qquad (21)
$$

$$
w_i = \frac{L_i}{\sum_{k=1}^N L_k} \qquad (22)
$$

The paper estimates the posterior mean and variance from the weighted prior draws. The effective sample size (ESS) indicates how concentrated the weights are.

$$
\mu_{post} \approx \sum_{i=1}^N w_i q_{top,pri}^{(i)} \qquad (23)
$$

$$
\sigma_{post}^2 \approx \sum_{i=1}^N w_i \left(q_{top,pri}^{(i)}-\mu_{post}\right)^2 \qquad (24)
$$

$$
\mathrm{ESS} = \frac{1}{\sum_{i=1}^N w_i^2} \qquad (25)
$$

## Indicator disagreement

For each indicator $k$, use the $R$ scored responses within its component and category. Skip indicators with fewer than two scores. Each unordered pair contributes once.

$$
D_k = \frac{1}{\binom{R}{2}} \sum_{i<j} |Z_{k,i}-Z_{k,j}| \qquad (26)
$$

The terminal reports the component, indicator and group gap only when $D_k$ strictly exceeds `rater_warning_gap`. This adjustable cutoff is a software setting separate from Eq. (26). It does not affect model weights.

## How the Python script reports results

The [standalone script](../Singular%20Python%20Script/lvreadiness.py) calculates in failure space using the equivalent fault-tree logic. It evaluates the likelihood directly and omits the binomial coefficient because it cancels during normalization. If the total likelihood is zero or invalid, the script stops.

The script resamples whole Monte Carlo rows using the normalized weights, keeping each component and branch paired with its top event. The posterior means and standard deviations in the results workbook summarize those resampled rows. Equations (23) and (24) describe the paper's direct weighted estimates. The workbook's `TopEventSummary` takes its values from the `q_top` row of `NodeSummary`. The fault tree displays prior mean (SD) at every node and posterior mean (SD) at the top event.
