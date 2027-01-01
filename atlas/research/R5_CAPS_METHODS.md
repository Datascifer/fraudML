# R5 coupled liability caps and independent scope evidence (preparatory only)

2027-01-01 ET. Stacked on draft PR #4. This is conditional development analysis, not formal R5 closure, a new pilot, confirmation, independent institutional data or external review.

## Literature fact-check and scope

[Eisenberg and Noe (2001), Systemic Risk in Financial Systems](https://doi.org/10.1287/mnsc.47.2.236.9835), [primary article p. 239](https://math.mcmaster.ca/tom/Research%20Papers/EiseNoe01.pdf#page=5), define nominal obligations, proportional clearing, residual creditor payments and equity. Established methods already address unknown interbank exposures (Gandy and Veraart, 2017, DOI 10.1287/mnsc.2016.2546) and robust network uncertainty (Ahn, Chen and Kim, 2024, DOI 10.1287/opre.2020.0722); see earlier R5 methods for checked sources. [BIS/Bank of England Project Pyxtrial (2024)](https://www.bis.org/project/pyxtrial), [report](https://www.bis.org/publications/project-pyxtrial-monitoring-backing-stablecoins.pdf#page=6), already prototypes monitoring backing via integrated sources. This supports studying external source scope, not claiming that enforceable population caps are available in real markets. ATLAS does not reproduce those systems or claim first bound/first independent reporting. N6–N8 remain candidate gaps. This focused verification is not a systematic review.

## Mathematical construction

Retain fixed nominal internal claims W, resources x>=0, outside liabilities o_i>=1 cent, debt d_i=o_i+sum_j W_ij, recoveries q_i=min(1,(x_i+sum_j W_ji q_j)/d_i), and outside shortfall S=sum_i o_i(1-q_i). Previous R5 derives uniqueness from strict outside fractions, gives componentwise recovery monotonicity, and exact rectangular extrema.

Augment conditional observed liability intervals [l_i,u_i] (possibly unbounded upper) by a finite aggregate ceiling C and disjoint nonempty groups G_k partitioning nodes with finite ceilings C_k. Feasible set:

    l_i <= o_i <= u_i
    sum_i o_i <= C
    sum_{i in G_k} o_i <= C_k

Only upper constraints on o; no joint constraints on x in this version. All amounts exact rational, with integer-cent inputs in the experiment. All lower obligations form a feasible vector exactly when l satisfies every cap (and intervals valid). Otherwise return explicit inconsistent evidence, no intersection, no directional output, and no silent fallback. Missing optional cap means uncapped conditional arithmetic, with unknown upper preserved; invalid supplied cap means rejected and abstain.

Set L=sum_i l_i, L_k=sum_{i in G_k} l_i. The exact projected coordinate maximum is

    h_i = min(u_i, l_i + C - L, l_i + C_k - L_k).

Unknown u_i means no bound from that term. Attained by setting all other coordinates to minima. Exact maximum total liabilities in this partition model:

    T = min(C, sum_k min(C_k, sum_{i in G_k} h_i)).

Necessity follows from group/global ceilings. Sufficiency: start at l, allocate nonnegative increments up to coordinate slack and group slack in any fixed order until total T (disjoint groups; global cap applies to total increments). If greedy cannot attain T, all group/coordinate capacity exhausted, contradicting the formula. Implementation constructs a witness on every feasible set. This formula does not apply to arbitrary overlapping groups.

At x_lo, o>=l implies q(o)<=q(l). Residual equity e_i(o)=max(0,x_i+sum_j W_ji q_j(o)-d_i(o)) therefore cannot increase as o increases. Summing the payment identities cancels internal payments, yielding outside paid P(o)=sum_i x_i-sum_i e_i(o). Consequently P(o)>=P(l). Monotone S in x and o then gives

    S(x,o) <= min(S(x_lo,h), T - P(x_lo,l)) = U.

The projected rectangle uses S(x_lo,h) alone and can include impossible simultaneous maxima. The coupled bound U additionally respects maximum total and a conservative paid-out floor. The lower loss bound is still the attainable favorable corner S(x_hi,l), saturating unbounded resource upper at row debt as in prior R5. All arithmetic Fraction, no floating optimizer. Neither the coupled upper nor projected rectangle is asserted sharp in the constrained set in general. To quantify remaining optimization uncertainty, evaluate clearing at x_lo and feasible max-total allocations from cyclic and reverse-cyclic fixed orders; report the best achieved loss B and exact gap U-B>=0. The constrained maximum lies in [B,U]; zero gap certifies sharpness under the input assumptions, not truthful evidence. With singleton caps the feasible set is rectangular if global ceiling is redundant, so upper gap zero in this additive experiment. A two-node example with W_12=W_21=4 cents, x in [2,5] each, o_i>=1, total liability <=12 gives projected loss [0,18], coupled [0,10], feasible witness 8; do not claim U=8 or an exact maximum from the witness alone. Test exact grid enumeration verifies bounds and projected/max-total extrema.

## Separate cap attestation and threat model

The benchmark generator fixes contract ceilings in the complete synthetic origination inventory before closing balance updates. The auxiliary cap source sums these stipulated ceilings (not closing balances) for the fixed ordered four-node membership. This uses previously exposed synthetic fixtures; no real independent custodian, creditor, clearinghouse or cross-regulatory database. Source construction has privileged access to the synthetic full origination inventory, explicitly a necessary assumption for honest caps. The estimator sees only signed scope-specific group totals and local policy, not individual ceiling inputs in the aggregate/pair profile and not oracle labels. The complete-cap fixture and economic truth originate from the same generator; not empirically independent evidence.

The distinct public Ed25519 test key is not any existing issuer/custody/registry key. New domain/profile, out-of-band expected contexts, ordered member mapping, currency/class/epoch inherited M2 scope, explicit all-benchmark-outside-claims excluding the synthetic internal network, declared population scope, policy/scope digest, issuance/expiry, key and canonical ordered group membership bind a cap claim. The expected contexts are independent of invalid self-reported issuer contexts. This permits an issuer-free cap claim without overriding M4 source admission. Reject wrong key/scope, wrong partition, malformed amounts, expiry and tamper. An authenticated declaration of complete population is *not* a proof of completeness; the new authority may omit obligations or misstate ceilings. Synthetic test keys are public; no production key security, privacy proof, cross-party computation, regulation or legal limit asserted.

Define three disclosures from the same source: aggregate (one group containing all nodes), pairs ({0,1},{2,3}), individual (four singleton groups). Global total is the sum of original ceilings in the honest condition. They disclose progressively more numeric allocation detail; no cryptographic confidentiality guarantee. A matched stress uses a valid signature and floors each group/total cap to 75% of its original value, an invented perturbation (not estimated or tuned). Source semantic fidelity tested after admission against true outside vector. All authentic statements can pass signature/schema checks even when economic scope is false. Missing and tampered cap tested per network and granularity; optional absent cap preserves uncapped estimate, invalid supplied or inconsistent cap returns unavailable and cannot be interpreted as a low-loss conclusion. No cap source role is added to M4 directional approval.

## Experiment

Use exact same 64 mixed-stratum and 16 overlapping clean-only four-node panels, eight evidence patterns, two nominal fixed topologies, and three shocks as R5_MULTINODE_METHODS.md. Reuse 64 prior seeds (256 ledgers, 768 source views), 480 panel-counted topology/shock true states and 3,840 matched scenario views, not independent observations. No fresh partition, sampling or threshold selection. The two source modes and five capped approaches share scenarios; no pooled inference. Same hidden resources/debts, external shocks and topology for each evidence pattern. The true clearing on every distinct panel truth state checked independently via the existing exhaustive default-set reference (not an external review). Baselines role-local and signed independent unchanged. Capped approaches: role-local aggregate rectangular, aggregate coupled, pair coupled, individual coupled, signed-independent pair coupled. The last isolates the inability of honest caps to repair other already-false evidence. Compare availability, finite upper, truth containment, conflict, width, upper witness gap, conditional threshold at zero and inherited illustrative $120,000. All checks exact; median/max decimal cents rounded six fractional digits for reporting. No two-topology envelope or broader topology uncertainty in this pass; no new datasets.

## Results (development only)

Counts are panel-specific correlated scenario views. All honest caps contained true outside vectors (192/192 mixed and 48/48 clean cap certificates, three disclosures per network). All signed-understated certificates authenticated; only 12/192 mixed and 6/48 clean respectively contained true outside vectors. Other source fidelity unchanged.

| Role-local method, honest cap | Mixed finite / misses (3072 views) | Clean finite / misses (768 views) |
|---|---:|---:|
| Uncapped | 0 / 0 | 120 / 0 |
| Aggregate projected rectangle | 3072 / 0 | 768 / 0 |
| Aggregate coupled | 3072 / 0 | 768 / 0 |
| Pair coupled | 3072 / 0 | 768 / 0 |
| Individual coupled | 3072 / 0 | 768 / 0 |

Aggregate cap alone turns 3072 mixed and 648 clean previously unbounded outputs finite. Coupled aggregate vs projected rectangle tightens upper in 3058/3072 mixed and 420/768 clean views. Pair disclosure tightens further in 600 mixed and 514 clean views; individual tightens over pair in 3072 mixed and 648 clean views. Aggregate-coupled upper is certified attained by witness in only 513 mixed and 154 clean views; individual upper exact in all due to redundant global cap and singleton partition. In mixed four-corrupt, median width $12,169,704.28 projected aggregate rectangle, $3,755,655.42 aggregate coupled, $3,755,655.42 pairs, $2,920,723.52 individual. Despite 69.1% median-width reduction via coupling, these wide intervals are not necessarily useful. Aggregate-coupled median witness gap $97,465.84 in that condition, zero in 82/384 views. Median width comparison is not median paired relative reduction.

At $120,000 threshold, mixed role-local yields the same 150 above, zero at-most, 2922 indeterminate directions for all honest cap levels and uncapped. Clean aggregate/pair yields 217 above, 23 at-most, 528 indeterminate; individual adds four correct at-most directions (two each one-missing/one-corrupt). No observed wrong directions for role-local with truthful caps. Honest pair caps combined with unfiltered signed evidence still miss 768 mixed and 182 clean model losses, unchanged from uncapped signed evidence; 81 and 28 false at-most directions respectively, also unchanged. A cap is an upper constraint; it cannot undo invalid admitted asset values or too-small pre-existing liability upper bounds. Finite is not directional, nor is a correct conditional computation proof of economic validity.

### Signed understating caps

| Role-local method, valid signature but reduced cap | Mixed finite / miss / conflict | Clean finite / miss / conflict |
|---|---:|---:|
| Aggregate projected rectangle | 3072 / 0 / 0 | 738 / 60 / 30 |
| Aggregate coupled | 3072 / 0 / 0 | 738 / 66 / 30 |
| Pair coupled | 3042 / 0 / 30 | 600 / 91 / 168 |
| Individual coupled | 2046 / 0 / 1026 | 288 / 147 / 480 |

Mixed no economic misses under conservative role-local reflects wide intervals and/or abstention, **not** valid certificate populations. In clean-only all-trusted evidence yet wrong cap, aggregate coupled admits 72/96, 26 miss and 24 unavailable due to contradiction. The projected rectangle misses 20; tightening a wrong feasible set can increase error. In clean-only four-missing, individual understated cap yields 96 finite, 61 exclude true loss and 11 false low-loss directions among 44 at-most directions. Over all clean scenario views, it generates 27 false at-most among 112 such directions, 480 unavailable. Exact singleton optimization does not ensure correct economic inputs. Signed independent with understated pair caps yields 989/2118 available mixed and 248/582 available clean misses, plus 954/186 inconsistent output respectively. No frequency claim outside synthetic stress. All tampered/absent checks exercised 240 each across panel-counted network/granularity certificates.

## Recommendations

1. Keep the coupled bound as a conditional diagnostic. Retain infinity without a valid cap and abstain on conflict; never replace unknown balance scope with a guessed regulatory ratio or cap.
2. Target source population completeness and independent reconciliation of cap scope. Investigate externally verified contract inventory witnesses, independent sources with different failure domains, epoch/revocation and partial evidence under common-custodian outages. Do not claim that signed group totals establish completeness or privacy.
3. Improve information utility, not just finiteness. Explore better independently supported resource intervals and cap granularity, reporting disclosure cost; use a rigorous constrained search to tighten nonzero witness gaps and extend to overlapping constraints only with a new proof/reference.
4. Next explore broader feasible nominal topology sets and correlated source failure, while preserving original negative findings. External review, R3 fresh disjoint pilot, R4 preregistered confirmation, formal R5 and R6 gates remain open. No changes to primary RQ endpoints or prior data. N6–N8 unresolved.

## Reproduction

    PYTHONPATH=atlas/src python -m atlas_systemic.r5_caps_development --output-dir /tmp/atlas-caps-repeat
    python -m unittest discover -s atlas/tests -q

R5_CAPS_METADATA.json maps panels, each panel file maps honest/understated detail tables. All public results synthetic; no third-party data or Coin Metrics derivatives. Tests include exhaustive small grids against exact fixed points, feasible projection/max-total, partition validation, loss witness gap, scope/replay/tamper/expiry/role/boolean amounts, signed false caps, adapter absence/rejection/conflict, deterministic small run and denominator accounting. All 130 local tests pass; no independent reproduction or production assurance.
