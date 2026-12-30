# Quantitative Reconstruction of Formal Theories

**Revised edition · December 2026** &nbsp; / &nbsp; 13 preprints &nbsp; / &nbsp; 171 pages

How many different statements fit in a short sentence? If we forget which question a premise settled, can the pattern of agreements still reveal the original algebra? These papers study the information retained by a length bound, a probability law or an unlabelled relation.

[Revision notes](revised/README.md) · [Find an earlier paper](INDEX.md) · [Run the checks](revised/README.md#reproduction)

## Three starting points

**Counting statements.** In [R06b](revised/R06b-budgets.pdf), let $S(n,q)$ count first-order meanings expressible with at most $n$ symbols and $q$ quantifiers, with equality and a single binary relation. The paper proves the following uniform estimate for large budgets.

$$
\log(1+S(n,q))\asymp \min\{n,2^{q^2}\}.
$$

The onset of exponential growth is near $\sqrt{\log_2 n}$. Describing a typical class within the length budget takes linearly many quantifiers. [R06](revised/R06-growth.pdf) changes the equivalence relation to provable equivalence over a theory and studies signed quantifier runs.

**Forcing a unique geometry.** [R12](revised/R12-rigidity.pdf) starts with $m$ points in a specified family of Boolean disagreement spaces. How many points in total force a unique representation by weighted binary cuts? For $m=6$ the worst case is 77. For all $m\ge6$ it is $5\cdot 2^{m-2}-3$.

**Recovering an operation.** [R14](revised/R14-crossing.pdf) forgets an entire table except for which pairs of columns realize all four binary patterns. Under a separation axiom, the resulting graph defines the Boolean order and modal operator with three variable names. Naming the result of a binary meet or join takes four.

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

The 20 earlier papers remain at their original paths for citation and reproduction. Use the **R** versions above for current statements, proofs and qualifications. [Earlier editions and section map](INDEX.md)
