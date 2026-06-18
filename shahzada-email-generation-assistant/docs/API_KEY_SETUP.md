# API Key Setup

The app is designed so you only paste an API key. Provider and model names are selected from dropdowns.

## App testing

Run `run/START_APP.bat`, choose provider and model in the sidebar, then paste the matching key.

## Report/evaluation testing

Click **Save selected provider, model, and key for evaluation** in the app, or run `setup/API_KEY_SETUP.bat`. This creates `.env` locally.

## Important

Use the correct key for the selected provider.

- Cohere key -> Cohere provider
- Groq key -> Groq provider
- OpenRouter key -> OpenRouter provider
- Google AI Studio key -> Google AI Studio provider
- OpenAI key -> OpenAI provider
- Anthropic key -> Anthropic provider

Do not upload `.env` to GitHub.
