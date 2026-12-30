# Proof checks and reproducible examples

[All 13 papers](README.md#papers-by-subject) · [Theorem guide](revised/README.md) · [Compile the papers](revised/README.md#compiling-the-papers)

Use Python 3.10 or newer in the repository root. The following command checks the file digests and compares the output of all programs with the published records.

~~~sh
python3 -I -B revised/verify.py
~~~

The final line should read `All check records match.` The programs use the standard library. Leave assertions enabled. Text file checksums use LF line endings.

## Checks and certificates

The finite calculations for R07 and R12 support specific proof steps. R14 includes a replay of deductive certificates. The remaining examples illustrate constructions or test small instances. Passing these tests cannot establish the general theorems.

| Paper | Programs and data | What is checked |
| --- | --- | --- |
| [R02](revised/R02-decision-metrics.pdf) | [Boolean examples](check_boolean.py) · [Mixtures](revised/check_observations.py) | Decision geometry, obstructions to fixed mixtures and adaptive decoding. |
| [R03](revised/R03-restrictions.pdf) | [Restrictions](check_restrictions.py) · [Queries](check_queries.py) | Disjoint laws, query splits and a tail bound. |
| [R04](revised/R04-translations.pdf) | [Translations](check_free_product.py) · [Supports](forest.py) · [Distortion](check_distortion.py) · [Profiles](revised/check_frontiers.py) | Translation and support calculations, cyclic distortion and joint bounds. The driver passes 18 to the forest calculation. |
| [R05](revised/R05-grammars.pdf) | [Grammars](check_grammar.py) | Arithmetic bounds and finite examples. |
| [R06](revised/R06-growth.pdf) and [R06b](revised/R06b-budgets.pdf) | [Growth](check_growth.py) · [Ordered lists](revised/check_frontiers.py) | Small instances of the encodings and combinatorial estimates. |
| [R07](revised/R07-betweenness.pdf) | [Diagrams](check_geometry.py) · [Labels](check_labels.py) · [Quotients](revised/check_observations.py) | Exhaustive anchor tests, finite closure examples and marked quotients. |
| [R10](revised/R10-rectangles.pdf) | [Rectangles](check_rectangles.py) | Finite parity, type and balanced swap tests. |
| [R11](revised/R11-prefixing.pdf) | [Languages](check_languages.py) | Finite Boolean relation, slot and word tests. |
| [R12](revised/R12-rigidity.pdf) | [Cuts](check_cuts.py) · [Perturbations](revised/check_observations.py) | Finite graph calculations and three-point stability tests. |
| [R13](revised/R13-sampling.pdf) | [Sampling](check_sampling.py) · [Intervals](revised/check_observations.py) | Weighted examples, interval bounds and single-edge changes. |
| [R14](revised/R14-crossing.pdf) | [Replay](check_algebra.py) · [Certificates](algebra_certificates.zip) · [Operations](revised/check_observations.py) | Two replay algorithms, syntax checks, rejected mutations and finite meet and join examples. |

[R01](revised/R01-theory-laws.pdf) gives written proofs throughout. It has no separate numerical test.

### R14 proof replay

Keep the five [certificate data files](algebra_certificates.zip) in the ZIP archive. The two replay algorithms use [direct substitution](algebra_kernel.py) and [a separate logic verifier](algebra_logic.py), with [formula checks](algebra_syntax.py), the [graph specification](algebra_graph.py) and the [triple specification](algebra_triples.py). The lower bounds and the arithmetic application are written arguments. The custom verification software has not been formally verified.

### Reproduction records

| Group | Driver | Expected output | Checksums |
| --- | --- | --- | --- |
| Decision geometry, restrictions and translations | [Run](verify.py) | [Record](expected.txt) | [Files](SHA256SUMS) |
| Algebra, combinatorics and sampling | [Run](verify_v2.py) | [Record](expected-v2.txt) | [Files](SHA256SUMS-v2) |
| Full collection and additional examples | [Run](revised/verify.py) | [Additional output](revised/expected.txt) | [Papers and supporting files](revised/SHA256SUMS) |
