# Phishing URL Detection System

A lightweight educational URL-risk checker using transparent heuristics. It explains which URL features triggered warnings and stores previous checks in SQLite.

## Run
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Important
This is a learning prototype, not an authoritative phishing detector. It does not visit submitted URLs, download content, or guarantee a site is safe. A low score does not mean a URL is trustworthy. Do not enter credentials into suspicious sites.

## Future improvements
Train and evaluate a machine-learning model using a documented dataset, add feature explanations, improve internationalized-domain handling, add unit tests, and compare results against a trusted threat-intelligence feed.
