from collections.abc import Callable
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from openai.types.chat import ChatCompletionToolUnionParam


def get_current_time(timezone: str) -> str:
    try:
        tz = ZoneInfo(timezone)
    except ZoneInfoNotFoundError as err:
        raise ValueError(f"Invalid timezone: {timezone}") from err
    return datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")


def calculate(expression: str, a: float, b: float) -> float:

    result: float
    if expression == "add":
        result = a + b
    elif expression == "subtract":
        result = a - b
    elif expression == "multiply":
        result = a * b
    elif expression == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        result = a / b
    else:
        raise ValueError(f"!! ERROR !! Unknown operation: {expression}")
    return result


AVAILABLE_TOOLS: dict[str, Callable[..., str | float]] = {
    "get_current_time": get_current_time,
    "calculate": calculate,
}

TOOLS_info_for_llm: list[ChatCompletionToolUnionParam] = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current time in the specified timezone",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone name, e.g. 'Asia/Kolkata' or 'America/Chicago'. Not a city name alone.",
                    }
                },
                "required": ["timezone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform a calculation with two numbers",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The operation to perform (add, subtract, multiply, divide)",
                    },
                    "a": {"type": "number", "description": "The first number"},
                    "b": {"type": "number", "description": "The second number"},
                },
                "required": ["expression", "a", "b"],
            },
        },
    },
]
