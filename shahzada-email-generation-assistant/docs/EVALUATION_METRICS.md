# Custom Evaluation Metrics

The project implements exactly three custom metrics.

## Metric 1: Fact Recall Score

**Definition:** Measures how many required user facts appear in the generated email.

**Logic:** Each key-fact bullet is converted into meaningful keywords. A fact is counted as included when at least 55% of those keywords appear in the email. The score is normalised from 0.0 to 1.0.

## Metric 2: Tone Accuracy Score

**Definition:** Measures whether the generated email matches the requested tone.

**Logic:** A judge model scores tone fit from 0 to 10. The score is normalised from 0.0 to 1.0. If the judge call is unavailable during setup, a transparent heuristic fallback is used so the app remains usable.

## Metric 3: Professional Quality and Format Score

**Definition:** Measures grammar, clarity, conciseness, professional polish, and email-format adherence.

**Logic:** A judge model reviews writing quality. Automated checks verify subject line, greeting, body length, sign-off, and absence of internal notes. The final metric combines quality and format.

## Evaluation Output

The evaluation runner processes 10 scenarios through two strategies:

- Strategy A: Advanced prompt engineering
- Strategy B: Basic baseline prompt

It writes CSV, JSON, Markdown, HTML, TXT, and PDF report files into `outputs/`.
