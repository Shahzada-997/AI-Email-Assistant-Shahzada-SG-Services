# Shahzada Email Generation Assistant

A professional email generation assistant for the AI Engineer assessment. The app takes three inputs: **Intent**, **Key Facts**, and **Tone**, then generates a copy-ready professional email. It also includes a 10-scenario evaluation system, three custom quality metrics, and a strategy-comparison report.

## Fast start

1. Extract the zip.
2. Double-click `run/START_APP.bat`.
3. In the sidebar: choose provider, choose model, paste only that provider API key.
4. Generate an email.

## API key setup

You do not need to type model names manually. The app already contains dropdowns for common providers and models.

For normal app testing, paste the key in the sidebar.

For evaluation/report generation, click **Save selected provider, model, and key for evaluation** inside the app. You can also run this setup file before evaluation:

```text
setup/API_KEY_SETUP.bat
```

This creates a local `.env` file. Do **not** upload `.env` to GitHub.

Provider/key matching examples:

| Provider selected | Correct key goes into | Example model |
|---|---|---|
| Cohere | `COHERE_API_KEY` | `command-r7b-12-2024` |
| Groq | `GROQ_API_KEY` | `llama-3.1-8b-instant` |
| OpenRouter | `OPENROUTER_API_KEY` | `openrouter/free` |
| Google AI Studio | `GOOGLE_API_KEY` | `gemini-2.5-flash-lite` |
| OpenAI | `OPENAI_API_KEY` | `gpt-4.1-mini` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-5-haiku-latest` |

The app no longer uses one generic key for every provider. This prevents the common 401 error where a Google key is accidentally sent to Cohere/Groq/OpenRouter.

## Run evaluation and final report

After saving a key locally, run:

```text
test/RUN_EVALUATION.bat
```

The evaluation runs the 10 built-in scenarios with the same three metrics and produces:

```text
outputs/evaluation_results.csv
outputs/evaluation_results.json
outputs/analysis_report.txt
outputs/final_report.md
outputs/report.html
outputs/final_report.pdf
```

## Assessment mapping

- Three user inputs: Intent, Key Facts, Tone
- Advanced prompting: Role-based writing, few-shot style guidance, private structured planning
- Test data: 10 scenarios with human reference emails
- Metrics: Fact Recall, Tone Accuracy, Professional Quality and Format
- Comparison: Advanced Professional strategy vs Basic Baseline strategy
- Deliverables: GitHub repository plus final PDF/Google Doc report

## Project structure

```text
app/                  Streamlit frontend
core/                 Email generation, provider client, scenarios, metrics
scripts/              Evaluation runner and local API setup
docs/                 Prompt, metrics, security, and submission notes
outputs/              Generated CSV, JSON, HTML, and PDF reports
run/START_APP.bat     One-click app launcher
test/RUN_EVALUATION.bat One-click evaluation/report launcher
setup/API_KEY_SETUP.bat One-click local API key setup
requirements.txt      Required Python packages
```

## Important evaluation note

The report follows the data. If the Basic Baseline wins in a particular run, the report recommends the Basic Baseline for that runtime. If the Advanced Prompt wins, it recommends the Advanced Prompt. This avoids contradictory analysis and keeps the report honest.

## Submit

Upload the repository without `.env`, then submit the GitHub link and `outputs/final_report.pdf`.
