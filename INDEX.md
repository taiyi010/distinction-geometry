# Quantitative Reconstruction of Formal Theories

## Second collection

Research initiated by RAY  
Mathematical development and manuscript preparation by OpenAI's ChatGPT  
December 2026

These independent research preprints have not been externally peer reviewed. The papers state their assumptions individually. In particular, the decision-rate examples with abbreviations leave convergence in the original fixed grammar open. None of the papers is an official publication of OpenAI.

[First collection](README.md) · [Verification record](expected-v2.txt) · [Checksums](SHA256SUMS-v2)

## Reading guide

For the effect of the language on the probability of deciding a sentence, start with 05b. The different counting problems in 06 and 06b have different equivalence relations. For reconstruction from sparse relational data, start with 10. Paper 14 changes the generating relation to include a modal operator. A bare Boolean decision table carries no such extra operation.

| Paper | Proof and source | Main question |
| --- | --- | --- |
| [05 · Realizing laws of shortest sentences simultaneously over extensions of set theory](05_grammar.pdf) | [LaTeX](05_grammar.tex) · 10 pp. | A linear-expansion grammar realizes prescribed laws. Includes sharp restriction examples and index sets. |
| [05b · Equal counts and unequal decision rates for shortest first-order sentences](05b_recoding.pdf) | [LaTeX](05b_recoding.tex) · 8 pp. | Matching counts at every budget coexist with widely separated limiting ZFC decision probabilities under different grammars. |
| [05c · How much information do samples of shortest sentences contain?](05c_limits.pdf) | [LaTeX](05c_limits.tex) · 8 pp. | Consequences of total variation convergence for oracle queries and approximation, plus finite-sample rank bounds. |
| [06 · Exponential growth gaps for quantifier fragments over set theory](06_growth.pdf) | [LaTeX](06_growth.tex) · 12 pp. | Growth of shortest representatives modulo a theory, including bounded alternation fragments. |
| [06b · Quantifier budgets and the growth of first-order equivalence classes](06b_quantifiers.pdf) | [LaTeX](06b_quantifiers.tex) · 6 pp. | A threshold for counting sentences modulo pure logic with a restricted number of quantifiers. |
| [07 · Boolean betweenness from perturbed parity observations](07_geometry.pdf) | [LaTeX](07_geometry.tex) · 7 pp. | Variable bounds from parity on unordered samples. Two finite tests form part of the proof. |
| [07b · How much can disjoint equality hide about a join homomorphism?](07b_labels.pdf) | [LaTeX](07b_labels.tex) · 6 pp. | Counts extensions of disjoint equality observations with the underlying Boolean algebra supplied. |
| [07c · Quantifier rank for global overlap from local Boolean comparisons](07c_depth.pdf) | [LaTeX](07c_depth.tex) · 4 pp. | Relates the rank needed for comparing arbitrary pairs to graph diameter, given local comparisons. |
| [08 · Total variation under restrictions and batched queries on sentences](08_queries.pdf) | [LaTeX](08_queries.tex) · 7 pp. | A measure controlling loss under simultaneous erasures and matching round exponents. The counting lower example uses abbreviations. |
| [09 · Periodic distortion profiles for Boolean actions of a free product](09_distortion.pdf) | [LaTeX](09_distortion.tex) · 5 pp. | Optimal multiplicative bounds on word balls and cyclic factors for a fixed action. |
| [10 · Recovering a Boolean algebra from unlabelled rectangle parities](10_rectangles.pdf) | [LaTeX](10_rectangles.tex) · 6 pp. | A first-order inverse and an infinitary threshold for independent asymmetric noise on four-sets. |
| [11 · Arithmetic and presentation degrees of computable languages under prefixing](11_languages.pdf) | [LaTeX](11_languages.tex) · 9 pp. | Classifies the oracle strength of presentations with named Boolean relations and prefix maps. |
| [11b · Negative cycles in a two-block fragment of a Boolean algebra with prefix maps](11b_cycles.pdf) | [LaTeX](11b_cycles.tex) · 6 pp. | A negative directed cycle separates two levels of a two-block fragment for a constructed algebra. |
| [12 · Sharp bounds for rigid extensions inside Boolean disagreement spaces](12_cuts.pdf) | [LaTeX](12_cuts.tex) · 14 pp. | Size of an enlargement forcing uniqueness of cut weights on the original set or on the whole enlargement. |
| [13 · Identifying countable graphs by finite sampling laws on a prescribed mass list](13_sampling.pdf) | [LaTeX](13_sampling.tex) · 13 pp. | Existence of identifying assignments for given masses using exact probabilities, distinguishing samples with and without equality reports. |
| [14 · Three variables for reconstructing a modal algebra from its crossing graph](14_crossing.pdf) | [LaTeX](14_crossing.tex) · 6 pp. | An inverse on the original vertices, two ternary variants and a conditional application to provability. Uses a computer-assisted proof. |

## Reproduce the results

Download the complete directory and use Python 3.10 or later. Run the following command from the directory containing the papers.

~~~sh
python3 -I -B verify_v2.py
~~~

The runner checks file hashes, then runs each check with isolated standard-library Python. It compares deterministic output with the recorded results. It requires no network access. The original four papers retain their own [runner](verify.py).

| Papers | Computational material | Role |
| --- | --- | --- |
| 05–05c | [Grammar checks](check_grammar.py) | Arithmetic bounds and finite examples. The computations do not decide convergence. |
| 06–06b | [Growth checks](check_growth.py) | Small instances of the encodings and combinatorial estimates. |
| 07 | [Anchor tests](check_geometry.py) | Exhaustive tests used in the proof. |
| 07b | [Label checks](check_labels.py) | Finite closure examples. |
| 08 | [Query checks](check_queries.py) | Disjoint laws, query splits and a tail bound. |
| 09 | [Distortion checks](check_distortion.py) | Cyclic profiles in integral logarithmic coordinates. |
| 10 | [Rectangle checks](check_rectangles.py) | Finite parity, type and balanced swap tests. |
| 11–11b | [Language checks](check_languages.py) | Finite Boolean relation, slot and word tests. |
| 12 | [Cut checks](check_cuts.py) | Finite cut configurations. |
| 13 | [Sampling checks](check_sampling.py) | Finite weighted examples. |
| 14 | [Proof replay](check_algebra.py) · [Five JSON files](algebra_certificates.zip) | Two replay algorithms for the algebraic deductions, syntax checks and rejected mutations. |

Paper 07c has a written proof. For 14 the archive is read directly. Its contents are data. The checker uses [direct substitution](algebra_kernel.py), [a separate logic verifier](algebra_logic.py), [formula checks](algebra_syntax.py), [the graph specification](algebra_graph.py) and [the triple specification](algebra_triples.py). The arithmetic application and the two-variable obstruction are written arguments. The checkers are custom software and have not been formally verified. Finite examples elsewhere are regression tests, with no inference from finite size to the unrestricted theorems.

The TeX sources compile individually with pdfLaTeX. Repeat compilation to resolve internal references. The checksums refer to the distributed files, since PDF builds can depend on fonts and TeX versions.
