"""Create or update the local .env file for app and evaluation runs.

This setup avoids provider/key mismatch by saving the key under the selected
provider variable, for example COHERE_API_KEY or GOOGLE_API_KEY. Do not upload
.env to GitHub.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.llm_client import PROVIDER_SPECS, provider_model_options  # noqa: E402

ENV = ROOT / ".env"


def read_env() -> dict:
    data = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip()
    return data


def write_env(data: dict) -> None:
    order = [
        "LLM_PROVIDER", "LLM_MODEL", "LLM_BASE_URL",
        "COHERE_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "GOOGLE_API_KEY",
        "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_COMPATIBLE_API_KEY",
        "DEVELOPER_LINKEDIN_URL",
    ]
    lines = ["# Local API settings. Do not upload this file.\n"]
    for key in order:
        lines.append(f"{key}={data.get(key, '')}\n")
    ENV.write_text("".join(lines), encoding="utf-8")


print("\nShahzada Email Assistant - API Key Setup")
print("Select provider and model. Then paste only that provider's API key.")
print("This creates one local .env file for both app and evaluation.\n")

providers = ["cohere", "groq", "openrouter", "google", "openai", "anthropic", "custom"]
for i, key in enumerate(providers, start=1):
    spec = PROVIDER_SPECS[key]
    print(f"{i}. {spec.label}  (default model: {spec.default_model})")

choice = input("\nChoose provider number [1]: ").strip() or "1"
try:
    provider = providers[int(choice) - 1]
except Exception:
    provider = "cohere"
spec = PROVIDER_SPECS[provider]

if provider == "custom":
    model = input("Model name: ").strip() or spec.default_model
    base_url = input("Custom HTTPS base URL: ").strip()
else:
    models = provider_model_options(provider)
    print("\nAvailable models:")
    for i, model_id in enumerate(models, start=1):
        print(f"{i}. {model_id}")
    model_choice = input(f"\nChoose model number [1]: ").strip() or "1"
    try:
        model = models[int(model_choice) - 1]
    except Exception:
        model = spec.default_model
    base_url = spec.base_url or ""

api_key = input(f"\nPaste API key for {spec.label}: ").strip()
if not api_key:
    raise SystemExit("No API key entered. Setup cancelled.")

data = read_env()
data.update({
    "LLM_PROVIDER": provider,
    "LLM_MODEL": model,
    "LLM_BASE_URL": base_url,
    spec.key_env: api_key,
})
write_env(data)
print(f"\nSaved local configuration: {ENV}")
print(f"Provider: {spec.label}")
print(f"Model   : {model}")
print("You can now run run/START_APP.bat or test/RUN_EVALUATION.bat.\n")
