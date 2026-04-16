import json
import os
import uuid
from datetime import datetime
from pathlib import Path

NOTES_DIR = Path("notes")


def _ensure_dir():
    NOTES_DIR.mkdir(exist_ok=True)


def save_note(transcript: str, summary_data: dict, audio_path: str = "") -> str:
    """
    Save a note to disk as JSON.

    Returns:
        note_id (str)
    """
    _ensure_dir()

    note_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().isoformat()

    note = {
        "id": note_id,
        "created_at": timestamp,
        "audio_path": audio_path,
        "transcript": transcript,
        "summary": summary_data.get("summary", ""),
        "key_points": summary_data.get("key_points", []),
        "action_items": summary_data.get("action_items", []),
        "tags": summary_data.get("tags", []),
    }

    path = NOTES_DIR / f"{note_id}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(note, f, ensure_ascii=False, indent=2)

    return note_id


def load_all_notes() -> list[dict]:
    """Load all saved notes, sorted by creation time (newest first)."""
    _ensure_dir()

    notes = []
    for path in NOTES_DIR.glob("*.json"):
        try:
            with open(path, encoding="utf-8") as f:
                notes.append(json.load(f))
        except Exception:
            continue

    notes.sort(key=lambda n: n.get("created_at", ""), reverse=True)
    return notes


def load_note(note_id: str) -> dict | None:
    """Load a single note by ID."""
    path = NOTES_DIR / f"{note_id}.json"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def delete_note(note_id: str) -> bool:
    """Delete a note by ID. Returns True if deleted."""
    path = NOTES_DIR / f"{note_id}.json"
    if path.exists():
        path.unlink()
        return True
    return False


def export_note_as_markdown(note: dict) -> str:
    """Convert a note dict to a Markdown string."""
    lines = [
        f"# Voice Note — {note['created_at'][:10]}",
        f"**ID:** `{note['id']}`  ",
        f"**Created:** {note['created_at'].replace('T', ' ')[:19]}",
        "",
        "---",
        "",
        "## 📝 Summary",
        note.get("summary", "_No summary available._"),
        "",
        "## 🔑 Key Points",
    ]

    for point in note.get("key_points", []):
        lines.append(f"- {point}")

    lines += ["", "## ✅ Action Items"]
    actions = note.get("action_items", [])
    if actions:
        for action in actions:
            lines.append(f"- [ ] {action}")
    else:
        lines.append("_None_")

    lines += ["", "## 🏷️ Tags"]
    tags = note.get("tags", [])
    lines.append(", ".join(f"`{t}`" for t in tags) if tags else "_None_")

    lines += ["", "---", "", "## 🎙️ Full Transcript", note.get("transcript", "")]

    return "\n".join(lines)
