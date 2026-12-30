# Quantitative Reconstruction of Formal Theories

Research initiated by RAY  
Mathematical development and manuscript preparation by OpenAI's ChatGPT  
December 2026

[Second collection](INDEX.md) · [Run the second collection checks](verify_v2.py)

## First collection

How much mathematical structure can we recover by observing which questions a premise settles? The first three papers study this question through distances, Boolean algebras and probability laws. The fourth is a separate problem in group theory. It asks how close a probability can stay to all its translates.

These are independent research preprints. Each PDF and its matching LaTeX source contain the mathematical arguments, proofs, references and a disclosure of AI involvement. The manuscripts have not undergone external peer review. This collection is independent of OpenAI and carries no institutional endorsement.

## Papers and proofs

| Paper | PDF | Complete source |
| --- | --- | --- |
| 1. A density metric on first-order theories from shortest representatives | [8 pages](01_theory_metric.pdf) | [LaTeX](01_theory_metric.tex) |
| 2. Reconstructing Boolean algebras from collinear triples in completions of decision metrics | [10 pages](02_boolean_reconstruction.pdf) | [LaTeX](02_boolean_reconstruction.tex) |
| 3. Sharp detection of total variation oscillation by clopen restrictions | [7 pages](03_clopen_restrictions.pdf) | [LaTeX](03_clopen_restrictions.tex) |
| 4. Sharp total variation bounds for almost invariant probabilities on C₂ ∗ H | [6 pages](04_free_product.pdf) | [LaTeX](04_free_product.tex) |

### 1. How far apart are two theories?

[Section 2](01_theory_metric.tex#L96) uses the shortest sentence distinguishing two theories to bound their distance from below. [Section 3](01_theory_metric.tex#L198) proves infinite Hausdorff dimension for the space of complete extensions of a consistent computably axiomatizable extension of ZF in this metric. [Sections 4–5](01_theory_metric.tex#L320) give a criterion for total variation convergence. Whether the ZFC decision rate converges under this sampling rule remains open here.

### 2. Can a ternary relation recover the algebra?

For a countable atomless Boolean algebra with positive mass on every element, the mixed completion records enough information in its unordered collinear triples to recover the original algebra. [Sections 2–4](02_boolean_reconstruction.tex#L72) give the reconstruction, including which one-sided case uses ordered betweenness. [Sections 5–7](02_boolean_reconstruction.tex#L209) address weights, uniqueness of cuts and finite tests. The finite questions depend on the support.

### 3. When do local observations detect global changes?

[Sections 1–4](03_clopen_restrictions.tex#L50) characterize the families of clopens that detect convergence. They must cover the space, and for each finite clopen partition some one member must meet every cell. In the [three-region example](03_clopen_restrictions.tex#L369), the detection constant at half escape rises from 2/5 to 7/16 if all pointwise subsequential limits lose the same mass. [Section 7](03_clopen_restrictions.tex#L442) interprets restriction as adding axioms.

### 4. How much overlap survives translation?

For finite H of order m ≥ 3, [Sections 1–3](04_free_product.tex#L40) compute the optimal overlap on every word ball when all nonidentity elements of each factor have length one. For C₂ ∗ C₃ the unrestricted one-step total variation infimum is 1/7 and is unattained. [Section 4](04_free_product.tex#L279) gives an exact one-step formula for support budgets N ≥ ⌈3m/2⌉.

## Reproduce the finite checks

Download the complete directory. Run the following command in it with Python 3.9 or later. Only the standard library is used. The checks run offline.

```sh
python3 verify.py
```

The runner first compares the distributed files with [SHA256SUMS](SHA256SUMS). It runs each program with assertions enabled and compares the combined output with [expected.txt](expected.txt). A successful run ends with `All four finite checks match the release record.` The checks detect changes in the tested arithmetic and examples. The general theorems require the proofs in the papers.

| Program | Scope of the recorded run |
| --- | --- |
| [check_boolean.py](check_boolean.py) | Papers 1–2. Finite identities on 2–5 atoms, 4,080 ordered row pairs, polarization and inversion tests, and 127 triangular questionnaires. |
| [check_restrictions.py](check_restrictions.py) | Paper 3. A rational grid of 60,750 overlap cases, the three-region constants and 510 parity projection masks. |
| [check_free_product.py](check_free_product.py) | Paper 4. Checks 55,296 endpoint cases for K = 2,…,25 and radii 1,…,48, plus 32,284 support cases for m = 3,…,75 and ⌈3m/2⌉ ≤ N ≤ 500. |
| [forest.py](forest.py) | Paper 4. Run with argument `18` for C₂ ∗ C₃. At N = 18 the enumeration has 45,906 forest signatures. Arbitrary weights on at most N points and uniform weights on exactly N points are reported separately. The uniform column is supplementary. |

The finite programs do not decide provability, test atomlessness or certify limiting arguments. No proof assistant is required or claimed.

## Build the PDFs

Use a TeX distribution with pdfLaTeX, the AMS packages, geometry, hyperref, booktabs and microtype. The bibliography is included in each source. Run the following in a separate build directory to keep the distributed copies intact.

```sh
mkdir -p build
cp *.tex build/
cd build
for paper in *.tex
do
  for pass in 1 2 3
  do
    pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode "$paper" || exit 1
  done
done
```

Pagination and PDF checksums may vary across TeX distributions.
