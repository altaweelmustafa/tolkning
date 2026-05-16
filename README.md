# Tolkning

A self-hosted Quranic tafsir and Islamic Q&A system powered by ALLaM-7B; an open-source Arabic LLM specialized in Islamic content, running entirely on your own server via Ollama.

---

## Features

— Generate a full tafsir for any of the 114 Surahs in Arabic or English, rendered in Markdown with section headers
— A chatbot locked to Islamic and Quranic topics; asks about verses, rulings, hadith, or Islamic history
— Export the tafsir as a formatted PDF with Arabic typography
— No data leaves your machine; everything runs in Docker on your server
— Full Amiri Arabic font throughout the UI

---

## Stack

|Component | Tool |
|---|---|
| LLM | ALLaM-7B via Ollama |
| Backend | Python + FastAPI |
| PDF generation | WeasyPrint |
| Frontend | HTML + Amiri font + marked.js |
| Deployment | Docker Compose |

---

## Requirements

- Docker + docker-compose installed
- ~6 GB free disk space (for the ALLaM-7B model)
- ~6 GB RAM minimum (model runs on CPU; no GPU required)
- Internet access on first run (to pull the model)

---

## Installation
 
**1. Clone or copy the project to your server**
 
```bash
cd ~/git/tolkning
```
 
**2. Start everything**
 
```bash
sudo docker-compose up -d
```
 
This will:
- Pull the Ollama Docker image
- Build the FastAPI app container
- Automatically download ALLaM-7B (~3.5 GB, one-time only)
**3. Watch the model download**
 
```bash
sudo docker-compose logs ollama-init -f
```
 
Wait until you see `Model pulled successfully.` — this is a one-time step.
 
**4. Open the app**
 
```
http://localhost:8000
```
 
> The status dot at the top turns green when the model is ready.
 
