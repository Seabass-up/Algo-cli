"""Bounded inference-only recovery for providers without a native retry adapter."""

from __future__ import annotations

from collections.abc import Callable, Generator
import logging
import time
from typing import Any

import httpx
from ollama import ChatResponse, Client, ResponseError

from .chat_protocol import get_attr


RETRY_DELAYS = (1.0, 2.0)
logger = logging.getLogger(__name__)


class EmptyModelResponseError(RuntimeError):
    """A provider returned neither an answer nor an executable tool call."""


class IncompleteStreamError(RuntimeError):
    """The response cannot safely complete a turn or release a tool batch."""


def chat(client: Any, **kwargs: Any) -> Any:
    """Use the same authenticated transport even when SDK validation predates 'max'."""
    if kwargs.get("think") != "max" or not isinstance(client, Client):
        return client.chat(**kwargs)
    from ollama._client import _copy_messages, _copy_tools
    from ollama._types import ChatRequest

    # Validate and serialize everything else exactly as Client.chat does.
    kwargs["messages"] = list(_copy_messages(kwargs["messages"]))
    kwargs["tools"] = list(_copy_tools(kwargs.get("tools")))
    kwargs["think"] = True
    payload = ChatRequest(**kwargs).model_dump(exclude_none=True)
    payload["think"] = "max"
    return client._request(ChatResponse, "POST", "/api/chat", json=payload, stream=True)


def _extension(request: Callable[[str], Any], prefix: str) -> str:
    # Never publish a speculative continuation or accept a new action from it.
    parts: list[str] = []
    size = 0
    stopped = False
    stream = request(prefix)
    try:
        for chunk in stream:
            msg = get_attr(chunk, "message", {})
            if stopped or get_attr(msg, "tool_calls", None):
                raise IncompleteStreamError("Invalid text-only continuation")
            text = get_attr(msg, "content", "") or ""
            size += len(text.encode("utf-8"))
            if size > 65536:
                raise IncompleteStreamError("Continuation exceeded the text budget")
            parts.append(text)
            stopped = get_attr(chunk, "done", None) is True
            reason = get_attr(chunk, "done_reason", None)
            if (stopped and reason not in (None, "stop")) or (not stopped and reason):
                raise IncompleteStreamError("Continuation ended without a clean stop")
    finally:
        close = getattr(stream, "close", None)
        if callable(close):
            close()
    answer = "".join(parts)
    anchor = prefix[-48:]
    tail = answer[len(anchor):]
    if not stopped or not answer.startswith(anchor) or not tail.strip():
        raise IncompleteStreamError("Continuation did not match the interrupted answer")
    return tail


def _retryable(exc: Exception) -> bool:
    return isinstance(exc, (TimeoutError, ConnectionError, httpx.TransportError)) or (
        isinstance(exc, ResponseError) and exc.status_code in {429, 500, 502, 503, 504}
    )


def recover_model_stream(
    request: Callable[[], Any], *, retries: bool = True, continue_text: Callable[[str], Any] | None = None,
) -> Generator[Any, None, None]:
    """Repeat only inference before usable output, never a dispatched tool.

    Providers with native recovery and journaled Agent Blocks opt out. Once any
    answer text or tool call has been delivered, even a timeout is propagated.
    """
    delays = RETRY_DELAYS if retries else ()
    for attempt in range(len(delays) + 1):
        delivered = False
        has_calls = False
        framed = False
        terminal = False
        reason = None
        parts: list[str] = []
        stream = None
        failure: Exception | None = None
        try:
            stream = request()
            for chunk in stream:
                if terminal:
                    raise IncompleteStreamError("Unexpected data after the final provider event")
                done = get_attr(chunk, "done", None)
                reason = get_attr(chunk, "done_reason", None)
                framed |= isinstance(chunk, ChatResponse) or done is not None or bool(reason)
                terminal = done is True
                if reason and not terminal:
                    raise IncompleteStreamError("Provider sent an inconsistent completion marker")
                message = get_attr(chunk, "message", {})
                content = get_attr(message, "content", "") or ""
                has_calls |= bool(get_attr(message, "tool_calls", None))
                delivered |= bool(content.strip()) or has_calls
                if continue_text is not None and content:
                    parts.append(content)
                if terminal:
                    # A final frame is not proof of success until the stream ends cleanly.
                    final = chunk
                    continue
                yield chunk
            if framed and not terminal:
                raise IncompleteStreamError("Ollama stream ended before its final event")
            if terminal and reason == "length" and continue_text and not has_calls and delivered:
                if content:
                    yield {"message": {"content": content}}
                yield {"message": {}, "response_recovery": {"reason": "length"}}
                tail = _extension(continue_text, "".join(parts))
                yield {"message": {"content": tail}, "done": True, "done_reason": "stop"}
                return
            # Ollama marks done_reason as omitempty. A positive done flag
            # is required for framed streams even when the reason is absent.
            if terminal and reason not in (None, "stop", "tool_calls"):
                raise IncompleteStreamError("Ollama output limit reached" if reason == "length"
                                            else "Ollama did not report a clean stop")
            if reason == "tool_calls" and not has_calls:
                raise IncompleteStreamError("Provider ended the turn without the requested tool calls")
            if delivered:
                if terminal:
                    yield final
                return
            failure = EmptyModelResponseError("Model returned no final answer or valid tool call.")
        except Exception as exc:
            if delivered or not _retryable(exc):
                raise
            failure = exc
        finally:
            close = getattr(stream, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:
                    logger.debug("Provider stream close failed", exc_info=True)
        if attempt == len(delays):
            assert failure is not None
            if isinstance(failure, EmptyModelResponseError):
                return
            raise failure
        yield {"message": {}, "model_retry": {
            "attempt": attempt + 1, "max_retries": len(delays),
            "delay_seconds": delays[attempt],
            "reason": "empty_response" if isinstance(failure, EmptyModelResponseError) else "transport_interrupted",
        }}
        time.sleep(delays[attempt])
