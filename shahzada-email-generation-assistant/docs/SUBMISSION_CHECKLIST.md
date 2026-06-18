# Submission Checklist

## Before testing

- [ ] App opens with `run/START_APP.bat`.
- [ ] API key can be pasted in the sidebar.
- [ ] API key can be saved locally through the app or `setup/API_KEY_SETUP.bat`.
- [ ] `.env` is created locally only and is not uploaded.

## App requirement

- [ ] App accepts Intent, Key Facts, and Tone.
- [ ] App generates a ready-to-send professional email.
- [ ] Output includes a subject, greeting, body, and sign-off.
- [ ] Key facts are preserved in the generated email.

## Advanced prompt requirement

- [ ] Advanced prompt method is documented in `docs/PROMPT_ENGINEERING.md`.
- [ ] Final report includes the prompt template.
- [ ] The method declares Role-Playing, Few-Shot Examples, and Private Structured Planning.

## Evaluation requirement

- [ ] `test/RUN_EVALUATION.bat` runs successfully.
- [ ] 10 scenarios are present in `core/scenarios.py`.
- [ ] Each scenario has a human reference email.
- [ ] Exactly 3 custom metrics are implemented in `core/evaluator.py`.
- [ ] `outputs/evaluation_results.csv` is created.
- [ ] `outputs/evaluation_results.json` is created.
- [ ] `outputs/final_report.pdf` is created.

## Model/strategy comparison requirement

- [ ] Strategy A and Strategy B use the same 10 scenarios.
- [ ] Strategy A and Strategy B use the same 3 metrics.
- [ ] Comparative analysis states the winner.
- [ ] Comparative analysis explains the biggest failure mode of the lower-performing strategy.
- [ ] Comparative analysis recommends a production strategy using metric data.

## GitHub requirement

- [ ] README includes setup and execution instructions.
- [ ] `.gitignore` excludes `.env`, `.venv`, and cache files.
- [ ] Code, scenarios, metrics, and report outputs are uploaded.
- [ ] No API key appears in the repository, report, screenshot, or README.
