# agency-score

Measure whether an AI learning tool builds student agency, or just dependence.

`agency-score` turns a simple event log from your prototype into five scores from 0 to 100, one per research-based question, plus their average. It was made for the Applied AI in Education Hackathon (December 2026) so teams can compare a plain AI chat with their own design using the same model.

## The five questions

| # | Question | Score | How it's computed | Based on |
|---|---|---|---|---|
| 1 | Does the student think before the AI answers? | **Think-first rate** | answered before seeing the AI ÷ questions | Cognitive forcing (Buçinca, Malaya & Gajos, 2021) |
| 2 | Does the student trust the AI only when it's right? | **Reliance score** | average of (AI errors corrected ÷ AI errors shown) and (correct AI answers accepted ÷ correct answers shown) | Appropriate reliance (Lee & See, 2004); simplified from RSR and RAIR (Schemmer et al., 2023) |
| 3 | Does the student ask for help wisely? | **Smart help-seeking** | hints asked after an own attempt ÷ all hints | Help-seeking and self-regulated learning (Aleven et al., 2003; Zimmerman, 2002) |
| 4 | Is the effort productive, not wasted? | **Clarity score** | 100 − 10 × mean of the extraneous-load items of the 10-item cognitive load scale (0–10 each) | Cognitive load (Leppink et al., 2013; Sweller et al., 2019) |
| 5 | Can the student still do it without the AI? | **Retention score** | % correct on a final test with the AI switched off (compared with a starting test) | Bastani et al., 2025 |

**Agency score** = the average of the scores you collected.

> Each part follows a published concept or measure. The average itself is a simple way to compare two designs, **not a validated index**. If the retention score drops from the starting test, the report flags it, whatever the total says.

## Install

```bash
pip install git+https://github.com/ebaenamar/agency-score
```

Or copy the `agency_score/` folder into your project. It has no dependencies beyond Python 3.9+.

## 1. Log events from your app

One row per event, three columns: `student_id,event,value`.

| event | when to log it | value |
|---|---|---|
| `question` | a question or task is shown | |
| `answered_before_ai` | the student answered before seeing the AI's answer | |
| `ai_error_shown` | you showed an AI answer with a known (planted) error | |
| `ai_error_corrected` | the student corrected it | |
| `ai_correct_shown` | the AI showed a correct answer | |
| `ai_correct_accepted` | the student accepted it | |
| `hint` | the student asked for a hint | |
| `hint_after_attempt` | that hint came after the student had tried something | |
| `cognitive_load` | after the task, the 10-item questionnaire | ten ratings 0–10 separated by `;` |
| `pretest` | short test at the start, AI off | `correct/items`, e.g. `2/5` |
| `posttest` | similar test at the end, AI off | `correct/items` |

You don't need all of them: scores without data are left out of the average.

## 2. Compute the scores

```bash
agency-score examples/example_events.csv
```

```
student      think  relia  help   clar   reten  AGENCY  flag
design_A      80.0   68.8   60.0   70.0   80.0   71.8
plain_chat    20.0   50.0   12.5   80.0   40.0   40.5   retention drop
GROUP (n=2)   50.0   59.4   36.2   75.0   60.0   56.1
```

The example data is made up, to show the format.

Or in Python:

```python
from agency_score import StudentCounts, score_student

report = score_student(StudentCounts(
    student_id="s1", questions=10, answered_before_ai=8,
    ai_errors_shown=4, ai_errors_corrected=2, ai_correct_shown=16, ai_correct_accepted=14,
    hints_total=5, hints_after_attempt=3,
    cl_responses=[6, 5, 6, 3, 3, 3, 7, 7, 6, 7],
    pretest_correct=2, pretest_items=5, posttest_correct=4, posttest_items=5,
))
print(report.agency_score)  # 71.75
```

`--json` prints the full report for each student and the group.

## Notes

- **Cognitive load items.** By default the extraneous-load items are positions 4, 5 and 6 of the 10-item scale. Check this against the version of the questionnaire you use, and pass `extraneous_items=` to `clarity_score` if it differs.
- **Planted errors.** Tell participants beforehand that the AI can make mistakes, and debrief them afterwards.
- **Small samples.** With a handful of users per design, results are a pilot, not proof.

## References

- Aleven, V., Stahl, E., Schworm, S., Fischer, F., & Wallace, R. (2003). Help seeking and help design in interactive learning environments. *Review of Educational Research*.
- Bandura, A. (2001). Social cognitive theory: An agentic perspective. *Annual Review of Psychology*.
- Bastani, H., et al. (2025). Generative AI without guardrails can harm learning. *PNAS*.
- Buçinca, Z., Malaya, M. B., & Gajos, K. Z. (2021). To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. *Proc. ACM HCI (CSCW)*.
- Lee, J. D., & See, K. A. (2004). Trust in automation: Designing for appropriate reliance. *Human Factors*.
- Leppink, J., Paas, F., Van der Vleuten, C., Van Gog, T., & Van Merriënboer, J. (2013). Development of an instrument for measuring different types of cognitive load. *Behavior Research Methods*.
- Schemmer, M., et al. (2023). Appropriate reliance on AI advice: Conceptualization and the effect of explanations. *IUI*.
- Sweller, J., van Merriënboer, J., & Paas, F. (2019). Cognitive architecture and instructional design: 20 years later. *Educational Psychology Review*.
- Zimmerman, B. J. (2002). Becoming a self-regulated learner: An overview. *Theory Into Practice*.

## License

MIT. Made by Eduardo Baena, Northeastern University, PHI Lab.
