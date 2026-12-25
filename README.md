---
title: Week 7 Digital Twin
sdk: gradio
app_file: app.py
---
# Week 7 — Agent Foundations

## Setup and execution

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Copy `.env.example` to `.env` and configure your API key locally.
3. Run `python -m unittest -v`.
4. Open `week7_explained.ipynb` or launch the application with `python app.py`.

## Deployment

Create a public Gradio Space on Hugging Face and upload the project files, excluding `.env`. Add `OPENAI_API_KEY`, `PUSHOVER_TOKEN`, and `PUSHOVER_USER` to Space Secrets. Replace the placeholder biography in `about_me.md` with verified information. Test the deployed application and submit its public URL. This package has not been deployed.

## Implementation notes

Foundation mode exposes `get_time` and `calculate`. Digital twin mode exposes notification tools only with visitor consent. Contact details are not stored in a database. If Pushover credentials are missing, the application prints a fallback status without exposing personal information and does not claim a notification was sent. Add rate limiting before broad public use. Agent loop tests use a mock client and do not require an API key.
