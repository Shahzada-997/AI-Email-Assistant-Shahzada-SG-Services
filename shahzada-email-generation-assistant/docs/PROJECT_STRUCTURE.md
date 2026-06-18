# Project Structure

```text
app/                    Frontend Streamlit interface
core/                   Backend logic: prompts, LLM client, metrics, scenarios
scripts/                Internal Python scripts for setup, self-check, and report generation
docs/                   Documentation required for assessment and submission
outputs/                Generated evaluation files and final report
run/START_APP.bat       One-click app launcher
test/RUN_EVALUATION.bat One-click evaluation/report launcher
setup/API_KEY_SETUP.bat One-time local API key setup
```

The root folder is kept minimal so a reviewer can quickly find the app launcher, evaluation launcher, source code, docs, and final outputs.
