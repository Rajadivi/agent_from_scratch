import json
import logging
import time
from collections.abc import Callable
from functools import wraps
from uuid import uuid4

from openai import OpenAI
from openai.types.chat import ChatCompletion, ChatCompletionToolUnionParam

from .config import settings
from .tools import AVAILABLE_TOOLS

LOGGER = logging.getLogger("openai.trace")


def setup_trace() -> None:
    level_name = settings.openai_trace_level.upper()
    levels = logging.getLevelNamesMapping()

    if level_name not in levels:
        raise ValueError(f"Invalid OPENAI_TRACE_LEVEL: {level_name}")

    level = levels[level_name]
    LOGGER.setLevel(level)
    logging.basicConfig(
        level=level,
        format="<-- BEGIN-->%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    print(f"Trace setup complete with level: {level_name}")


def trace_openai_call[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        trace_id = uuid4().hex
        start = time.perf_counter()

        LOGGER.info(
            "OpenAI call started trace_id=%s function=%s model=%s",
            trace_id,
            func.__name__,
            MODEL,
        )
        if settings.openai_trace_content:
            LOGGER.debug(
                "OpenAI call arguments trace_id=%s args=%s kwargs=%s",
                trace_id,
                args,
                kwargs,
            )

        try:
            result = func(*args, **kwargs)
        except Exception:
            LOGGER.exception(
                "OpenAI call failed trace_id=%s function=%s model=%s duration_ms=%.2f",
                trace_id,
                func.__name__,
                MODEL,
                (time.perf_counter() - start) * 1000,
            )
            raise

        LOGGER.info(
            "OpenAI call completed trace_id=%s function=%s model=%s duration_ms=%.2f",
            trace_id,
            func.__name__,
            MODEL,
            (time.perf_counter() - start) * 1000,
        )
        if settings.openai_trace_content:
            LOGGER.debug(
                "OpenAI call result trace_id=%s result=%s",
                trace_id,
                result,
            )
        return result

    return wrapper


setup_trace()


API_KEY = settings.openai_api_key
BASE_URL = settings.openai_base_url
MODEL = settings.openai_model


client = OpenAI(
    api_key=API_KEY.get_secret_value(),
    base_url=BASE_URL,
)


@trace_openai_call
def ask_llm(userPrompt: str) -> str:
    response: ChatCompletion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": userPrompt,
            }
        ],
    )
    content = response.choices[0].message.content
    if content is None:
        raise ValueError("OpenAI returned an empty response")

    print(f"Model returned: {response.model}")
    return content


@trace_openai_call
def ask_llm_with_tools(
    userPrompt: str,
    tools: list[ChatCompletionToolUnionParam] | None = None,
) -> str:
    messages: list[dict] = [
        {
            "role": "user",
            "content": userPrompt,
        }
    ]

    for _ in range(5):
        request_params: dict = {
            "model": MODEL,
            "messages": messages,
            "tools": tools if tools is not None else [],
        }
        response: ChatCompletion = client.chat.completions.create(**request_params)

        print(f"Model returned: {response.model}")  # shows which model answered

        message = response.choices[0].message

        if not message.tool_calls:
            if message.content is None:
                raise ValueError("OpenAI returned an empty response")
            return message.content

        tool_calls = []
        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                raise ValueError("OpenAI returned an unsupported custom tool call")
            tool_calls.append(
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
            )

        messages.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": tool_calls,
            }
        )

        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                raise ValueError("OpenAI returned an unsupported custom tool call")

            tool_name = tool_call.function.name
            if tool_name not in AVAILABLE_TOOLS:
                raise ValueError(f"Unknown tool requested by OpenAI: {tool_name}")

            arguments = json.loads(tool_call.function.arguments)
            result = AVAILABLE_TOOLS[tool_name](**arguments)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

    raise ValueError("OpenAI exceeded the tool-call limit")
