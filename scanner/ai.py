import os
import json
import requests
from typing import Dict, Any


def is_online(test_url: str = "https://api.openai.com/v1/engines") -> bool:
    try:
        requests.head(test_url, timeout=3)
        return True
    except Exception:
        return False


def _local_summarizer(assessment: Dict[str, Any]) -> str:
    host = assessment.get("host")
    issues = assessment.get("issues", [])
    if not issues:
        return f"Host {host} appears clean: no notable open ports found."

    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    ports = []
    for it in issues:
        sev = it.get("severity", "medium")
        counts[sev] = counts.get(sev, 0) + 1
        ports.append(f"{it.get('service')} (port {it.get('port')})")

    parts = [f"Host {host} has {len(issues)} issue(s)."]
    for k in ["critical", "high", "medium", "low"]:
        if counts.get(k):
            parts.append(f"{counts[k]} {k}.")

    parts.append("Notable services: " + ", ".join(ports[:5]))
    parts.append("Recommended actions: restrict access to services, apply patches, and enable authentication and encryption where applicable.")
    return " ".join(parts)


def summarize_assessment(assessment: Dict[str, Any], timeout: int = 12) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key and is_online("https://api.openai.com/v1/chat/completions"):
        try:
            system_prompt = (
                "You are a helpful security assistant. Provide a concise, user-facing summary of the findings, "
                "prioritize issues by severity, and give clear remediation steps suitable for a system administrator."
            )
            user_prompt = (
                "Assessment JSON:\n" + json.dumps(assessment, indent=2, ensure_ascii=False)
                + "\n\nProduce a short (3-6 sentence) summary and a brief remediation list."
            )
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.2,
                "max_tokens": 300,
            }
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            resp = requests.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers, timeout=timeout)
            if resp.status_code == 200:
                data = resp.json()
                text = data.get("choices", [])[0].get("message", {}).get("content", "")
                return text.strip()
        except Exception:
            pass

    return _local_summarizer(assessment)
