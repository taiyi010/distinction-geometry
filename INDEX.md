# Earlier editions and section map

[Current preprints](README.md) · [What changed](revised/README.md) · [Checks for the first four papers](verify.py) · [Checks for the next sixteen](verify_v2.py)

The twenty original PDFs and sources below remain available for reference. Each revised paper incorporates the indicated earlier material. Added arguments can cross the old section boundaries. Cite the revision and its theorem number when relying on a revised claim.

| Earlier PDF | Earlier source | Revised PDF | Location in revision |
| --- | --- | --- | --- |
| [01 · theory metric](01_theory_metric.pdf) | [TeX](01_theory_metric.tex) | [R01](revised/R01-theory-laws.pdf) | Sections 1–5 |
| [02 · boolean reconstruction](02_boolean_reconstruction.pdf) | [TeX](02_boolean_reconstruction.tex) | [R02](revised/R02-decision-metrics.pdf) | Throughout |
| [03 · clopen restrictions](03_clopen_restrictions.pdf) | [TeX](03_clopen_restrictions.tex) | [R03](revised/R03-restrictions.pdf) | Sections 1–7 |
| [04 · free product](04_free_product.pdf) | [TeX](04_free_product.tex) | [R04](revised/R04-translations.pdf) | Sections 1–4 |
| [05 · grammar](05_grammar.pdf) | [TeX](05_grammar.tex) | [R05](revised/R05-grammars.pdf) | Sections 1–5 |
| [05b · recoding](05b_recoding.pdf) | [TeX](05b_recoding.tex) | [R05](revised/R05-grammars.pdf) | Sections 6–10 |
| [05c · limits](05c_limits.pdf) | [TeX](05c_limits.tex) | [R01](revised/R01-theory-laws.pdf) | Sections 6–10 |
| [06 · growth](06_growth.pdf) | [TeX](06_growth.tex) | [R06](revised/R06-growth.pdf) | Throughout |
| [06b · quantifiers](06b_quantifiers.pdf) | [TeX](06b_quantifiers.tex) | [R06b](revised/R06b-budgets.pdf) | Throughout |
| [07 · geometry](07_geometry.pdf) | [TeX](07_geometry.tex) | [R07](revised/R07-betweenness.pdf) | Sections 1–5 |
| [07b · labels](07b_labels.pdf) | [TeX](07b_labels.tex) | [R07](revised/R07-betweenness.pdf) | Sections 6–10 |
| [07c · depth](07c_depth.pdf) | [TeX](07c_depth.tex) | [R07](revised/R07-betweenness.pdf) | Sections 11–14 |
| [08 · queries](08_queries.pdf) | [TeX](08_queries.tex) | [R03](revised/R03-restrictions.pdf) | Sections 8–12 |
| [09 · distortion](09_distortion.pdf) | [TeX](09_distortion.tex) | [R04](revised/R04-translations.pdf) | Sections 5–9 |
| [10 · rectangles](10_rectangles.pdf) | [TeX](10_rectangles.tex) | [R10](revised/R10-rectangles.pdf) | Throughout |
| [11 · languages](11_languages.pdf) | [TeX](11_languages.tex) | [R11](revised/R11-prefixing.pdf) | Sections 1–5 |
| [11b · cycles](11b_cycles.pdf) | [TeX](11b_cycles.tex) | [R11](revised/R11-prefixing.pdf) | Sections 6–11 |
| [12 · cuts](12_cuts.pdf) | [TeX](12_cuts.tex) | [R12](revised/R12-rigidity.pdf) | Throughout |
| [13 · sampling](13_sampling.pdf) | [TeX](13_sampling.tex) | [R13](revised/R13-sampling.pdf) | Throughout |
| [14 · crossing](14_crossing.pdf) | [TeX](14_crossing.tex) | [R14](revised/R14-crossing.pdf) | Throughout |

The earlier checksums cover the original research files and the current navigation documents. Only the README and INDEX entries changed in the two original manifests. For the exact earlier tree, select commit `9de4b947666fd5fa78e86ede9d18a310f35ca432` in the repository history.

## Checks and certificates

Use Python 3.10 or newer. From the repository root, run the revised driver to check both earlier collections and the added examples.

~~~sh
python3 -I -B revised/verify.py
~~~

For the first four papers, [check_boolean.py](check_boolean.py) tests decision geometry, [check_restrictions.py](check_restrictions.py) tests restriction examples and [check_free_product.py](check_free_product.py) and [forest.py](forest.py) check translation and support calculations. The runner supplies the forest budget.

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
