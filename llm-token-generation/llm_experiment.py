import json
import os
import time
import urllib.error
import urllib.request

# ==============================================================================
# CONFIGURATION: Choose your provider ("groq", "openai", or "ollama")
# ==============================================================================
PROVIDER = "groq"

PROVIDERS = {
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "api_key": os.environ.get("GROQ_API_KEY", ""),
        "model": "llama-3.3-70b-versatile",  # Or "openai/gpt-oss-20b"
    },
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "api_key": os.environ.get("OPENAI_API_KEY", ""),
        "model": "gpt-4o-mini",
    },
    "ollama": {
        "url": "http://localhost:11434/v1/chat/completions",
        "api_key": "ollama",  # Local Ollama ignores the key value
        "model": "llama3.2",
    },
}

# Fixed prompt so every experiment run tests the exact same input
TEST_PROMPT = "Explain why coffee wakes people up in exactly two short sentences."

# Experiment variations: Change one variable at a time
EXPERIMENTS = [
    {"name": "Run 1: Deterministic (Temp 0.0)", "temperature": 0.0, "max_tokens": 150},
    {"name": "Run 2: Creative (Temp 0.9)", "temperature": 0.9, "max_tokens": 150},
    {"name": "Run 3: Tight Cutoff (Max 15 tokens)", "temperature": 0.0, "max_tokens": 15},
]


def run_completion(config: dict, prompt: str, temperature: float, max_tokens: int) -> dict:
    """Sends a chat completion request and measures latency + token counts."""
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "LLM-Experiment-Runner/1.0",
    }
    if config["api_key"]:
        headers["Authorization"] = f"Bearer {config['api_key']}"

    payload = {
        "model": config["model"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    req = urllib.request.Request(
        config["url"],
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    start_time = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_body = resp.read().decode("utf-8")
            elapsed = time.perf_counter() - start_time
            data = json.loads(raw_body)
    except urllib.error.HTTPError as err:
        error_detail = err.read().decode("utf-8", errors="replace")
        return {"error": f"HTTP {err.code}: {error_detail}"}
    except Exception as err:
        return {"error": str(err)}

    choice = data["choices"][0]
    usage = data.get("usage", {})
    output_tokens = usage.get("completion_tokens", 0)
    tps = round(output_tokens / elapsed, 1) if elapsed > 0 and output_tokens else 0.0

    return {
        "text": choice["message"].get("content", "").strip(),
        "finish_reason": choice.get("finish_reason", "unknown"),
        "prompt_tokens": usage.get("prompt_tokens", 0),
        "output_tokens": output_tokens,
        "total_tokens": usage.get("total_tokens", 0),
        "latency_sec": round(elapsed, 3),
        "tokens_per_sec": tps,
    }


def main():
    config = PROVIDERS[PROVIDER]
    if PROVIDER != "ollama" and not config["api_key"]:
        print(f"[!] Missing API key for '{PROVIDER}'. Set the environment variable first.")
        return

    print(f"=== LLM Token Experiment | Provider: {PROVIDER} | Model: {config['model']} ===")
    print(f'Prompt: "{TEST_PROMPT}"\n')

    for exp in EXPERIMENTS:
        print(f"--- {exp['name']} ---")
        result = run_completion(
            config=config,
            prompt=TEST_PROMPT,
            temperature=exp["temperature"],
            max_tokens=exp["max_tokens"],
        )

        if "error" in result:
            print(f"Error: {result['error']}\n")
            continue

        print(f"Output        : {result['text']!r}")
        print(f"Finish Reason : {result['finish_reason']}  ('stop' = natural end, 'length' = hit max_tokens)")
        print(
            f"Tokens        : {result['prompt_tokens']} in + {result['output_tokens']} out "
            f"= {result['total_tokens']} total"
        )
        print(f"Speed         : {result['latency_sec']}s ({result['tokens_per_sec']} tokens/sec)\n")


if __name__ == "__main__":
    main()
