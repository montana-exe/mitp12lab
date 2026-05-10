from __future__ import annotations

import json
import os
import sys
import urllib.request


def main() -> None:
    diff_path, output_path = sys.argv[1], sys.argv[2]
    diff = open(diff_path, encoding="utf-8", errors="replace").read()[:12000]
    prompt = (
        "You are reviewing a FastAPI freelance platform pull request. "
        "Briefly summarize behavior changes, production risks, and manual checks.\n\n"
        f"DIFF:\n{diff}"
    )
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read())
    summary = data["choices"][0]["message"]["content"]
    open(output_path, "w", encoding="utf-8").write("## AI PR Summary\n\n" + summary + "\n")


if __name__ == "__main__":
    main()
