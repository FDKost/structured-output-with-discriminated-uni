from __future__ import annotations

from typing import Iterable, List
from langchain_core.chat_models import BaseChatModel
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from .models import ApiEvent

parser = PydanticOutputParser(pydantic_object=ApiEvent)

prompt_template = PromptTemplate(
    input_variables=["log_entry"],
    template=(
        "You are a log parser. Parse the following HTTP log entry into a JSON object that matches the schema:\n"
        "{log_entry}\n"
        "Output JSON:"
    ),
)

def parse_log_entries(llm: BaseChatModel, entries: Iterable[str]) -> List[ApiEvent]:
    """Parse multiple log entries using the LLM and return ApiEvent objects."""
    events: List[ApiEvent] = []
    for entry in entries:
        try:
            # Build prompt
            prompt = prompt_template.format(log_entry=entry)
            # Get LLM response
            response = llm.invoke(prompt)
            # Parse JSON
            event = parser.parse(response.content)
            events.append(event)
        except Exception as exc:
            # Skip entries that cannot be parsed
            print(f"Failed to parse entry: {entry!r}. Error: {exc}")
    return events
