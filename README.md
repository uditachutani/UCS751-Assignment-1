# UCS751: Modeling and Simulation — Assignment 1

**Name:** Udita Chutani  
**Roll number:** 102303581

Complete worked solutions to Questions 1–5, with reproducible numerical calculations.

**Question paper:** [Assignment 1, course repository](https://github.com/psrana/Assignment-for-UCS751---Modeling-and-Simulation/blob/main/Assignment-1.pdf)

## Files and reproduction

- `README.md`: calculations, tables, derivations, and conceptual answers.
- `solution.py`: Python implementation of the numerical exercises and verification checks.
- `results/`: generated CSV tables and `summary.json` containing unrounded results.

Run with Python 3.10 or later; no external packages are required:

```bash
python solution.py
```

The script regenerates `results/` relative to its own location. Numbers below are rounded only for presentation. The supplied uniform streams are used in their stated order. For inverse-CDF generation, the convention is explicitly **F⁻¹(U)**, hence exponential samples use `-mean * ln(1-U)`.

## Question 1 — Single-server FIFO queue

### (a) Hand-simulation table

Let Aᵢ be arrival time, Bᵢ service start, Cᵢ service completion, and Sᵢ service duration. Set A₁ = 0 and C₀ = 0. Then:

- Aᵢ = Aᵢ₋₁ + IATᵢ for i ≥ 2.
- Bᵢ = max(Aᵢ, Cᵢ₋₁), and Cᵢ = Bᵢ + Sᵢ.
- Queue wait Wᵢ = Bᵢ − Aᵢ; system time Tᵢ = Cᵢ − Aᵢ.
- Idle time before customer i: Iᵢ = max(0, Aᵢ − Cᵢ₋₁).

All times are in minutes.

| Customer | IAT | Service | Arrival A | Start B | End C | Wait W | System T | Idle I |
|---|---|---|---|---|---|---|---|---|
| 1 | — | 4 | 0 | 0 | 4 | 0 | 4 | 0 |
| 2 | 3 | 5 | 3 | 4 | 9 | 1 | 6 | 0 |
| 3 | 2 | 3 | 5 | 9 | 12 | 4 | 7 | 0 |
| 4 | 5 | 2 | 10 | 12 | 14 | 2 | 4 | 0 |
| 5 | 1 | 6 | 11 | 14 | 20 | 3 | 9 | 0 |
| 6 | 4 | 3 | 15 | 20 | 23 | 5 | 8 | 0 |
| 7 | 6 | 4 | 21 | 23 | 27 | 2 | 6 | 0 |
| 8 | 2 | 3 | 23 | 27 | 30 | 4 | 7 | 0 |
| **Total** | | **30** | | | | **21** | **51** | **0** |

At t = 23, customer 6 completes and customer 7 begins service; customer 8 joins behind customer 7. FIFO order is preserved.

### (b) Performance measures

The observation interval is **[0, 30]**, from first arrival to last departure.

| Measure | Calculation | Answer |
|---|---|---|
| Mean queue wait | 21 / 8 | **2.625 minutes** |
| Probability an arriving customer waits | 7 / 8 | **0.875 = 87.5%** |
| Mean time in system | 51 / 8 | **6.375 minutes** |
| Server utilisation ρ | Busy time / elapsed time = 30 / 30 | **1.000 = 100%** |

These are finite-sample measures for the eight supplied customers, not steady-state estimates for an infinite queue.

### (c) Why queue length is time weighted

If Q(t) is the number waiting, excluding the customer in service, then:

**L̄q = (1/T) ∫₀ᵀ Q(t) dt = Σ Qⱼ(tⱼ₊₁ − tⱼ) / T.**

Event intervals have unequal durations. A queue of length 2 lasting ten minutes must receive ten times the weight of the same queue lasting one minute. Averaging values only at event epochs weights busy event periods too heavily and depends on which events the simulator records.

For this trace, the integrated queue area is 21 customer-minutes, so **L̄q = 21/30 = 0.7 customers**. Every customer's waiting interval contributes to this area, which independently checks ΣWᵢ = 21. The complete interval calculation is in `results/queue_area.csv`.

## Question 2 — LCG and statistical testing

### (a) Hull–Dobell theorem

For Xₙ₊₁ = (aXₙ + c) mod m, the parameters are a = 9, c = 5, m = 16. The three full-period conditions are:

1. **gcd(c, m) = 1:** gcd(5, 16) = 1.
2. **Every prime factor of m divides a − 1:** the only prime factor is 2, and 2 divides 8.
3. **If 4 divides m, then 4 divides a − 1:** 4 divides 16 and also divides 8.

All conditions hold, so the period is **16** for every seed, including X₀ = 3. The program confirms all 16 states are distinct before returning to seed 3.

### (b) First eight uniforms

Use Rₙ = Xₙ/16; X₀ is the seed and is not counted as the first output.

| n | Recurrence | Xₙ | Rₙ |
|---|---|---|---|
| 1 | (9 × 3 + 5) mod 16 | 0 | 0.0000 |
| 2 | (9 × 0 + 5) mod 16 | 5 | 0.3125 |
| 3 | (9 × 5 + 5) mod 16 | 2 | 0.1250 |
| 4 | (9 × 2 + 5) mod 16 | 7 | 0.4375 |
| 5 | (9 × 7 + 5) mod 16 | 4 | 0.2500 |
| 6 | (9 × 4 + 5) mod 16 | 9 | 0.5625 |
| 7 | (9 × 9 + 5) mod 16 | 6 | 0.3750 |
| 8 | (9 × 6 + 5) mod 16 | 11 | 0.6875 |

### (c) KS uniformity test

H₀: the marginal distribution is Uniform(0, 1). H₁: it is not Uniform(0, 1). Apply the supplied KS cutoff to the first five values, sorted as 0, 0.125, 0.25, 0.3125, 0.4375.

D⁺ = maxᵢ[i/N − R₍ᵢ₎], D⁻ = maxᵢ[R₍ᵢ₎ − (i−1)/N], and D = max(D⁺, D⁻).

| i | Sorted R₍ᵢ₎ | i/5 | (i−1)/5 | i/5 − R₍ᵢ₎ | R₍ᵢ₎ − (i−1)/5 |
|---|---|---|---|---|---|
| 1 | 0.0000 | 0.2000 | 0.0000 | 0.2000 | 0.0000 |
| 2 | 0.1250 | 0.4000 | 0.2000 | 0.2750 | −0.0750 |
| 3 | 0.2500 | 0.6000 | 0.4000 | 0.3500 | −0.1500 |
| 4 | 0.3125 | 0.8000 | 0.6000 | 0.4875 | −0.2875 |
| 5 | 0.4375 | 1.0000 | 0.8000 | 0.5625 | −0.3625 |

Thus **D⁺ = 0.5625, D⁻ = 0, D = 0.5625**. Since 0.5625 < 0.565, **fail to reject H₀ at α = 0.05**. This narrowly passes the specified test; it does not establish independence or suitability for simulation. The conventional KS null calibration assumes independent continuous-uniform observations; this tiny, deterministic LCG is being screened using the exercise's prescribed benchmark.

### (d) Why marginal uniformity is insufficient: RANDU

A histogram or one-dimensional KS test checks individual values, not the joint distribution of successive values. A sequence can have approximately uniform marginals while exhibiting strong serial dependence.

IBM's RANDU used Xₙ₊₁ = 65539Xₙ mod 2³¹. Since 65539 = 2¹⁶ + 3, its multiplier satisfies a² − 6a + 9 = 2³² ≡ 0 (mod 2³¹). Consequently,

**Xₙ₊₂ − 6Xₙ₊₁ + 9Xₙ ≡ 0 (mod 2³¹).**

Normalized consecutive triples therefore satisfy **Rₙ₊₂ − 6Rₙ₊₁ + 9Rₙ = an integer**. For the usual nonzero odd-seed sequence, this expression lies strictly between −6 and 10, giving at most 15 parallel planes in the unit cube. Three independently uniform coordinates should fill the cube. Such geometric structure can badly distort multidimensional integrals and simulated event combinations. The general lattice-plane defect is analyzed in [Marsaglia (1968), *Random Numbers Fall Mainly in the Planes*](https://doi.org/10.1073/pnas.61.1.25).

## Question 3 — Non-uniform random variates

### (a) Exponential inverse transform

For x ≥ 0, F(x) = 1 − e^(−λx). Setting U = F(x):

1 − U = e^(−λx) ⇒ ln(1−U) = −λx ⇒ **X = −ln(1−U)/λ**.

With λ = 0.2, X = −5 ln(1−U).

| Uniform | Calculation | Inter-arrival time (minutes) |
|---|---|---|
| 0.20 | −5 ln(0.80) | **1.1157** |
| 0.75 | −5 ln(0.25) | **6.9315** |
| 0.40 | −5 ln(0.60) | **2.5541** |

The alternative −5 ln(U) has the same distribution, but produces different values for a fixed supplied stream; this solution consistently uses F⁻¹(U).

### (b) Composition method

Use the first uniform to select the component and the second, independently, to sample within it:

- If U₄ < 0.65, choose standard and set S = 2 + 4U₅.
- Otherwise, choose complex and set S = −10 ln(1−U₅).

Because U₄ = 0.85 > 0.65, choose a complex ticket. With U₅ = 0.15,

**S = −10 ln(0.85) = 1.6252 minutes.**

### (c) Acceptance–rejection

For f(x) = 3x² and g(x) = 1 on [0, 1], the smallest bound is

**c = sup₀≤ₓ≤₁ f(x)/g(x) = 3.**

Repeat the following using two fresh independent uniforms:

```text
Draw U1, U2 independently from Uniform(0,1).
Set candidate X = U1.
Accept X if U2 <= f(X)/(c*g(X)) = X^2.
Otherwise discard both uniforms and repeat.
```

P(accept) = ∫₀¹ x² dx = 1/3. The number of proposals is geometric with mean 3. Each proposal uses two uniforms, so the expected number is **2 × 3 = 6 uniforms per accepted variate**. This count is for the specified rejection method; direct inversion X = U^(1/3) would use one uniform.

## Question 4 — Petri nets and cellular automata

### (a) Formal mutex Petri net

Model each process as either ready (outside its critical section) or critical. Let

**PN = (P, T, F, W, M₀)**, where:

- P = {Aᵣ, A𝚌, Bᵣ, B𝚌, m}; m represents the available mutex.
- T = {a_in, a_out, b_in, b_out}.
- F = {(Aᵣ,a_in), (m,a_in), (a_in,A𝚌), (A𝚌,a_out), (a_out,Aᵣ), (a_out,m), (Bᵣ,b_in), (m,b_in), (b_in,B𝚌), (B𝚌,b_out), (b_out,Bᵣ), (b_out,m)}.
- W(f) = 1 for every arc f ∈ F.
- M₀ = (1, 0, 1, 0, 1)ᵀ in the stated place order.

Equivalently, each transition consumes and produces:

| Transition | Consumes one token from | Produces one token in |
|---|---|---|
| a_in | Aᵣ and m | A𝚌 |
| a_out | A𝚌 | Aᵣ and m |
| b_in | Bᵣ and m | B𝚌 |
| b_out | B𝚌 | Bᵣ and m |

The incidence convention is **A = Post − Pre**, with places as rows and transitions as columns:

| Place | a_in | a_out | b_in | b_out |
|---|---|---|---|---|
| Aᵣ | −1 | 1 | 0 | 0 |
| A𝚌 | 1 | −1 | 0 | 0 |
| Bᵣ | 0 | 0 | −1 | 1 |
| B𝚌 | 0 | 0 | 1 | −1 |
| m | −1 | 1 | −1 | 1 |

Choose y = (0, 1, 0, 1, 1)ᵀ. Direct multiplication gives yᵀA = 0, so every reachable marking obeys

**M(A𝚌) + M(B𝚌) + M(m) = yᵀM₀ = 1.**

Markings are nonnegative integers; simultaneous critical-section occupancy would make the left side at least 2. This contradicts the invariant and proves mutual exclusion. Additional invariants M(Aᵣ)+M(A𝚌)=1 and M(Bᵣ)+M(B𝚌)=1 preserve each process's single token. Reachability enumeration in the script finds only the initial marking and the two markings with one process critical.

### (b) State-space explosion

If each of n processes has k local states, an explicit DFA for their interleavings can require up to kⁿ global states. A Petri net represents local states and resource constraints compositionally, often with O(nk) places and transitions for a fixed local structure, rather than listing every interleaving. Independent enabled transitions directly express concurrency.

This is a compactness advantage of the **model representation**. Petri nets do not eliminate state-space explosion: their reachable marking graph can still grow exponentially, and reachability analysis can remain expensive.

### (c) Rule 90

For cells i = 0,…,8, update sᵢ(t+1) = sᵢ₋₁(t) XOR sᵢ₊₁(t), with both neighbor indices taken modulo 9.

| Time | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| 2 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| 3 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |

Every new cell must depend exclusively on the old time slice. Updating in place would let later cells read some already-updated neighbors, changing the rule into an order-dependent asynchronous update. Read from `old`, write every result into `new`, then swap the arrays after the whole grid is complete.

## Question 5 — Experiment design, PERT, and variance reduction

### (a) Run length for precision

Using the requested normal approximation, the half-width is h = zs/√n. Require h ≤ ₹80:

**n ≥ (1.96 × 620 / 80)² = 230.7361.**

Round upward: **231 total independent runs**. If the 40 pilot runs are retained under the same experiment, **191 additional runs** are required. The pilot mean ₹3,450 locates the interval but does not enter this absolute half-width calculation. The achieved half-width is approximately ₹79.95 if s remains ₹620.

The square-root law is h ∝ 1/√n: halving the half-width needs four times as many runs, and reducing it by a factor of ten needs one hundred times as many. The estimate is a planning calculation because the final sample standard deviation may differ from the pilot value.

### (b) Terminating and steady-state simulations

A **terminating** simulation has a meaningful finite endpoint, such as a bank's business day. Its specified initial condition is part of the experiment. A **steady-state** simulation estimates long-run behavior of a continuing system; starting empty may bias early observations.

| Method | Procedure | Main trade-off |
|---|---|---|
| Replication–deletion | Run independent replications; discard a suitable warm-up from each; calculate one post-warm-up estimate per replication; form a CI from independent replication estimates. | Easy independence and parallel execution, but repeats warm-up cost in every replication. |
| Batch means | Make one long run; discard its initial warm-up; divide the rest into equal contiguous batches; form a CI using batch means. | Pays warm-up once, but batch lengths must be large enough that adjacent batch means are approximately independent. |

Both methods require checking that warm-up is adequate and the retained data represent stable behavior. Dividing biased output into batches alone does not remove initialization bias.

### (c) Merge-event bias and common random numbers

At a merge, all predecessor branches must finish, so the merge time is max(T₁,…,Tᵣ). In general,

**E[max(T₁,…,Tᵣ)] ≥ max(E[T₁],…,E[Tᵣ]).**

Classical PERT based on expected activity times and one nominal critical path can miss changes in which branch is critical and underestimate expected completion time. This is merge-event bias.

Monte Carlo samples the activity durations jointly, respecting any modeled correlations, and computes the actual network completion time and critical path in every replication. Averaging those completion times estimates E[max(…)] directly. It removes this particular max-of-means approximation, while still leaving sampling error and possible input-model error.

For two (s,S) policies, CRN uses matched exogenous randomness so policy differences are compared under comparable conditions. For D = C₁ − C₂,

**Var(D) = Var(C₁) + Var(C₂) − 2Cov(C₁,C₂).**

Positive covariance reduces the variance of the comparison. Merely using the same seed in one shared stream is insufficient: policies order at different times, so one may consume an extra lead-time draw and shift all subsequent demand draws.

Use dedicated streams for demand, lead times, and any other randomness, and synchronize draws to the same modeled exogenous event (for example demand on calendar day d). Define the lead-time coupling explicitly, such as matched order index or a common calendar-indexed supplier environment, and preserve each policy's correct marginal model. Draws for one event type must not advance another stream. Synchronization creates a meaningful pairing; variance reduction still depends on the resulting covariance being positive.

## Verification

The script checks queue-area conservation against customer waiting times, total busy-plus-idle time, the LCG's full cycle, the Petri-net invariant over all reachable markings, and that 231 is the smallest integer meeting the requested precision formula. All checks pass with the supplied data.
