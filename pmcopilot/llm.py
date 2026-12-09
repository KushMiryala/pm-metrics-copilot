"""Optional LLM providers. A provider is any callable str -> str.

The copilot works fully offline without one; providers only add the narrative
layer. Standard library only, same as the rest of the package.
"""
import json
import os
import urllib.request


def openai_compatible(model: str, base_url: str = "https://api.openai.com/v1", api_key_env: str = "OPENAI_API_KEY"):
    """Any OpenAI-compatible chat completions endpoint."""
    def provider(prompt: str) -> str:
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}).encode()
        req = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions", data=body,
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ[api_key_env]},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.load(resp)["choices"][0]["message"]["content"]
    return provider
