# R3 protocol and independent-review packet (development design, not registration)
2027-01-01 ET. R3 branch follows consolidated draft PR #1. No merge, new pilot root or confirmatory data. R0/R1/R2 external review remains open; a draft PR is not independent review.

## Methodological literature fact-check (targeted, not R0 closure)

- El-Yaniv and Wiener (2010), [On the Foundations of Noise-free Selective Classification](https://www.jmlr.org/papers/v11/el-yaniv10a.html), JMLR 11:1605–1641, primary abstract accessed: risk–coverage trade-off predates ATLAS. Their noise-free characterization does not establish calibrated financial evidence scores. Define coverage and conditional risk separately; abstention is not automatically error-free improvement.
- Cameron and Miller (2015), [A Practitioner's Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317), JHR 50:317–372; [institutional repository](https://escholarship.org/uc/item/1jq5d0pq), [author-hosted PDF section VI, p. 26](https://facultysites.dss.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf#page=26): paired cluster resampling preserves within-cluster dependence; the paper cautions about small-cluster inference and method applicability. ATLAS's resampling of reused deterministic seeds is a pipeline diagnostic, not validated coverage for a population.
- Berger and Hsu (1996), [Bioequivalence Trials, Intersection–Union Tests and Equivalence Confidence Sets](https://doi.org/10.1214/ss/1032280304), Statistical Science 11(4), starting p. 283; [author-hosted full text, section 3, Theorem 1](https://www.public.asu.edu/~rlberge1/papers/statsci96.pdf#page=6): if the overall null is a union and rejection requires all pre-specified component nulls to be rejected by valid level-alpha tests, the joint test is level-alpha. This does not justify unadjusted individual claims, outcome selection or post-pilot threshold tuning. The paper's application is bioequivalence, not finance; only the statistical principle is relevant here.

These are methodological precedents, not validation of the generator, actual financial truth, or the novelty claims. External R0 full-text/second-reader review remains open.

## Fixed-cutoff development exercise

Use all previously exposed public seed clusters 0–63. Calibration: seeds 0–31, 384 views. Evaluation: seeds 32–63, 384 views. No new root, no holdout. The partition simulates a prospective pipeline; data was previously examined in M2–R2 and no claim of independent validation is possible. All 12 matched views per seed preserved; no oracle labels used in score generation, calibration, cutoff construction, or application. Oracle seed is used only for partition routing, and the truth reference only for scoring evaluation outcomes. Candidate direction separate from numeric score, always conditional on admitted evidence, not operational authorization.

Methods:
- issuer margin: signed issuer's point comparison.
- independent margin: authenticated source-only M3 bounds at selected directional endpoints.
- experimental reconciliation priority: *same independent direction*, ranked tier 2 if strict M4 reconciliation also produces that direction, tier 1 if signed issuer produces same direction without full strict gate, else tier 0 for a direction from independent evidence. A nondirectional candidate cannot become directional. Tier 1 and tier 0 are deliberately **not** successful M4 reconciliation; they may have missing evidence, conflicts or collusion. Neither is eligible for real-world assurance under M4. Treat as exploratory ranking/control, not a replacement gate.

Relative endpoint separation = |left-right| / max(1,left+right), exact rational; for each comparator rank by tier, separation, stable SHA-256 case-ID tie and unique case ID. Tiers override margin, not inferred probabilities. Fit each threshold independently at illustrative target 5%, 10%, 20%, 40% of all calibration views (floor counts 19, 38, 76, 153); if feasible count is lower, mark saturation/all available; if target zero, accept none. Cutoff captures fixed lexicographic boundary from calibration cases only, ties deterministic. Apply unchanged per case to evaluation; do not enforce actual coverage using evaluation results or labels. No thresholds registered; grid selected for illustration without external justification. Report actual coverage, not requested target. All 12 cutoffs achieved calibration target. Full observed threshold details, regimes/strata and clean trusted slices in R3_DEVELOPMENT_DIAGNOSTICS.json.

| Evaluation method | Directions | Unsupported | Economic errors | Supported |
|---|---:|---:|---:|---:|
| Strict reconciled | 24 | 4 | 1 | 20 |
| Issuer margin 5% | 3 | 2 | 0 | 1 |
| Independent margin 5% | 14 | 12 | 0 | 2 |
| Priority 5% | 16 | 4 | 1 | 12 |
| Issuer margin 10% | 15 | 12 | 3 | 3 |
| Independent margin 10% | 30 | 20 | 2 | 10 |
| Priority 10% | 34 | 12 | 1 | 22 |
| Issuer margin 20% | 45 | 36 | 6 | 9 |
| Independent margin 20% | 53 | 33 | 5 | 20 |
| Priority 20% | 68 | 39 | 6 | 29 |
| Issuer margin 40% | 126 | 102 | 21 | 24 |
| Independent margin 40% | 152 | 111 | 24 | 41 |
| Priority 40% | 153 | 100 | 19 | 53 |

All denominators 384 views; 81 reference-supported, 303 insufficient. 32 clean trusted views, 20 reference-supported: strict and priority at 10/20/40 each retain all 20 supported clean-trusted directions (not all 32 views); 10% priority retains 22/81 supported directions overall vs strict 20/81, but adds 8 unsupported outputs and still abstains on 350/384. At 20%, priority has more coverage and more unsupported than independent, so improvement not uniform. At 40% almost matched achieved coverage (153 vs 152) and priority has fewer unsupported and economic errors than independent here; both have high unsupported conditional rates. Do not claim statistical superiority or choose 10%/40% as the operating point after looking. None of these makes unsupported directions operationally acceptable. No new proof or auditor code is evaluated; signed-only ranking variants.

## Cluster-aware metrics and uncertainty

Define view-level D (directional), U (unsupported), E (economic false), S (reference support exists), T (direction equals support), A (abstention when S=0). Total views V. Report D/V, U/V, E/V, U/D, E/D, T/S, D*S/S (direction issued given reference support, including wrong direction), and A/(V-S). U includes E under the R1 definition. A wrong supported-case direction does not count as T or as abstention. Preserve numerators/denominators, use null for zero denominator. All-regime natural mixture is equal by construction, not a prevalence estimate. Clean trusted conditioning is retrospective and not a live selection rule. Pair all methods at view level. Sum counts within each seed cluster, then compute ratio of totals. Paired bootstrap resamples complete seed clusters with replacement, same draw for both methods; report second-minus-first, nearest-rank descriptive 2.5/97.5 percentiles, valid/undefined replicate counts. 1,000 fixed-seed resamples on known evaluation data. This is not inference from independent data, not a confirmatory CI or multiplicity-adjusted decision. Test validation detects duplicate/missing stratum/regime views and demonstrates undefined ratios in sparse resamples.

For example, priority 10% vs independent 10% observed U/V difference -8/384 (-2.083 pp), descriptive percentile range -4.167 to 0 pp; directional coverage difference +4/384 (+1.042 pp), range -2.604 to +4.427 pp. Actual coverage not equal. At 20%, unsupported difference reverses. No p-values or optimization based on these outcomes.

## Hypothetical power sensitivity — not sample selection

For fixed absolute paired cluster mean endpoints, approximate component power under an assumed positive distance Delta from the null boundary, cluster SD sigma, one-sided alpha: Phi(sqrt(n)*Delta/sigma - z_(1-alpha)). Solve n=ceil(((z_(1-alpha)+z_power)*sigma/Delta)^2), min 2 in diagnostic. This is asymptotic normal arithmetic, not power for ratio endpoints, finite-cluster inference, learned thresholds or sparse labels. For two valid co-primary component tests, intersection-union rejection requires both; no assumption of independent component power. P(both pass) >= max(0,p1+p2-1) by the union bound. R3_HYPOTHETICAL_POWER.json sweeps assumed sigmas .05/.10/.20 and effects .02/.05/.10 at illustrative one-sided alpha .05 and component power .90; resulting component counts vary 3–857. The large sensitivity is the point. Neither alpha, power, effect, margin nor sample size is approved; no measured pilot variance used. True joint design requires fresh pilot cluster effects, denominator availability, dependence, frozen comparator thresholds, proper finite-sample interval/test assessment and simulation. No normal approximation used to assert a current effect.

## Independent review and release checklist — all pending

| Gate | Reviewer deliverable | Current state |
|---|---|---|
| R0 search & novelty | Full text or documented inaccessible sources; comparator adjudication and scope; independent reader | Open |
| R1 reference | Validate whole-source exclusion vs partial salvage, context/identity/caps coverage, economic truth vs support, materiality, counterexample and label ambiguity audit | Open |
| R2 proof scope | Separate signed adapter, transparent auditor and public record-level privacy; external code/cryptographic review; real competitor inclusion or narrowed proxy | Open |
| R3 experimental estimand | Choose one primary pair, direction vs favorable-only, estimand(s), independent practical margins/coverage requirements, domain assumptions, population weights, exclusions and handling zero denominator | Open |
| R3 thresholds | Freeze score features, fitting split and tie rule; disallow ranking tiers if scope cannot support candidate conclusions; independently justify fixed targets and calibration on a separate disjoint partition if required | Open |
| R3 pilot | New disjoint root commitment before any seeded generation, reviewed protocol/code hash, no old pilot relabeling | HOLD |
| R4 | Joint hypothesis logic and validated tests; sample/power chosen from independently approved fresh pilot, registered protocol and holdout commitment | HOLD |

Draft PR is review invitation, not approval. An accountable reviewer must document identity/role, artifact versions, findings, corrections and explicit acceptance before advancing. No independent reviewer is represented as having completed any step. No fresh pilot or confirmatory root is created by this work; modules reject nondevelopment seed-count ranges and use only public development seeds. No real credit, investment, settlement or regulatory decisions. Future experiments preserve all outcomes including negative conclusions.
