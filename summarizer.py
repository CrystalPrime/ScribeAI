import os
from huggingface_hub import InferenceClient

MODEL_ID = "meta-llama/Llama-3.1-8B-Instruct"

SUMMARY_PROMPT = """You are a smart note-taking assistant. 
The following text is a voice note transcription. 
Your job is to extract structured information from it.

TRANSCRIPTION:
{transcript}

Respond ONLY in this exact format, no extra text:

SUMMARY:
[2-3 sentence summary of the note]

KEY POINTS:
- [key point 1]
- [key point 2]
- [key point 3]

ACTION ITEMS:
- [action item if any, or "None"]

TAGS:
[comma-separated relevant tags, e.g: meeting, idea, todo]"""


def load_llm_client() -> InferenceClient:
    token = os.getenv("HF_TOKEN")
    client = InferenceClient(
        model=MODEL_ID,
        token=os.getenv("HF_TOKEN"),
        provider="auto",
    )
    return client


def summarize(client: InferenceClient, transcript: str) -> dict:
    """
    Summarize a transcription using an LLM.

    Args:
        client: HuggingFace InferenceClient
        transcript: Raw transcription text

    Returns:
        dict with keys: summary, key_points, action_items, tags
    """
    prompt = SUMMARY_PROMPT.format(transcript=transcript)

    response = client.chat_completion(
        messages=[{"role": "user", "content": prompt}],
        max_tokens=512,
        temperature=0.4,
    )

    raw = response.choices[0].message.content.strip()
    return _parse_response(raw)


def _parse_response(raw: str) -> dict:
    """Parse the structured LLM response into a dict."""
    result = {
        "summary": "",
        "key_points": [],
        "action_items": [],
        "tags": [],
        "raw": raw,
    }

    try:
        sections = {
            "SUMMARY": "",
            "KEY POINTS": "",
            "ACTION ITEMS": "",
            "TAGS": "",
        }

        current = None
        for line in raw.splitlines():
            line = line.strip()
            for key in sections:
                if line.startswith(f"{key}:"):
                    current = key
                    inline = line[len(key) + 1:].strip()
                    if inline:
                        sections[key] += inline + "\n"
                    break
            else:
                if current:
                    sections[current] += line + "\n"

        result["summary"] = sections["SUMMARY"].strip()

        result["key_points"] = [
            l.lstrip("- ").strip()
            for l in sections["KEY POINTS"].splitlines()
            if l.strip() and l.strip() != "-"
        ]

        raw_actions = [
            l.lstrip("- ").strip()
            for l in sections["ACTION ITEMS"].splitlines()
            if l.strip() and l.strip() != "-"
        ]
        result["action_items"] = [a for a in raw_actions if a.lower() != "none"]

        tags_line = sections["TAGS"].strip()
        result["tags"] = [t.strip() for t in tags_line.split(",") if t.strip()]

    except Exception:
        # If parsing fails, return raw content as summary
        result["summary"] = raw

    return result
