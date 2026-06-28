# Log Parser CLI

A command‑line tool that parses raw HTTP log entries into structured events using a language model.  
It supports OpenAI and Ollama backends and outputs a nicely formatted table.

## Features

- **Discriminated Union**: Parses logs into `HttpOkEvent` or `HttpErrorEvent` using Pydantic v2.
- **LLM Powered**: Uses LangChain’s structured output to convert free‑form logs into JSON.
- **CLI**: Accepts a file or raw text, batch processing, provider selection, and model choice.
- **Rich Table**: Displays parsed events with columns for kind, path, status, etc.

## Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/log-parser-cli.git
cd log-parser-cli

# Create a virtual environment (optional but recommended)
python -m venv .venv
source .venv/bin/activate   # On Windows use `.venv\Scripts\activate`

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Basic usage with a file
log-parser --input-file logs.txt

# Provide raw text directly
log-parser --text "GET /api/v1/users 200 OK\nPOST /api/v1/login 401 Unauthorized"

# Choose provider and model
log-parser --provider openai --model gpt-4o-mini --input-file logs.txt

# Use Ollama
log-parser --provider ollama --model llama3.1 --input-file logs.txt
```

### Options

| Option | Description |
|--------|-------------|
| `--input-file` | Path to a file containing log entries (one per line). |
| `--text` | Raw log entries separated by newlines. |
| `--provider` | LLM provider: `openai` or `ollama`. |
| `--model` | Model name for the provider. |
| `--batch-size` | Number of log entries to send to the LLM per request. |

## Example Log

```
GET /api/v1/users 200 OK
POST /api/v1/login 401 Unauthorized
GET /api/v1/orders 200 OK
DELETE /api/v1/cart 404 Not Found
```

## Expected Output

```
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Kind   ┃ Timestamp            ┃ Path                 ┃ Method      ┃ Status ┃ Details              ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ ok     │ 2024-06-28T12:00:00 │ /api/v1/users        │ GET         │ 200    │ Body: ...            │
│ error  │ 2024-06-28T12:00:01 │ /api/v1/login        │ POST        │ 401    │ Error: Unauthorized  │
│ ok     │ 2024-06-28T12:00:02 │ /api/v1/orders       │ GET         │ 200    │ Body: ...            │
│ error  │ 2024-06-28T12:00:03 │ /api/v1/cart         │ DELETE      │ 404    │ Error: Not Found     │
└────────┴─────────────────────┴─────────────────────┴─────────────┴────────┴─────────────────────┘
```

## Environment Variables

Create a `.env` file in the project root (or use the provided `.env.example`) and set:

- `OPENAI_API_KEY` – Your OpenAI API key (required for OpenAI provider).
- `OLLAMA_URL` – Base URL for Ollama (default `http://localhost:11434`).

## Project Structure

```
log-parser-cli/
├── main.py
├── src/
│   ├── __init__.py
│   ├── cli.py
│   ├── models.py
│   └── parser.py
├── .env.example
├── README.md
├── requirements.txt
└── pyproject.toml
```

## License

MIT License
