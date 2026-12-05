"""Vision providers. Picks Claude if credentials exist, else a local Ollama vision
model, else a demo provider that returns a recorded sample (so the app always runs)."""
import base64, json, os, urllib.request
from pathlib import Path
from .schema import Diagnosis

PROMPT = """You are a repair technician and waste-reduction expert helping a household decide what to do with an item they are about to throw away.

Look at the photo{note_clause}. Identify the item, estimate its weight and material mix, judge its condition and the most likely fault, flag hazards, and propose 3-5 realistic end-of-life routes, best first by the waste hierarchy (repair, then reuse/resell/donate, then repurpose, then recycle or compost, landfill only as a last resort).

Be practical and specific: real repair steps for the visible fault, generic place types rather than invented business names, and honest feasibility. If a lithium battery, mains power, refrigerant or other hazard is involved, say so in safety_note and never suggest opening a sealed battery. If you cannot tell what the item is, give your best guess with low confidence."""

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _prompt(note: str) -> str:
    return PROMPT.format(note_clause=f' (the owner adds: "{note}")' if note.strip() else "")


class ClaudeProvider:
    name = "claude"

    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic()
        self.model = os.getenv("SECOND_LIFE_MODEL", "claude-opus-5-5")

    def diagnose(self, image: bytes, media_type: str, note: str) -> Diagnosis:
        resp = self.client.beta.messages.parse(
            model=self.model,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low"},
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                             "data": base64.standard_b64encode(image).decode()}},
                {"type": "text", "text": _prompt(note)},
            ]}],
            output_format=Diagnosis,
        )
        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            raise RuntimeError("The model could not analyse this photo. Try a clearer picture of the item.")
        return resp.parsed_output


class OllamaProvider:
    name = "ollama"

    def __init__(self, host: str, model: str):
        self.host, self.model = host.rstrip("/"), model

    def diagnose(self, image: bytes, media_type: str, note: str) -> Diagnosis:
        body = {
            "model": self.model, "stream": False,
            "format": Diagnosis.model_json_schema(),
            "options": {"temperature": 0.2},
            "messages": [{"role": "user", "content": _prompt(note) + "\nReply only with JSON.",
                          "images": [base64.b64encode(image).decode()]}],
        }
        req = urllib.request.Request(f"{self.host}/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            content = json.load(r)["message"]["content"]
        return Diagnosis.model_validate_json(content)


class DemoProvider:
    """Returns a recorded analysis. Used when no model is configured, and in tests."""
    name = "demo"

    def diagnose(self, image: bytes, media_type: str, note: str) -> Diagnosis:
        key = "headphones"
        for name in ("jeans", "lamp", "headphones"):
            if name in note.lower():
                key = name
        return Diagnosis.model_validate_json((SAMPLES / f"{key}.json").read_text())


def _ollama_ready(host: str) -> bool:
    try:
        urllib.request.urlopen(f"{host}/api/tags", timeout=1)
        return True
    except Exception:
        return False


def _claude_ready() -> bool:
    if os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN"):
        return True
    return (Path.home() / ".config" / "anthropic").exists()  # `ant auth login` profile


def pick_provider():
    choice = os.getenv("SECOND_LIFE_PROVIDER", "auto")
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5vl:7b")
    if choice == "claude" or (choice == "auto" and _claude_ready()):
        return ClaudeProvider()
    if choice == "ollama" or (choice == "auto" and _ollama_ready(host)):
        return OllamaProvider(host, model)
    return DemoProvider()
