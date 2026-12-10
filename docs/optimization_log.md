# Algorithmic Optimization Log — U2 Core Engine

## 1. Objective
Compare two pairwise Jaccard similarity computation strategies required by Section 4.4 of the project specification:
- **Method A (Naive Brute-Force):** Evaluates all $\binom{N}{2} = \frac{N(N-1)}{2}$ academician pairs.
- **Method B (Inverted Index):** Maps each research field to its active academicians (`field -> list[academician]`) and evaluates only pairs sharing at least one common field.

## 2. Optimization Iterations (`src/algorithms.py`)

### Iteration 1 (`v1` — String-Keyed Tuple Accumulation)
- **Implementation:** Built `dict[str, list[Academician]]` and accumulated shared counts in `dict[tuple[str, str], int]`.
- **Bottleneck:** Inside the inner $O(|A_f|^2)$ posting-list loop, every co-occurrence executed string comparisons (`acad_a.acad_id < acad_b.acad_id`), allocated new string tuples, and hashed variable-length string keys.
- **Observed Speedup:** `1.15x – 1.31x` over naive on dense synthetic workloads.

### Iteration 2 (`v2` — Pre-Sorted Integer Index Mapping)
- **Optimization:**
  1. Sort the `Academician` list once by `acad_id` in $O(N \log N)$ before indexing.
  2. Map each research field to contiguous integer indices (`dict[str, list[int]]`) and store field cardinalities in a flat `list[int]`.
  3. Because posting lists are strictly ascending, `itertools.combinations(indices, 2)` yields canonical `(i, j)` pairs (`i < j`) directly without string comparisons or string tuple allocations in the hot loop.
  4. Resolve `ordered[i].acad_id` and `ordered[j].acad_id` only once per unique intersecting pair during final Jaccard division.
- **Complexity Analysis:**
  - **Naive Brute-Force:** Time $O(N^2 \cdot \bar{F})$, Space $O(N \cdot \bar{F} + |E_{sim}|)$.
  - **Inverted Index (v2):** Time $O(N \log N + \sum_{f \in F} |A_f|^2)$, Space $O(\sum_{f \in F} |A_f| + |E_{sim}|)$, where $|A_f| \ll N$ in sparse academic networks.
- **Observed Speedup:** **`6.14x – 6.81x`** on sparse synthetic networks ($N = 100 \dots 2000$, 250 research topics).

## 3. Automated Run History
Detailed timestamped measurements are automatically appended to `docs/benchmark_results.md` whenever `python -m tests.benchmark` is executed.