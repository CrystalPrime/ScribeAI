# 🎙️ Scribe AI

> A voice note application powered by Whisper STT and an open-source LLM — transcribe your voice, get an instant AI-generated summary, and manage your notes.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Gradio](https://img.shields.io/badge/Gradio-UI-orange?logo=gradio)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Transformers-yellow?logo=huggingface)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

- 🎤 **Record or upload** audio directly in the browser
- 📝 **Automatic transcription** via Whisper (fine-tuned for Turkish)
- 🤖 **AI summarization** — summary, key points, action items & tags
- 💾 **Save & manage** notes locally as JSON
- 📤 **Export** notes as Markdown files
- 🗑️ **Delete** notes from history

---

## 🏗️ Project Structure

```
Scribe-ai/
├── app.py             # Gradio UI and event wiring
├── transcriber.py     # Whisper ASR pipeline
├── summarizer.py      # LLM summarization via HF Inference API
├── note_manager.py    # Save / load / delete / export notes
├── notes/             # Local JSON note storage (auto-created)
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/scribe-ai.git
cd scribe-ai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your HuggingFace token
Create a `.env` file:
```
HF_TOKEN=hf_your_token_here
```
Get your token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens).

### 4. Run
```bash
python app.py
```
Open `http://localhost:7860` in your browser.

---

## 🧠 Models Used

| Task | Model |
|------|-------|
| Speech-to-Text | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) |
| Summarization | [`meta-llama/Llama-3.1-8B-Instruct`](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct) via HF Inference API |

---

## 🛠️ Tech Stack

- **[Whisper](https://github.com/openai/whisper)** — OpenAI's speech recognition model
- **[HuggingFace Transformers](https://github.com/huggingface/transformers)** — model loading & inference
- **[Gradio](https://gradio.app/)** — web UI
- **[LangChain](https://langchain.com/)** — pipeline orchestration
- **[HuggingFace Hub](https://huggingface.co/)** — free LLM inference API

---

## 📄 License

MIT
