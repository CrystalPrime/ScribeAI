import os
import tempfile
from datetime import datetime
from dotenv import load_dotenv

import gradio as gr

from transcriber import load_asr_pipeline, transcribe
from summarizer import load_llm_client, summarize
from note_manager import (
    save_note,
    load_all_notes,
    delete_note,
    export_note_as_markdown,
)

load_dotenv()

# ── Load models once at startup ───────────────────────────────
print("Loading ASR model...")
asr_pipeline = load_asr_pipeline()
print("Loading LLM client...")
llm_client = load_llm_client()
print("Ready!")


# ── Core logic ────────────────────────────────────────────────

def process_audio(audio_path: str):
    """Transcribe audio and summarize. Returns UI-ready values."""
    if audio_path is None:
        return (
            gr.update(value="⚠️ Please record or upload an audio file."),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(visible=False),
        )

    try:
        transcript = transcribe(asr_pipeline, audio_path)
    except Exception as e:
        return (
            gr.update(value=f"❌ Transcription error: {e}"),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(value=""),
            gr.update(visible=False),
        )

    try:
        summary_data = summarize(llm_client, transcript)
    except Exception as e:
        summary_data = {
            "summary": f"(Summarization failed: {e})",
            "key_points": [],
            "action_items": [],
            "tags": [],
        }

    key_points_text = "\n".join(f"• {p}" for p in summary_data["key_points"]) or "—"
    actions_text = "\n".join(f"☐ {a}" for a in summary_data["action_items"]) or "None"
    tags_text = "  ".join(f"#{t}" for t in summary_data["tags"]) or "—"

    summary_display = (
        f"**Summary**\n{summary_data['summary']}\n\n"
        f"**Key Points**\n{key_points_text}\n\n"
        f"**Action Items**\n{actions_text}\n\n"
        f"**Tags**\n{tags_text}"
    )

    return (
        gr.update(value=transcript),
        gr.update(value=summary_display),
        gr.update(value=summary_data),   # hidden state
        gr.update(value=audio_path),     # hidden audio path state
        gr.update(visible=True),         # show save button
    )


def save_current_note(transcript: str, summary_data: dict, audio_path: str):
    if not transcript:
        return "⚠️ Nothing to save.", refresh_notes_list()

    note_id = save_note(transcript, summary_data, audio_path)
    return f"✅ Note saved! ID: `{note_id}`", refresh_notes_list()


def refresh_notes_list():
    notes = load_all_notes()
    if not notes:
        return gr.update(choices=[], value=None)

    choices = []
    for n in notes:
        date = n["created_at"][:16].replace("T", " ")
        preview = n["summary"][:50] + "..." if len(n["summary"]) > 50 else n["summary"]
        label = f"[{n['id']}]  {date}  —  {preview}"
        choices.append((label, n["id"]))

    return gr.update(choices=choices, value=None)


def view_note(note_id: str):
    if not note_id:
        return "", ""

    from note_manager import load_note
    note = load_note(note_id)
    if not note:
        return "Note not found.", ""

    key_points_text = "\n".join(f"• {p}" for p in note["key_points"]) or "—"
    actions_text = "\n".join(f"☐ {a}" for a in note["action_items"]) or "None"
    tags_text = "  ".join(f"#{t}" for t in note["tags"]) or "—"

    detail = (
        f"**Summary**\n{note['summary']}\n\n"
        f"**Key Points**\n{key_points_text}\n\n"
        f"**Action Items**\n{actions_text}\n\n"
        f"**Tags**\n{tags_text}\n\n"
        f"---\n**Full Transcript**\n{note['transcript']}"
    )

    md = export_note_as_markdown(note)
    return detail, md


def delete_selected_note(note_id: str):
    if not note_id:
        return "⚠️ Select a note first.", refresh_notes_list()
    deleted = delete_note(note_id)
    msg = f"🗑️ Note `{note_id}` deleted." if deleted else "⚠️ Note not found."
    return msg, refresh_notes_list()


def export_selected_note(note_id: str):
    if not note_id:
        return None

    from note_manager import load_note
    note = load_note(note_id)
    if not note:
        return None

    md_content = export_note_as_markdown(note)
    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".md",
        mode="w",
        encoding="utf-8",
        prefix=f"voicenote_{note_id}_",
    )
    tmp.write(md_content)
    tmp.close()
    return tmp.name


# ── Gradio UI ─────────────────────────────────────────────────

THEME = gr.themes.Soft(
    primary_hue="indigo",
    secondary_hue="slate",
    neutral_hue="slate",
)

with gr.Blocks(title="Scribe AI") as demo:

    # Hidden state
    summary_state = gr.State({})
    audio_path_state = gr.State("")

    gr.Markdown(
        """
        # 🎙️ Scribe AI
        **Record or upload a voice note → get an instant AI-powered summary.**
        """
    )

    with gr.Tabs():

        # ── Tab 1: Record & Transcribe ────────────────────────
        with gr.TabItem("📥 New Note"):
            with gr.Row():
                with gr.Column(scale=1):
                    audio_input = gr.Audio(
                        sources=["microphone", "upload"],
                        type="filepath",
                        label="Record or Upload Audio",
                    )
                    process_btn = gr.Button(
                        "🚀 Transcribe & Summarize",
                        variant="primary",
                        size="lg",
                    )

                with gr.Column(scale=2):
                    transcript_out = gr.Textbox(
                        label="📝 Transcript",
                        lines=6,
                        placeholder="Your transcription will appear here...",
                    )
                    summary_out = gr.Markdown(
                        label="✨ AI Summary",
                        value="_Summary will appear here after processing..._",
                    )

            with gr.Row():
                save_btn = gr.Button(
                    "💾 Save Note",
                    variant="secondary",
                    visible=False,
                )
                save_status = gr.Markdown("")

            process_btn.click(
                fn=process_audio,
                inputs=[audio_input],
                outputs=[
                    transcript_out,
                    summary_out,
                    summary_state,
                    audio_path_state,
                    save_btn,
                ],
            )

            save_btn.click(
                fn=save_current_note,
                inputs=[transcript_out, summary_state, audio_path_state],
                outputs=[save_status, gr.State()],  # dummy second output
            )

        # ── Tab 2: Notes History ──────────────────────────────
        with gr.TabItem("📚 Saved Notes"):
            with gr.Row():
                refresh_btn = gr.Button("🔄 Refresh", size="sm")

            notes_dropdown = gr.Dropdown(
                label="Select a note",
                choices=[],
                interactive=True,
            )

            with gr.Row():
                view_btn = gr.Button("👁️ View", variant="primary")
                delete_btn = gr.Button("🗑️ Delete", variant="stop")
                export_btn = gr.Button("📤 Export .md")

            action_status = gr.Markdown("")

            with gr.Row():
                with gr.Column():
                    note_detail = gr.Markdown("_Select a note to view its details._")
                with gr.Column():
                    export_file = gr.File(label="Download Export", visible=True)

            # Events
            demo.load(fn=refresh_notes_list, outputs=[notes_dropdown])
            refresh_btn.click(fn=refresh_notes_list, outputs=[notes_dropdown])

            view_btn.click(
                fn=view_note,
                inputs=[notes_dropdown],
                outputs=[note_detail, gr.State()],
            )

            delete_btn.click(
                fn=delete_selected_note,
                inputs=[notes_dropdown],
                outputs=[action_status, notes_dropdown],
            )

            export_btn.click(
                fn=export_selected_note,
                inputs=[notes_dropdown],
                outputs=[export_file],
            )

if __name__ == "__main__":
    demo.launch(share=False, theme=THEME)
