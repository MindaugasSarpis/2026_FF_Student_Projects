# Wordle Lab — Project Report

## Purpose

Wordle Lab is an interactive analytics project for comparing Wordle guessing strategies. It presents strategy outcomes, opening-word rankings, answer-letter patterns, and a word rater in a browser-based app.

## Data and method

The analysis uses 10,657 valid guesses and 2,315 possible answers from the supplied five-letter word lists, sourced from the [Wordle Valid Words Kaggle dataset](https://www.kaggle.com/datasets/bcruise/wordle-valid-words/code). Opening guesses are ranked by the average number of distinct guessed letters found in an answer. Four deterministic strategies are simulated against every answer, using duplicate-aware green/yellow/gray feedback and a six-guess limit: OATER with letter-frequency follow-ups, candidate-only frequency, CRANE with letter-frequency follow-ups, and OATER with expected-remaining-candidates selection.

## Key results

| Strategy | Solve rate | Average guesses per answer |
|---|---:|---:|
| OATER + letter frequency | 98.75% (2,286 / 2,315) | 3.81 |
| Candidate-only frequency (ALERT opener) | 99.05% (2,293 / 2,315) | 3.67 |
| CRANE + letter frequency | 99.22% (2,297 / 2,315) | 3.71 |
| OATER + expected remaining | 100.00% (2,315 / 2,315) | 3.52 |

OATER, ORATE, and ROATE tie at 1.7892 average distinct letters found per answer and 91.58% answer coverage. Their positional matches differ, illustrating that letter-set scores do not capture all useful opening information.

## Interpretation and limitations

In this simulation, choosing guesses to minimize expected remaining candidates outperforms the other tested policies. This is a comparison of these specific deterministic heuristics—not proof of a globally optimal strategy. Results depend on the supplied answer list, six-guess limit, guess pool, and tie-breaking rules. The opener rating is a relative letter-coverage score, not a probability of winning; a complete assessment would also consider positional feedback and adaptive follow-up performance.

## Reproduce

Install dependencies with `python -m pip install -r requirements.txt`, then follow the four regeneration commands in the [project README](../README.md). Open the generated app at [`results/index.html`](./index.html).
