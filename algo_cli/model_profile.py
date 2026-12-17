"""Model-aware runtime profiles.

The harness knows each model's parameter size and provider but historically
applied one static set of knobs (num_ctx, temperature, reflection cadence) to
every model. A 4B local model and a 671B cloud model have very different needs:
small models want a tighter window, cooler sampling, and more frequent
reflection; large/cloud models can take a wider window and lighter supervision.

This module derives a :class:`ModelProfile` from model metadata. It only fills
in values the user has NOT explicitly changed from the Config defaults, so an
explicit ``/ctx``, ``/temp``, or ``/thinkevery`` always wins.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from . import model_info as _model_info_module
from .model_routing import resolved_model_provider

# Config-default sentinels. A field still equal to its default is treated as
# "untouched" and therefore eligible for adaptation. Kept in sync with
# config.Config; a mismatch only means adaptation is slightly more conservative.
DEFAULT_NUM_CTX = 8192
DEFAULT_TEMPERATURE = 0.4
DEFAULT_TOOL_THINK_EVERY = 10
# Saved windows that usually came from a previous model's native stamp, not /ctx.
REMOTE_CONTEXT_STAMPS = frozenset(
    {16_384, 32_768, 65_536, 131_072, 262_144, 524_288, 1_000_000, 1_048_576}
)

# Size bands in billions of parameters.
SMALL_MAX_B = 9.0  # <=9B  -> small
MEDIUM_MAX_B = 32.0  # <=32B -> medium; above -> large


@dataclass(frozen=True)
class ModelProfile:
    size_class: str  # "small" | "medium" | "large" | "unknown"
    provider: str  # "local" | "cloud" | "xai" | "chatgpt"
    num_ctx: int
    temperature: float
    tool_think_every: int
    note: str  # short human-readable rationale


def _size_class(size_b: float | None) -> str:
    if size_b is None:
        return "unknown"
    if size_b <= SMALL_MAX_B:
        return "small"
    if size_b <= MEDIUM_MAX_B:
        return "medium"
    return "large"


def _provider(cfg: Any) -> str:
    provider = resolved_model_provider(cfg)
    if provider == "xai":
        return "xai"
    if provider == "chatgpt":
        return "chatgpt"
    return "cloud" if (getattr(cfg, "cloud", False)
                       or _model_info_module.is_cloud_model_name(getattr(cfg, "model", ""))) else "local"


def flash_task_budget(task: str) -> int:
    """Budget the active task, not a permanent change to the user's /ctx setting."""
    if re.search(r"\b(?:extensive research|systematic review|literature review)\b", task, re.I):
        return 524288
    if re.search(r"\b(?:architecture|repository|codebase|whole project)\b", task, re.I):
        return 262144
    if re.search(r"\b(?:debug\w*|regression\w*|multi[- ]file|review|root cause|proof|investigat\w*)\b", task, re.I):
        return 131072
    if task and len(task) < 160 and not re.search(
        r"\b(?:code|coding|test\w*|build|write|edit|fix|implement|file\w*|bug|refactor|run|script|python)\b", task, re.I
    ):
        return 32768
    return 65536


def flash_thinking(cfg: Any, model: str, info: dict[str, Any], budget: int, advice: str = "") -> bool | str:
    levels = info.get("thinking_levels") or []
    requested = cfg.ollama_reasoning_efforts.get(model, "auto")
    if not cfg.show_thinking or requested == "off":
        return False
    if requested != "auto":
        if requested not in levels or requested not in ("low", "high", "medium", "max"):
            raise ValueError("Configured thinking effort unavailable; check /thinking efforts or select auto.")
        return requested
    # A model recommendation cannot raise authority, select max or change a user override.
    level = "high" if budget >= 65536 or advice in ("standard", "deep") else "low"
    return level if level in levels else _model_info_module.supports_thinking(info)


def is_stale_remote_context_stamp(cfg: Any, current_ctx: int, native_ctx: int | None) -> bool:
    """True when a leftover remote native stamp is smaller than the live native window.

    Any window the user set with ``/ctx`` is kept, as are non-catalog values such
    as 12000 saved before that choice was recorded. Local GGUF allocations
    are also kept: only cloud/xAI/ChatGPT stamps are eligible for promotion.
    """
    return (
        getattr(cfg, "num_ctx_explicit", False) is not True
        and (_provider(cfg) in {"xai", "chatgpt"} or getattr(cfg, "cloud", False))
        and isinstance(native_ctx, int)
        and native_ctx > current_ctx > 0
        and current_ctx in REMOTE_CONTEXT_STAMPS
    )


def promote_stale_remote_context(cfg: Any, model_info: dict[str, Any] | None) -> bool:
    """Write the native remote window onto cfg.num_ctx when the saved value is a stamp.

    Does not persist. Callers that want disk updated must ``cfg.save()``.
    """
    # Flash replaces stale stamps with a per-task budget, never a saved native window.
    if _model_info_module.is_flash_cloud(getattr(cfg, "model", "")) and _provider(cfg) == "cloud":
        return False
    current_ctx = int(getattr(cfg, "num_ctx", DEFAULT_NUM_CTX) or DEFAULT_NUM_CTX)
    native_ctx = _model_info_module.get_context_length(model_info or {})
    if not is_stale_remote_context_stamp(cfg, current_ctx, native_ctx):
        return False
    assert native_ctx is not None
    cfg.num_ctx = native_ctx
    return True


def recommend_profile(cfg: Any, model_info: dict[str, Any] | None) -> ModelProfile:
    """Compute a recommended profile for the active model.

    The recommendation is bounded by the model's real native context window
    when known, so we never recommend a window the model cannot serve.
    """
    info = model_info or {}
    size_b = _model_info_module.parameter_size_billions(info)
    size_class = _size_class(size_b)
    provider = _provider(cfg)
    native_ctx = _model_info_module.get_context_length(info)

    # Baseline recommendations by size class. Native context is a ceiling, not
    # a default allocation: requesting a 128K-1M window for a short task wastes
    # KV-cache memory and can sharply increase local prefill latency. Explicit
    # /ctx user overrides still opt into wider windows in effective_params().
    if size_class == "small":
        num_ctx, temperature, think_every = 8192, 0.3, 6
        note = "small model: tight fallback window, cooler sampling, frequent reflection"
    elif size_class == "medium":
        num_ctx, temperature, think_every = 16384, 0.4, 10
        note = "medium model: standard fallback window and supervision"
    elif size_class == "large":
        num_ctx, temperature, think_every = 32768, 0.5, 14
        note = "large model: wider fallback window, lighter supervision"
    else:  # unknown
        # Remote models often report no size; assume capable but be moderate.
        if provider in {"cloud", "xai", "chatgpt"}:
            num_ctx, temperature, think_every = 32768, 0.4, 12
            note = "unknown-size remote model: moderate-wide fallback window"
        else:
            num_ctx, temperature, think_every = DEFAULT_NUM_CTX, DEFAULT_TEMPERATURE, DEFAULT_TOOL_THINK_EVERY
            note = "unknown model: conservative fallback defaults"

    if isinstance(native_ctx, int) and native_ctx > 0:
        if provider == "cloud" and _model_info_module.is_flash_cloud(getattr(cfg, "model", "")):
            num_ctx = min(native_ctx, getattr(cfg, "_flash_task_budget", 65536))
            note = "Ollama Cloud: task budget capped by native context"
        elif provider == "local":
            num_ctx = min(num_ctx, native_ctx)
            note = f"{note}; local allocation capped by native context"
        else:
            num_ctx = native_ctx
            note = f"{note}; remote native context"

    return ModelProfile(
        size_class=size_class,
        provider=provider,
        num_ctx=num_ctx,
        temperature=temperature,
        tool_think_every=think_every,
        note=note,
    )


@dataclass(frozen=True)
class EffectiveParams:
    """The values to actually use this turn, after honoring user overrides."""

    num_ctx: int
    temperature: float
    tool_think_every: int
    adapted_fields: tuple[str, ...]


def effective_params(cfg: Any, model_info: dict[str, Any] | None) -> EffectiveParams:
    """Resolve per-turn params: user overrides win, else the model profile.

    A Config field still equal to its default is considered untouched and is
    replaced by the profile recommendation. Any field the user changed via
    ``/ctx``, ``/temp``, or ``/thinkevery`` is preserved exactly.
    """
    profile = recommend_profile(cfg, model_info)
    adapted: list[str] = []

    current_ctx = int(getattr(cfg, "num_ctx", DEFAULT_NUM_CTX) or DEFAULT_NUM_CTX)
    native_ctx = _model_info_module.get_context_length(model_info or {})
    stale_remote_stamp = is_stale_remote_context_stamp(cfg, current_ctx, native_ctx)
    # `/ctx 8192` is an explicit choice even though it equals the default value;
    # num_ctx_explicit is what distinguishes it from an untouched field.
    ctx_untouched = current_ctx == DEFAULT_NUM_CTX and getattr(cfg, "num_ctx_explicit", False) is not True
    if ctx_untouched or stale_remote_stamp:
        num_ctx = profile.num_ctx
        if num_ctx != current_ctx:
            adapted.append("num_ctx")
    else:
        num_ctx = current_ctx

    if float(getattr(cfg, "temperature", DEFAULT_TEMPERATURE)) == DEFAULT_TEMPERATURE:
        temperature = profile.temperature
        if temperature != DEFAULT_TEMPERATURE:
            adapted.append("temperature")
    else:
        temperature = float(cfg.temperature)

    if int(getattr(cfg, "tool_think_every", DEFAULT_TOOL_THINK_EVERY)) == DEFAULT_TOOL_THINK_EVERY:
        think_every = profile.tool_think_every
        if think_every != DEFAULT_TOOL_THINK_EVERY:
            adapted.append("tool_think_every")
    else:
        think_every = int(cfg.tool_think_every)

    return EffectiveParams(
        num_ctx=max(1, num_ctx),
        temperature=temperature,
        tool_think_every=max(1, think_every),
        adapted_fields=tuple(adapted),
    )
