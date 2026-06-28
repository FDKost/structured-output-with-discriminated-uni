from __future__ import annotations

import os
from pathlib import Path
from typing import List

import typer
from dotenv import load_dotenv
from langchain_core.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from rich.console import Console
from rich.table import Table

from .parser import parse_log_entries
from .models import ApiEvent

load_dotenv()

app = typer.Typer()
console = Console()

def get_llm(provider: str, model: str) -> BaseChatModel:
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set in environment")
        return ChatOpenAI(model=model, api_key=api_key)
    elif provider == "ollama":
        base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        return ChatOllama(model=model, base_url=base_url)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

def read_entries_from_file(file_path: Path) -> List[str]:
    return [line.strip() for line in file_path.read_text().splitlines() if line.strip()]

def read_entries_from_text(text: str) -> List[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]

@app.command()
def parse(
    input_file: Path | None = typer.Option(
        None, "--input-file", "-i", help="Path to a file containing log entries"
    ),
    text: str | None = typer.Option(
        None, "--text", "-t", help="Raw log entries separated by newlines"
    ),
    provider: str = typer.Option(
        "openai", "--provider", "-p", help="LLM provider: openai or ollama"
    ),
    model: str = typer.Option(
        "gpt-4o-mini", "--model", "-m", help="Model name for the provider"
    ),
    batch_size: int = typer.Option(
        1, "--batch-size", "-b", help="Number of log entries to process per LLM call"
    ),
):
    """
    Parse HTTP log entries into structured ApiEvent objects and display a table.
    """
    if not input_file and not text:
        typer.echo("Either --input-file or --text must be provided.")
        raise typer.Exit()

    entries: List[str] = []
    if input_file:
        entries = read_entries_from_file(input_file)
    else:
        entries = read_entries_from_text(text)

    llm = get_llm(provider, model)

    # Process in batches
    events: List[ApiEvent] = []
    for i in range(0, len(entries), batch_size):
        batch = entries[i : i + batch_size]
        batch_events = parse_log_entries(llm, batch)
        events.extend(batch_events)

    # Build table
    table = Table(title="Parsed API Events")
    table.add_column("Kind", style="cyan")
    table.add_column("Timestamp", style="magenta")
    table.add_column("Path", style="green")
    table.add_column("Method", style="yellow")
    table.add_column("Status", style="red")
    table.add_column("Details", style="white")

    for event in events:
        details = ""
        if event.kind == "ok":
            details = f"Body: {event.body}"
        else:
            details = f"Error: {event.error_message}"
        table.add_row(
            event.kind,
            event.timestamp,
            event.path,
            event.method,
            str(event.status),
            details,
        )

    console.print(table)

if __name__ == "__main__":
    app()
