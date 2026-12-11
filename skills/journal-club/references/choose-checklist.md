# Choosing the checklist

Decide from what the authors did, in this order.

| The authors… | Design | `--design` | Domains follow |
|---|---|---|---|
| assigned the intervention at random | randomised trial | `rct` | RoB 2, CASP RCT |
| followed exposed and unexposed people forward (or back through records) to an outcome | cohort | `cohort` | ROBINS-I, CASP cohort |
| started from people with and without the outcome and looked back at exposure | case-control | `case-control` | CASP case-control |
| measured exposure and outcome at one time | cross-sectional | `cross-sectional` | JBI analytical cross-sectional |
| compared a test against a reference standard | diagnostic accuracy | `diagnostic` | QUADAS-2 |
| searched and combined studies systematically | systematic review / meta-analysis | `systematic-review` | AMSTAR 2, CASP SR |
| interviewed or observed to understand experiences | qualitative | `qualitative` | CASP qualitative |

A before–after study without a control group, a case series or a single case report has no
comparison: present it as descriptive, appraise selection and measurement in the critique,
and rate certainty very low.

## Certainty (GRADE, in short)

Start high for randomised trials, systematic reviews of trials and diagnostic cross-sectional
accuracy studies; start low for observational studies. Move down for risk of bias,
inconsistency, indirectness, imprecision (a wide interval, few events) and publication bias.
Move an observational study up for a large effect, a dose–response gradient, or confounding
that would only shrink the effect. Write each move as a reason in `certainty.reasons`.

## Answers

- `yes`: the paper says it was done; quote the sentence.
- `no`: the paper says it was not done, or the design rules it out; quote it or explain.
- `unclear`: the paper does not say; write what is missing in `comment`.
- `na`: the question does not apply (blinding of a surgical procedure, for example); say why.
