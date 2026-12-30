# Distinction Geometry

*Quantitative Reconstruction of Formal Theories (QRFT)*

**Revised edition · December 2026** &nbsp; / &nbsp; 13 preprints &nbsp; / &nbsp; 171 pages

How many distinct claims can short sentences express? Can we recover a logical operation after erasing the table that defined it? These papers study how much information survives when we keep only lengths, probabilities or relations.

[All 13 papers](#papers-by-subject) · [Theorem guide](revised/README.md) · [Proof checks](INDEX.md) · [Run the checks](revised/README.md#reproduction)

## Three starting points

**What can one more quantifier buy?** [R06b](revised/R06b-budgets.pdf) counts first-order sentences up to logical equivalence, using equality and one binary relation. Let $S(n,q)$ count the classes expressible with at most $n$ symbols and at most $q$ quantifier occurrences. For each fixed index encoding in the paper, Theorem 1.1 gives a uniform estimate for large $n$ and $q$.

$$
\log(1+S(n,q))\asymp \min(n,2^{q^2}).
$$

For example, take $n=2^{t^2}$ as the integer $t$ grows. With $t-1$ quantifiers the number of classes grows subexponentially in $n$. With $t$ it grows exponentially. [R06](revised/R06-growth.pdf) studies what happens when equivalence is measured by provability over a theory.

**When do distances determine a unique geometry?** In [R12](revised/R12-rigidity.pdf), each distance is the sum of the weights of binary cuts that separate two points. Different weights can give the same distances. Start with six points in one of the Boolean disagreement spaces studied there. In the worst case it takes 77 points in total to force unique weights on the enlarged set. For $m\ge 6$ starting points the sharp bound is $5\cdot 2^{m-2}-3$.

**Can we recover an operation after erasing its table?** Keep only the pairs of columns in a binary table that exhibit all four patterns, 00, 01, 10 and 11. Flipping an entire column leaves that information unchanged. Yet for the modal tables in [R14](revised/R14-crossing.pdf), under a separation axiom, three variable names suffice to define the Boolean order and modal operation on the observed vertices. Defining the graph of binary meet or join takes exactly four.

## Papers by subject

### Logic, syntax and computability

| Preprint | Length | Source |
| --- | ---: | --- |
| [R06b · Quantifier budgets and the growth of first-order equivalence classes](revised/R06b-budgets.pdf) | 9 pp. | [TeX](revised/R06b-budgets.tex) |
| [R06 · Exponential growth gaps for quantifier fragments over set theory](revised/R06-growth.pdf) | 15 pp. | [TeX](revised/R06-growth.tex) |
| [R01 · Distances and information in laws of shortest sentences](revised/R01-theory-laws.pdf) | 15 pp. | [TeX](revised/R01-theory-laws.tex) |
| [R05 · Realization and recoding of shortest-sentence laws](revised/R05-grammars.pdf) | 17 pp. | [TeX](revised/R05-grammars.tex) |
| [R11 · Presentations and quantifier fragments for languages and Boolean algebras with prefix maps](revised/R11-prefixing.pdf) | 14 pp. | [TeX](revised/R11-prefixing.tex) |

### Geometry and reconstruction

| Preprint | Length | Source |
| --- | ---: | --- |
| [R12 · Sharp bounds for rigid extensions inside Boolean disagreement spaces](revised/R12-rigidity.pdf) | 15 pp. | [TeX](revised/R12-rigidity.tex) |
| [R14 · Reconstructing modal algebras from crossing graphs with few variables](revised/R14-crossing.pdf) | 12 pp. | [TeX](revised/R14-crossing.tex) |
| [R02 · Reconstructing Boolean algebras from decision metrics](revised/R02-decision-metrics.pdf) | 11 pp. | [TeX](revised/R02-decision-metrics.tex) |
| [R07 · Boolean betweenness, disjoint labels and local comparisons](revised/R07-betweenness.pdf) | 16 pp. | [TeX](revised/R07-betweenness.tex) |
| [R10 · Recovering a Boolean algebra from unlabelled rectangle parities](revised/R10-rectangles.pdf) | 7 pp. | [TeX](revised/R10-rectangles.tex) |

### Probability, sampling and group actions

| Preprint | Length | Source |
| --- | ---: | --- |
| [R03 · Total variation under restrictions and batched queries](revised/R03-restrictions.pdf) | 14 pp. | [TeX](revised/R03-restrictions.tex) |
| [R13 · Identifying countable graphs by finite sampling laws on a prescribed mass list](revised/R13-sampling.pdf) | 13 pp. | [TeX](revised/R13-sampling.tex) |
| [R04 · Variation and distortion for translations of C₂ ∗ H](revised/R04-translations.pdf) | 13 pp. | [TeX](revised/R04-translations.tex) |

## How to read the results

The ordinary fixed-syntax ZFC decision-rate limit remains open here. The grammar constructions allow explicit changes to the cost of a sentence. The graph-sampling results use exact probabilities on a prescribed mass list. The arithmetic applications of R14 require the stated external soundness and reflection assumptions.

Research initiated by **RAY**. Mathematical development and manuscript preparation by **OpenAI's ChatGPT**. These independent preprints have not undergone external peer review. They carry no institutional endorsement.

For a precise citation, include the paper identifier and theorem number. The [theorem guide](revised/README.md) gives the assumptions and scope of selected results. The [reproduction guide](INDEX.md) identifies the programs used in the proofs.
