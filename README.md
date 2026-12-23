# Kaveri Exports AI Assistant

## About

Kaveri Exports AI Assistant is an intelligent assistant designed for employees of Kaveri Exports, an export business dealing in products such as spices, tea, coffee, textiles, coir, and handicrafts. It has three main capabilities: SQL-based data analysis to answer questions about customers, products, and orders; document-based question answering (RAG) to retrieve information from company policies and documents with references; and web research to gather and compare information from multiple online sources.

## Setup

1. `python -m venv .venv` and activate it.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your own values. `.env` is never committed.
4. `python load_db.py` builds the database from `data/raw/`.

## Project layout

| Folder | What is in it |
|---|---|
| `src/` | Main application source code |
| `prompts/` | Prompts and instructions for the AI assistant |
| `eval/` | Evaluation datasets and results |
| `docs/` | Project documentation and reference materials |
| `tests/` | Automated tests for the application |
| `data/` | Raw CSV datasets and data dictionary |