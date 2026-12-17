from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed, wait as futures_wait
from contextvars import copy_context
from dataclasses import dataclass
from html import escape
import importlib
import json
import logging
import os
import shutil
import shlex
import subprocess
import sys
import time
from typing import Any, Iterator
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from ollama import Client
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.shortcuts import CompleteStyle
from prompt_toolkit.styles import Style
from rich import box
from rich.table import Table
from rich.text import Text

from .config import (
    CONFIG_DIR,
    Config,
    LegacyMigrationError,
    PROMPT_HISTORY_FILE,
    load_runtime_env,
    has_legacy_data,
    perform_legacy_migration,
    get_legacy_backup_dir,
    load_legacy_migration_receipt,
    migrate_legacy_sidecar_files,
    NEW_ENV_PREFIX,
    OLD_ENV_PREFIX,
    _atomic_write_text,
    code_rag_consent_granted,
    protected_memory_selected_for_persistence,
)
from . import agent_blocks  # noqa: F401 — tests patch main.agent_blocks
from . import agent_context
from . import git_evidence  # noqa: F401 — tests patch main.git_evidence
from . import harness
from . import identity
from . import code_rag  # noqa: F401 - rejection-only compatibility for old callers
from . import execution_guardrails
from . import model_info as _model_info_module
from . import model_profile
from . import model_stream
from . import tool_progress
from . import nathan_provider_protocol
from . import julia_memory_runtime as memory_runtime
from . import reasoning_bridge
from . import reconciliation
from . import ada_task_ledger as task_ledger
from . import skills
from . import task_router  # noqa: F401 — tests use main.task_router
from . import verify as _verify_module
from . import xai_auth
from . import chatgpt_auth
from . import chatgpt_client
from . import google_workspace_auth
from . import google_workspace
from . import x_account
from . import updater
from .display import (
    compact_path,
    _format_bytes,
    console,
    current_theme_name,
    show_error,
    show_banner,
    show_status_footer,
    show_info,
    start_streaming_response,
    show_stream_text,
    show_thinking_text,
    finish_thinking_block,
    show_tool_call,
    show_tool_result,  # noqa: F401 - compatibility surface for callers and tests
    show_session_overview,  # noqa: F401 — re-exported for slash_dispatch (m.show_session_overview)
    finish_streaming_response,
    theme_colors,
    set_theme,
    json_sink,
    profile_colors,
    prompt_color_depth,
    refresh_color_profile,
)
from .ui.tokens import prompt_toolkit_styles
from . import tools as tools_module
from .chat_protocol import (
    collapse_tool_history_for_gemini,
    get_attr,
    normalize_tool_call,
    serialize_tool_call,  # noqa: F401 - compatibility helper
)
from .model_routing import (
    effective_runtime_host,  # noqa: F401 — re-exported for tests and oneshot callers
    runtime_mode_label,  # noqa: F401 — re-exported for slash/dashboard callers
    is_cloud_model_name,
    is_embedding_model_name,
    is_vision_model_name,
    require_cloud_api_key,  # noqa: F401
    routes_to_chatgpt,
    routes_to_xai,
    uses_ollama_cloud,  # noqa: F401
)
from .theodore_runtime_services import (
    SERVER_READY_CACHE,
    client_for_model,  # noqa: F401 — re-exported for tests
    create_client,
    host_is_local,
    ollama_server_ready,
    start_local_ollama_host,
    start_ollama_server,
    start_supplemental_gateway,
)
from .theodore_runtime_qos import order_tool_batch_by_qos
from .dorothy_perf_telemetry import (
    flush_perf_records,
    log_embed_perf,  # noqa: F401 - historical telemetry compatibility; no active embedding path
    record_chat_metrics,
    record_perf_event,
)
from .nathan_runtime import (
    MAX_COMPLETION_RECOVERY_ROUNDS,
    ask_approval,
    begin_tool_turn,
    completion_recovery_prompt,
    end_tool_turn,
    reflection_checkpoint,
    run_tool,
    show_typed_tool_result,
    run_args_preview as _run_args_preview,
    tool_attempt_signature,
    tool_result_message,
    tool_runtime_args,
)
from .james_dispatch import (
    DispatchCancellation,
    DispatchDependencies,
    DispatchInterrupted,
    DispatchResult,
    TRUSTED_ADAPTER_ACTIONS,
    batch_policy_ceiling_codes,
    default_dispatch_dependencies,
    dispatch_action,
)
from .arthur_outcomes import OutcomeStatus
from .marcus_authority import ConfirmationMode, EffectClass, IdempotencyClass
from .samuel_policy_engine import resolve_action
from .tool_context import select_tools_for_prompt
from .tool_schema import estimate_tool_schema_tokens, provider_tools
from .oliver_slash_dispatch import (
    SLASH_COMMANDS,
    SlashCommandCompleter,
    handle_command,
    unknown_command_message,
)
from .agent_pipeline import (  # noqa: F401
    _session_pipeline_blocks,
    AgentRunResult,
    MAX_RECOVERY_IMPLEMENT_ITERATIONS,
    RECOVERABLE_IMPLEMENT_CODES,
    agent_execution_active,
    agent_usage_text,
    capture_optional_mutation_audit,
    clear_session_pipeline_blocks,
    enforce_required_change_contract,
    execute_agent_command,
    maybe_show_route_suggestion,
    parse_agent_invocation_checked,
    parse_agent_invocation,
    parse_agent_team_invocation,
    recovery_plan_block,
    resolve_agent_workspace,
    resolve_pipeline_for_cli,
    retry_implementation_block,
    run_agent_block,
    run_agent_pipeline,
    run_agent_team,
    session_pipeline_blocks,
    should_recover_implementation,
    show_agent_thread,
    show_agent_threads,
    show_task_route,
)
from .context_budget import (
    CONTEXT_COMPACT_THRESHOLD,
    CONTEXT_KEEP_MESSAGES,
    FOOTER_METRICS_FRESHNESS_SECONDS,
    OptionalContextBlock,
    build_system_prompt,
    context_status,
    estimate_context_usage,  # noqa: F401
    estimate_message_tokens,  # noqa: F401
    estimate_text_tokens,  # noqa: F401
    estimate_usage_with_system_prompt,
    fit_optional_context_blocks,
    invalidate_context_usage_cache,
    maybe_compact_context,
    prune_stale_tool_messages,
    rebuild_context_summary,
    summarize_message_batch,  # noqa: F401
)
from .context_budget import _last_chat_token_usage as _last_chat_token_usage_for
from .context_budget import _tool_call_id  # noqa: F401
from . import small_context


def _last_chat_token_usage() -> int | None:
    return _last_chat_token_usage_for(RUNTIME_STATUS)


ALL_TOOLS = tools_module.ALL_TOOLS
TOOL_MAP = tools_module.TOOL_MAP
logger = logging.getLogger(__name__)

# ---------- Cognitive Stack ----------
# Keep runtime engines package-local. The OpenClaw workspace is an R&D sandbox,
# not a stable import surface for this CLI.
try:
    from .intuition_engine import IntuitionEngine as _IntuitionEngineCls
except ImportError:
    _IntuitionEngineCls = None  # type: ignore[assignment,misc]


def _make_engine(cls: type | None) -> Any:
    if cls is None:
        logger.debug("Cognitive engine class is unavailable.")
        return None
    try:
        instance = cls()
        logger.debug("Cognitive engine %s initialized.", cls.__name__)
        return instance
    except Exception as exc:
        logger.debug("Cognitive engine %s unavailable: %s", cls.__name__, exc)
        return None


_INTUITION_UNINITIALIZED = object()
_intuition_engine: Any = _INTUITION_UNINITIALIZED


def _discard_plaintext_intuition_engine() -> None:
    """Best-effort release of cached plaintext before dropping Intuition.

    Python cannot guarantee zeroization of immutable objects.  Clearing the
    engine's own mutable containers and instance dictionary nevertheless
    releases the references Algo CLI controls before the authority changes.
    """

    global _intuition_engine
    engine = _intuition_engine
    if engine is _INTUITION_UNINITIALIZED:
        return
    try:
        state = vars(engine)
    except TypeError:
        state = None
    if isinstance(state, dict):
        for value in tuple(state.values()):
            if type(value) is dict:
                value.clear()
            elif type(value) is list:
                value.clear()
            elif type(value) is set:
                value.clear()
            elif type(value) is bytearray:
                value.clear()
        state.clear()
    _intuition_engine = _INTUITION_UNINITIALIZED


def _intuition_engine_for(cfg: Config) -> Any:
    _discard_plaintext_intuition_engine()
    return None


def _drop_plaintext_intuition_if_protected(cfg: Config) -> None:
    """Discard a previously loaded Intuition engine under Continuum."""

    global _intuition_engine
    from .continuum_memory import selected

    if selected(cfg):
        _discard_plaintext_intuition_engine()


def _scaffold_plaintext_identity_if_allowed(cfg: Config) -> list[Path]:
    """Create legacy identity files only without protected continuity."""

    from .continuum_memory import selected

    if selected(cfg):
        return []
    return identity.scaffold_if_needed()


def _changed_plaintext_identity_files(*, protected: bool) -> list[Path]:
    """Avoid even local identity metadata access under protected authority."""

    return [] if protected else identity.detect_changes()


CLOUD_MODEL_CHOICES = [
    "glm-4.6:cloud",
    "glm-5.1:cloud",
    "glm-5.2:cloud",
    "gpt-oss:20b-cloud",
    "gpt-oss:120b-cloud",
    "qwen3-coder:480b-cloud",
    "qwen3:235b-cloud",
    "qwen3-vl:235b-cloud",
    "minimax-m3:cloud",
    "deepseek-v3.1:671b-cloud",
    "deepseek-v4-flash:cloud",
    "deepseek-v4-pro:cloud",
    "deepseek-v4.1-flash:cloud",
]
# xAI Grok models route through xAI's documented API-key authentication.  These
# are fallback names when an explicitly requested model-list check is unavailable.
XAI_MODEL_CHOICES = [
    "grok-4.3",
    "grok-4.20-0309-reasoning",
    "grok-4.20-0309-non-reasoning",
    "grok-4.20-multi-agent-0309",
]
# ChatGPT/Codex models routed via subscription OAuth. These are fallback names
# for the picker because ChatGPT OAuth tokens can be valid for Codex while
# api.openai.com model listing is unavailable or missing model.request scope.
CHATGPT_MODEL_CHOICES = [
    "gpt-6-astra",
    "gpt-5.6-sol",
    "gpt-5.6-terra",
    "gpt-5.6-luna",
    "gpt-5.5",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.3-codex-spark",
    "gpt-5.1-codex",
]
MAINTENANCE_CLOUD_MODEL = "glm-5.1:cloud"

ATTEMPT_PROMPT_LIMIT = 24
LOCAL_MODEL_LIST_TTL_SECONDS = 60.0  # increased: avoid re-querying Ollama after every generation
LOCAL_MODEL_LIST_TIMEOUT_SECONDS = 5.0  # a stalled server must not freeze the prompt or the model picker

RUNTIME_STATUS: dict[str, Any] = {}
LOCAL_MODEL_CACHE: dict[str, tuple[float, list[str]]] = {}


def sanitize_prompt_text(text: str) -> str:
    """Remove lone surrogate code points before history or tool writes."""
    if not text:
        return text
    return text.encode("utf-8", "surrogatepass").decode("utf-8", "replace")


PROMPT_HISTORY_MAX_ENTRIES = 500
PROMPT_HISTORY_MAX_BYTES = 2 * 1024 * 1024
PROMPT_HISTORY_MAX_ENTRY_CHARS = 100_000
PROMPT_HISTORY_COMPACT_EVERY = 32


class SafeFileHistory(FileHistory):
    """Wrap prompt_toolkit FileHistory so invalid surrogate text never gets persisted."""

    def __init__(self, path: str, *, cfg: Config | None = None) -> None:
        history_path = Path(path)
        history_path.parent.mkdir(parents=True, exist_ok=True)
        if history_path.is_symlink():
            raise OSError("prompt history path must not be a symlink")
        if os.name == "posix":
            os.chmod(history_path.parent, 0o700)
            if history_path.exists():
                os.chmod(history_path, 0o600)
        self._protected_memory = bool(cfg is not None and protected_memory_selected_for_persistence(cfg))
        self._stores_since_compaction = 0
        super().__init__(path)
        if self._protected_memory and history_path.exists():
            self._purge_protected_history()

    @staticmethod
    def _protected_history_command(value: str) -> bool:
        text = str(value or "").strip()
        if not text.startswith("/"):
            return False
        parts = text.split(maxsplit=2)
        root = parts[0].casefold()
        if root in {
            "/remember",
            "/memories",
            "/forget",
            "/lesson",
            "/agent",
            "/goal",
        }:
            return True
        if root == "/intuition":
            subcommand = parts[1].casefold() if len(parts) > 1 else ""
            return subcommand == "add"
        if root != "/memory":
            return False
        subcommand = parts[1].casefold() if len(parts) > 1 else ""
        return subcommand not in {"help", "?"}

    def _project_history_entry(self, value: str) -> str | None:
        safe = sanitize_prompt_text(value)[:PROMPT_HISTORY_MAX_ENTRY_CHARS]
        if self._protected_memory and self._protected_history_command(safe):
            return None
        return safe

    def _purge_protected_history(self) -> None:
        path = Path(str(self.filename))
        try:
            if path.stat().st_size > PROMPT_HISTORY_MAX_BYTES:
                newest: list[str] = []
            else:
                newest = [item for item in self.load_history_strings() if not self._protected_history_command(item)][
                    :PROMPT_HISTORY_MAX_ENTRIES
                ]
        except OSError:
            newest = []
        payload = "".join(self._history_block(item.replace("\r", "")) for item in reversed(newest))
        _atomic_write_text(path, payload)
        if os.name == "posix":
            os.chmod(path, 0o600)
        self._loaded_strings = list(newest)

    def store_string(self, string: str) -> None:
        safe = self._project_history_entry(string)
        if safe is None:
            return
        super().store_string(safe)
        path = Path(str(self.filename))
        if os.name == "posix":
            os.chmod(path, 0o600)
        self._stores_since_compaction += 1
        try:
            oversized = path.stat().st_size > PROMPT_HISTORY_MAX_BYTES
        except OSError:
            oversized = False
        if oversized or self._stores_since_compaction >= PROMPT_HISTORY_COMPACT_EVERY:
            self._compact_private_history()

    def append_string(self, string: str) -> None:
        safe = self._project_history_entry(string)
        if safe is None:
            return
        super().append_string(safe)

    @staticmethod
    def _history_block(value: str) -> str:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        lines = "".join(f"+{line}\n" for line in value.split("\n"))
        return f"\n# {timestamp}\n{lines}"

    def _compact_private_history(self) -> None:
        newest = list(self.load_history_strings())
        kept_newest: list[str] = []
        retained_bytes = 0
        for loaded_item in newest[:PROMPT_HISTORY_MAX_ENTRIES]:
            # prompt_toolkit's history reader can retain carriage returns from
            # files written in Windows text mode.  Do not compound them on each
            # bounded-history rewrite.
            item = loaded_item.replace("\r", "")
            block = self._history_block(item)
            block_bytes = len(block.encode("utf-8"))
            if retained_bytes + block_bytes > PROMPT_HISTORY_MAX_BYTES:
                break
            kept_newest.append(item)
            retained_bytes += block_bytes
        payload = "".join(self._history_block(item) for item in reversed(kept_newest))
        _atomic_write_text(Path(str(self.filename)), payload)
        if os.name == "posix":
            os.chmod(self.filename, 0o600)
        self._loaded_strings = list(kept_newest)
        self._stores_since_compaction = 0


def _chip(label: str, value: str, *, fg: str, bg: str, value_fg: str) -> str:
    del bg
    return f'<style fg="{fg}"><b>{escape(label)}</b></style><style fg="{value_fg}"> {escape(value)}</style>'


_LAST_REFRESH_TIME: float = 0.0
_REFRESH_MIN_INTERVAL_S: float = 2.0  # Skip redundant refresh within this window


def refresh_runtime_status(cfg: Config, client: Any | None = None, *, force: bool = False) -> None:
    """Update the runtime status dict used by the toolbar and status footer.

    Skips redundant refreshes within _REFRESH_MIN_INTERVAL_S unless force=True.
    """
    global _LAST_REFRESH_TIME, _MODEL_LISTING_OBSERVE_ONLY
    now = time.monotonic()
    if not force and (now - _LAST_REFRESH_TIME) < _REFRESH_MIN_INTERVAL_S:
        return
    _LAST_REFRESH_TIME = now
    model_info = _model_info_module.resolve_model_info(cfg, client)
    from .continuum_memory import ContinuumMemoryError

    context_error = ""
    try:
        used, total, remaining, runtime_cap, native_ctx = context_status(cfg, client=client, model_info=model_info)
    except ContinuumMemoryError as exc:
        # A display estimate cannot terminate the REPL. Model prompt assembly
        # still requires independently retrieved and verified memory context.
        used, total, remaining = 0, 0, 0
        runtime_cap, native_ctx = _model_info_module.effective_context_limits(cfg, model_info)
        context_error = exc.reason_code
    if total > 0:
        pct_left = int((remaining / total) * 100)
        context = f"{used}/{total} ({pct_left}% left)"
    else:
        pct_left = None
        context = "unknown"
    last_metrics = RUNTIME_STATUS.get("last_metrics")
    RUNTIME_STATUS.clear()
    local_models: list[str] = []
    is_xai = routes_to_xai(cfg)
    is_chatgpt = routes_to_chatgpt(cfg)
    if not cfg.cloud and not is_xai and not is_chatgpt:
        _MODEL_LISTING_OBSERVE_ONLY = True
        try:
            local_models = local_model_names(cfg)
        finally:
            _MODEL_LISTING_OBSERVE_ONLY = False
    if is_xai:
        mode = "xai"
    elif is_chatgpt:
        mode = "chatgpt"
    elif cfg.cloud:
        mode = "cloud"
    else:
        mode = "local"
    from . import session_mode

    RUNTIME_STATUS.update(
        {
            "context": context,
            "context_error": context_error,
            "context_used": used,
            "context_total": total,
            "context_native": native_ctx,
            "context_runtime_cap": runtime_cap,
            "context_pct_left": pct_left,
            "model_info": model_info,
            "local_models": local_models,
            "cwd": compact_path(cfg.cwd, 32),
            "theme": cfg.theme,
            "model": cfg.model,
            "mode": mode,
            "auto_mode": cfg.auto_approve_active,
            "safe_mode": cfg.safe_mode,
            "tool_think_every": max(1, int(cfg.tool_think_every)),
            "max_tool_iterations": session_mode.work_iteration_label(cfg),
            "memory_count": len(cfg.memories),
        }
    )
    if last_metrics is not None:
        RUNTIME_STATUS["last_metrics"] = last_metrics

    from . import sticky_status

    sticky_status.refresh()


def _ftr_chip(text: str, role: str) -> str:
    # role is a footer class from algo_cli.ui.tokens.prompt_toolkit_styles, e.g. "footer.muted".
    return f"<{role}>{escape(text)}</{role}>"


_FTR_SEP = "<footer.sep> · </footer.sep>"


def _format_short_count(value: Any) -> str:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return "?"
    if n >= 1_000_000:
        formatted = f"{n / 1_000_000:.1f}M"
        return formatted.replace(".0M", "M")
    if n >= 1000:
        formatted = f"{n / 1000:.1f}k"
        return formatted.replace(".0k", "k")
    return str(n)


def _connectivity_dot(cfg: Config) -> str:
    if routes_to_xai(cfg) or routes_to_chatgpt(cfg) or cfg.cloud:
        role = "footer.info"
    else:
        cached = SERVER_READY_CACHE.get(cfg.host)
        if cached and cached[1]:
            role = "footer.ok"
        elif cached:
            role = "footer.alert"
        else:
            role = "footer.muted"
    return _ftr_chip("●", role)


def _context_chip() -> str:
    if RUNTIME_STATUS.get("context_error"):
        return _ftr_chip("ctx unavailable", "footer.alert")
    used = RUNTIME_STATUS.get("context_used")
    total = RUNTIME_STATUS.get("context_total")
    native = RUNTIME_STATUS.get("context_native")
    runtime_cap = RUNTIME_STATUS.get("context_runtime_cap")
    pct_left = RUNTIME_STATUS.get("context_pct_left")
    if not total or pct_left is None:
        return _ftr_chip("▣ ctx ?", "footer.muted")
    if pct_left >= 50:
        role = "footer.muted"
        warn = ""
    elif pct_left >= 20:
        role = "footer.caution"
        warn = ""
    else:
        role = "footer.alert"
        warn = " ⚠"
    body = f"▣ {_format_short_count(used)}/{_format_short_count(total)} {pct_left}%{warn}"
    if (
        isinstance(native, int)
        and native > 0
        and isinstance(runtime_cap, int)
        and runtime_cap > 0
        and native > runtime_cap
    ):
        body += f" · cap {_format_short_count(runtime_cap)}"
    return _ftr_chip(body, role)


def _token_rate_chip() -> str | None:
    metrics = RUNTIME_STATUS.get("last_metrics") or {}
    if not isinstance(metrics, dict):
        return None
    timestamp = metrics.get("timestamp")
    if not timestamp or (time.time() - float(timestamp)) > FOOTER_METRICS_FRESHNESS_SECONDS:
        return None
    eval_count = metrics.get("eval_count")
    eval_duration = metrics.get("eval_duration")
    try:
        count = float(eval_count or 0)
        duration_s = float(eval_duration or 0) / 1_000_000_000.0
    except (TypeError, ValueError):
        return None
    if count <= 0 or duration_s <= 0:
        return None
    rate = count / duration_s
    return _ftr_chip(f"{rate:.0f} tok/s", "footer.info")


def build_status_toolbar(cfg: Config):
    sep = _FTR_SEP
    parts: list[str] = []

    parts.append(" ")
    parts.append(_connectivity_dot(cfg))
    parts.append(" ")
    parts.append(_ftr_chip(RUNTIME_STATUS.get("model", cfg.model), "footer.model"))
    parts.append(sep)
    mode = RUNTIME_STATUS.get("mode", "local")
    parts.append(_ftr_chip(mode, "footer.info" if mode in {"cloud", "xai", "chatgpt"} else "footer.muted"))
    parts.append(sep)
    parts.append(_context_chip())

    from . import session_mode as _session_mode

    tool_max = RUNTIME_STATUS.get("max_tool_iterations", _session_mode.work_iteration_label(cfg))
    reflect = RUNTIME_STATUS.get("tool_think_every", max(1, int(cfg.tool_think_every)))
    parts.append(sep)
    parts.append(_ftr_chip(f"tools {tool_max}", "footer.muted"))
    parts.append(" ")
    parts.append(_ftr_chip(f"reflect {reflect}", "footer.muted"))

    rate_chip = _token_rate_chip()
    if rate_chip:
        parts.append(sep)
        parts.append(rate_chip)

    # Safety flags come straight from cfg: RUNTIME_STATUS is throttled and can lag a toggle.
    if not cfg.safe_mode:
        parts.append(sep)
        parts.append(_ftr_chip("safe off", "footer.danger"))

    if cfg.auto_approve_active:
        parts.append(sep)
        parts.append(_ftr_chip("auto on", "footer.warn"))

    parts.append(" ")
    return HTML("".join(parts))


def format_status_toolbar_plain(cfg: Config) -> str:
    """Plain-text twin of build_status_toolbar for the generation sticky footer."""
    parts: list[str] = []
    if routes_to_xai(cfg) or routes_to_chatgpt(cfg) or cfg.cloud:
        parts.append("●")
    else:
        cached = SERVER_READY_CACHE.get(cfg.host)
        if cached and cached[1]:
            parts.append("●")
        elif cached:
            parts.append("○")
        else:
            parts.append("·")

    parts.append(str(RUNTIME_STATUS.get("model", cfg.model)))
    parts.append(str(RUNTIME_STATUS.get("mode", "local")))

    used = RUNTIME_STATUS.get("context_used")
    total = RUNTIME_STATUS.get("context_total")
    pct_left = RUNTIME_STATUS.get("context_pct_left")
    if not total or pct_left is None:
        parts.append("▣ ctx ?")
    else:
        warn = " ⚠" if int(pct_left) < 20 else ""
        context = f"▣ {_format_short_count(used)}/{_format_short_count(total)} {pct_left}%{warn}"
        native = RUNTIME_STATUS.get("context_native")
        runtime_cap = RUNTIME_STATUS.get("context_runtime_cap")
        if (
            isinstance(native, int)
            and native > 0
            and isinstance(runtime_cap, int)
            and runtime_cap > 0
            and native > runtime_cap
        ):
            context += f" · cap {_format_short_count(runtime_cap)}"
        parts.append(context)

    tool_max = RUNTIME_STATUS.get(
        "max_tool_iterations", max(1, int(cfg.max_tool_iterations))
    )
    reflect = RUNTIME_STATUS.get("tool_think_every", max(1, int(cfg.tool_think_every)))
    parts.append(f"tools {tool_max}")
    parts.append(f"reflect {reflect}")

    metrics = RUNTIME_STATUS.get("last_metrics") or {}
    if isinstance(metrics, dict):
        timestamp = metrics.get("timestamp")
        if timestamp and (time.time() - float(timestamp)) <= FOOTER_METRICS_FRESHNESS_SECONDS:
            try:
                count = float(metrics.get("eval_count") or 0)
                duration_s = float(metrics.get("eval_duration") or 0) / 1_000_000_000.0
                if count > 0 and duration_s > 0:
                    parts.append(f"{count / duration_s:.0f} tok/s")
            except (TypeError, ValueError):
                pass

    if not cfg.safe_mode:
        parts.append("safe off")
    if cfg.auto_approve_active:
        parts.append("auto on")

    return " · ".join(parts)


def build_prompt_style(palette: dict[str, str]) -> Style:
    # The session renders at the console's colour profile: 16-colour and NO_COLOR
    # terminals get the ANSI or attribute-only palette instead of quantised hex.
    return Style.from_dict(prompt_toolkit_styles(profile_colors(palette)))


def apply_theme(cfg: Config, session: Any | None, name: str | None = None) -> str:
    """Switch Rich and prompt_toolkit to one theme; /theme and /reload both use this.

    Raises ValueError for an unknown name, leaving the current theme in place.
    """
    cfg.theme = set_theme(name or cfg.theme)
    if session is not None:
        try:
            session.style = build_prompt_style(theme_colors(cfg.theme))
        except Exception:
            pass
        invalidate_prompt_toolbar(session)
    return cfg.theme


PROMPT_EXIT_CONFIRM_WINDOW_S = 2.0


def prompt_interrupt_action(buffer_text: str, now: float, last_empty_interrupt: float | None) -> str:
    """Decide what Ctrl+C at the input prompt does: "clear", "hint" or "exit"."""
    if buffer_text.strip():
        return "clear"
    if last_empty_interrupt is not None and now - last_empty_interrupt <= PROMPT_EXIT_CONFIRM_WINDOW_S:
        return "exit"
    return "hint"


def _prompt_buffer_text(session: Any | None) -> str:
    # prompt_toolkit resets the buffer only when the next prompt starts, so the
    # interrupted text is still readable here.
    try:
        return str(session.default_buffer.text) if session is not None else ""
    except Exception:
        return ""


@dataclass
class PromptInterruptState:
    last_empty_interrupt: float | None = None


def read_repl_input(session: Any | None, state: PromptInterruptState) -> str | None:
    """Read one REPL line. Returns None to exit, "" when Ctrl+C only cleared or warned."""
    try:
        text = (
            session.prompt(" ❯ ", complete_style=CompleteStyle.MULTI_COLUMN) if session else input(" ❯ ")
        ).strip()
    except EOFError:
        return None
    except KeyboardInterrupt:
        now = time.monotonic()
        action = prompt_interrupt_action(_prompt_buffer_text(session), now, state.last_empty_interrupt)
        if action == "exit":
            return None
        if action == "hint":
            state.last_empty_interrupt = now
            console.print("[muted]Press Ctrl+C again or Ctrl+D to exit.[/]")
        else:
            state.last_empty_interrupt = None
        return ""
    state.last_empty_interrupt = None
    return text


def invalidate_prompt_toolbar(session: Any | None) -> None:
    """Repaint the persistent footer after context/metrics change."""
    from . import sticky_status

    sticky_status.refresh()
    if session is None:
        return
    try:
        app = session.app
        if app is not None:
            app.invalidate()
    except Exception:
        pass


def build_status_rprompt(cfg: Config):
    sep = _FTR_SEP
    cwd = compact_path(cfg.cwd, 32)
    theme_name = cfg.theme
    memory_count = len(cfg.memories)
    from . import session_mode

    mode_label = session_mode.active_mode(cfg)
    parts = [
        _ftr_chip(cwd, "footer.muted"),
        sep,
        _ftr_chip(mode_label, "footer.info" if mode_label == "publish" else "footer.muted"),
        sep,
        _ftr_chip(f"mem {memory_count}", "footer.text"),
        sep,
        _ftr_chip(theme_name, "footer.theme"),
    ]
    return HTML("".join(parts))


def default_embedding_model(cfg: Config, local_names: list[str] | None = None) -> str:
    if cfg.model and is_embedding_model_name(cfg.model) and cfg.model.lower() not in harness.DEPRECATED_EMBED_MODELS:
        return cfg.model
    preferred = harness.resolve_embed_model(cfg)
    base = preferred.split(":", 1)[0]
    local = local_names if local_names is not None else local_model_names(cfg)
    if any(name.startswith(base) for name in local):
        return preferred
    for candidate in (
        preferred,
        "qwen3-embedding",
        "embeddinggemma",
        "paraphrase-multilingual:latest",
        "nomic-embed-text",
    ):
        cand_base = candidate.split(":", 1)[0]
        if any(name.startswith(cand_base) for name in local):
            return candidate
    return preferred


def default_vision_model(cfg: Config) -> str:
    return cfg.model if is_vision_model_name(cfg.model) else "gemma3"


def resolve_multimodal_model(
    cfg: Config,
    *,
    explicit_model: str | None,
    available: list[str],
    predicate,
    fallback: str,
    install_hint: str,
    missing_hint: str,
) -> str | None:
    if explicit_model:
        if explicit_model in available:
            return explicit_model
        show_error(install_hint)
        return None
    match = next((name for name in available if predicate(name)), "")
    if match:
        return match
    if fallback and fallback in available:
        return fallback
    if available:
        show_error(missing_hint)
    else:
        show_error("No local models are available yet. Use /models or pull a compatible model first.")
    return None


def handle_embed_command(arg: str, cfg: Config, client: Client) -> None:
    show_error("Embedding commands are retired. Use native Continuum memory and lexical harness search.")


def handle_vision_command(arg: str, cfg: Config, client: Client, *, user_initiated: bool = False) -> None:
    parser = argparse.ArgumentParser(prog="/vision", add_help=False, exit_on_error=False, allow_abbrev=False)
    parser.add_argument("--allow-cloud", action="store_true")
    parser.add_argument("--model", default=None)
    parser.add_argument("--prompt", default=None)
    parser.add_argument("image", nargs="?")
    parser.add_argument("question", nargs="*")
    try:
        ns = parser.parse_args(shlex.split(arg))
    except (ValueError, argparse.ArgumentError, SystemExit):
        show_error("Usage: /vision [--allow-cloud] [--model MODEL] [--prompt TEXT] IMAGE [QUESTION]")
        return

    image_path = ns.image
    if not image_path:
        show_error("Usage: /vision [--allow-cloud] [--model MODEL] [--prompt TEXT] IMAGE [QUESTION]")
        return
    prompt = ns.prompt or " ".join(ns.question).strip() or "What is in this image? Be concise."
    from .irene_memory_path_policy import protected_tool_policy_error

    blocked = protected_tool_policy_error("vision_describe", {"image_path": image_path}, cfg)
    if blocked:
        show_error(blocked)
        return
    remote_image = ns.allow_cloud and user_initiated
    vision_host = cfg.host
    if not remote_image:
        try:
            vision_host = tools_module._gateway_upstream_host(cfg.host)
        except ValueError:
            show_error("Remote vision requires direct confirmation: /vision --allow-cloud --model MODEL IMAGE")
            return
    if (ns.allow_cloud or is_cloud_model_name(ns.model or "")) and not remote_image:
        show_error("Cloud vision requires direct confirmation: /vision --allow-cloud --model MODEL IMAGE")
        return
    available = local_model_names(cfg)
    if not remote_image:
        available = [name for name in available if not is_cloud_model_name(name)]
    preferred = ns.model or cfg.model
    if remote_image and preferred not in available:
        show_error("Selected model unavailable; no image was sent.")
        return
    if preferred in available:
        info = _model_info_module.load_model_info(preferred) or {}
        if not info and (preferred == cfg.model or ns.model):
            info = _model_info_module.fetch_model_info(Client(host=cfg.host), preferred)
        if info.get("supports_vision") is True:
            ns.model = preferred
        elif remote_image:
            show_error("The selected cloud model did not advertise image support; no image was sent.")
            return
    model = resolve_multimodal_model(
        cfg,
        explicit_model=ns.model,
        available=available,
        predicate=lambda name: not is_cloud_model_name(name) and is_vision_model_name(name),
        fallback=default_vision_model(cfg),
        install_hint="That vision model is not installed locally. Use /models and pick one like gemma3, qwen3-vl, or llava.",
        missing_hint="No vision model is installed. Use /models and pick one like gemma3, qwen3-vl, or llava.",
    )
    if not model:
        return
    resolved = Path(image_path).expanduser()
    if not resolved.is_absolute():
        resolved = Path(cfg.cwd) / resolved
    if not resolved.exists():
        show_error(f"Image not found: {resolved}")
        return
    try:
        response = Client(host=vision_host, follow_redirects=False, trust_env=remote_image).chat(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [str(resolved)],
                }
            ],
            stream=False,
            keep_alive=cfg.keep_alive,
        )
    except Exception as exc:
        show_error(f"Error running vision request: {exc}")
        return
    message = get_attr(response, "message", {}) or {}
    content = get_attr(message, "content", "")
    console.print(Text(content or "(empty response)"))


def handle_pdf_command(arg: str, cfg: Config) -> None:
    parser = argparse.ArgumentParser(prog="/pdf", add_help=False, exit_on_error=False)
    parser.add_argument("--pages", type=int, default=24)
    parser.add_argument("--chars", type=int, default=50_000)
    parser.add_argument("path", nargs="?")
    try:
        ns = parser.parse_args(shlex.split(arg))
    except Exception:
        show_error("Usage: /pdf [--pages N] [--chars N] PATH")
        return
    if not ns.path:
        show_error("Usage: /pdf [--pages N] [--chars N] PATH")
        return
    from .tools import read_pdf

    console.print(
        read_pdf(
            ns.path,
            cwd=cfg.cwd,
            max_pages=max(1, int(ns.pages)),
            max_chars=max(1000, int(ns.chars)),
        )
    )


def run_ollama_login() -> bool:
    show_info("Starting `ollama signin`. Follow the browser/terminal prompts if they appear.")
    try:
        result = subprocess.run(["ollama", "signin"], check=False)
    except FileNotFoundError:
        show_error("Could not find `ollama` on PATH. Install Ollama before signing in.")
        return False
    except KeyboardInterrupt:
        show_info("Ollama sign-in interrupted.")
        return False
    if result.returncode == 0:
        show_info("Ollama sign-in finished.")
        return True
    else:
        show_error(f"`ollama signin` exited with code {result.returncode}.")
        return False


def run_xai_login(arg: str = "") -> None:
    """Compatibility entrypoint for the retired xAI consumer-OAuth command."""

    del arg
    show_info(
        "xAI's public API uses an API key rather than a consumer OAuth browser flow. "
        "Run `algo-cli config setup xai` to save XAI_API_KEY securely (value redacted)."
    )


def run_xai_logout() -> None:
    from .config import update_runtime_env

    try:
        update_runtime_env({xai_auth.XAI_API_KEY_ENV: None})
    except (RuntimeError, ValueError) as exc:
        show_error(f"Could not remove saved xAI API key: {exc}")
        return
    legacy = xai_auth.clear_legacy_oauth_state()
    show_info("Saved xAI API key removed." + (" Obsolete OAuth state cleared." if legacy else ""))


def run_xai_status() -> None:
    load_runtime_env(override=True)
    status = xai_auth.auth_status()
    if status.get("api_key_configured"):
        show_info("xAI API: configured with XAI_API_KEY (value redacted).")
    else:
        show_info("xAI API: not configured. Run `algo-cli config setup xai` to add an API key.")
    if status.get("legacy_oauth_detected"):
        show_info(
            "Legacy xAI OAuth settings were found but are not used for API calls; reconfigure with `algo-cli config setup xai`."
        )


def run_config_command(arg: str = "") -> None:
    """Run the focused provider configuration surface from the interactive REPL."""

    from . import cli_config

    try:
        argv = shlex.split(arg or "")
    except ValueError as exc:
        show_error(f"Invalid /config arguments: {exc}")
        return
    cli_config.run(argv)


def run_google_login(arg: str = "") -> bool:
    load_runtime_env(override=True)
    tokens_split = (arg or "").split()
    no_browser = "--no-browser" in tokens_split
    manual_only = "--manual" in tokens_split
    redirect_port = (
        google_workspace_auth.GOOGLE_REDIRECT_PORT if manual_only else google_workspace_auth.select_redirect_port()
    )
    if redirect_port is None:
        show_error("No Google Workspace loopback port is free. Close anything bound to 56251-56270 or use --manual.")
        return False
    try:
        prep = google_workspace_auth.begin_login(no_browser=no_browser or manual_only, redirect_port=redirect_port)
    except Exception as exc:
        show_error(f"Could not start Google login: {google_workspace_auth.safe_error_message(exc)}")
        return False
    if no_browser or manual_only:
        show_info("Open this URL in a browser where you are signed into Google with the target Workspace account:")
        console.print(Text(prep["auth_url"]))
        if no_browser and not manual_only:
            show_info("If you're SSHed in, forward the callback port first:")
            console.print(Text(f"  {prep['ssh_tunnel_cmd']}"))
    else:
        show_info("Opening Google auth in your browser…")
        show_info("If the browser does not open, copy this URL manually:")
        console.print(Text(prep["auth_url"]))

    callback: dict[str, str] = {}
    if not manual_only:
        try:
            callback = google_workspace_auth.wait_for_callback(
                redirect_port=int(prep["redirect_port"]),
                timeout=float(prep.get("timeout", 300.0)),
            )
        except Exception as exc:
            show_info(f"Google loopback did not arrive automatically: {google_workspace_auth.safe_error_message(exc)}")
        if not callback:
            show_info("Loopback redirect did not arrive. Copy the callback URL and paste it now.")
            try:
                pasted = input("Google callback URL (or blank to cancel): ").strip()
            except (EOFError, KeyboardInterrupt):
                show_info("Google login cancelled.")
                return False
            if not pasted:
                show_info("Google login cancelled.")
                return False
            callback = google_workspace_auth.parse_callback_value(pasted)
            if not callback:
                show_error("Manual Google login requires the full callback URL so the OAuth state can be verified.")
                return False
    else:
        try:
            pasted = input("Google callback URL (or blank to cancel): ").strip()
        except (EOFError, KeyboardInterrupt):
            show_info("Google login cancelled.")
            return False
        if not pasted:
            show_info("Google login cancelled.")
            return False
        callback = google_workspace_auth.parse_callback_value(pasted)
        if not callback:
            show_error("Manual Google login requires the full callback URL so the OAuth state can be verified.")
            return False

    try:
        callback.setdefault("redirect_uri", prep["redirect_uri"])
        tokens = google_workspace_auth.complete_login(prep["code_verifier"], prep["state"], callback)
    except Exception as exc:
        show_error(google_workspace_auth.safe_error_message(exc))
        return False
    expires_in = max(0, int(tokens.get("expires_at", 0)) - int(time.time()))
    show_info(f"Google Workspace authentication successful (token valid for {expires_in}s).")
    return True


def read_clipboard_text() -> str:
    try:
        result = subprocess.run(
            ["pbpaste"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"Could not read clipboard: {exc}") from exc
    if result.returncode != 0:
        raise RuntimeError("Could not read clipboard with pbpaste.")
    return result.stdout.strip()


def run_google_callback(arg: str = "") -> None:
    pending = google_workspace_auth.load_pending_login()
    if not pending:
        show_error("No pending Google login. Run `algo-cli config auth google login` first, then approve access.")
        return

    tokens_split = shlex.split(arg or "")
    callback_text = ""
    if "--clipboard" in tokens_split:
        try:
            callback_text = read_clipboard_text()
        except Exception as exc:
            show_error(str(exc))
            return
    elif "--file" in tokens_split:
        idx = tokens_split.index("--file")
        if idx + 1 >= len(tokens_split):
            show_error("Usage: /google-callback --file PATH")
            return
        try:
            callback_text = (
                Path(tokens_split[idx + 1]).expanduser().read_text(encoding="utf-8", errors="replace").strip()
            )
        except OSError as exc:
            show_error(f"Could not read callback file: {exc}")
            return
    else:
        callback_text = (arg or "").strip()
        if not callback_text:
            show_info("Paste the Google callback URL from the login flow.")
            try:
                callback_text = input("Google callback URL (or blank to cancel): ").strip()
            except (EOFError, KeyboardInterrupt):
                show_info("Google login cancelled.")
                return
            if not callback_text:
                show_info("Google login cancelled.")
                return

    callback = google_workspace_auth.parse_callback_value(callback_text)
    if not callback:
        show_error("Could not parse Google callback URL. Start a fresh login with `algo-cli config auth google login`.")
        return
    callback.setdefault("redirect_uri", pending["redirect_uri"])
    try:
        tokens = google_workspace_auth.complete_login(pending["code_verifier"], pending["state"], callback)
    except Exception as exc:
        show_error(google_workspace_auth.safe_error_message(exc))
        return
    expires_in = max(0, int(tokens.get("expires_at", 0)) - int(time.time()))
    show_info(f"Google Workspace authentication successful (token valid for {expires_in}s).")


def run_google_logout() -> bool:
    had_state = google_workspace_auth.stored_auth_state_present()
    google_workspace_auth.clear_tokens()
    google_workspace_auth.clear_pending_login()
    if google_workspace_auth.stored_auth_state_present():
        show_error("Could not clear all stored Google Workspace authentication state.")
        return False
    if had_state:
        show_info("Google Workspace authentication state cleared.")
        return True
    show_info("No stored Google Workspace authentication state to clear.")
    return True


def run_google_status() -> None:
    load_runtime_env(override=True)
    status = google_workspace_auth.auth_status()
    if not status.get("client_configured"):
        show_error(
            "Google Workspace is not configured. Run `algo-cli config setup google` and use a Google Desktop app OAuth client."
        )
        return
    if not status.get("authenticated"):
        show_info("Google Workspace: not authenticated. Run `algo-cli config auth google login` to start OAuth.")
        return
    show_info(
        f"Google Workspace: authenticated. Token expires in {status['expires_in']}s "
        f"(refresh token: {'yes' if status['has_refresh_token'] else 'no'}, "
        f"scope: {status.get('scope') or '?'})."
    )


_GOOGLE_TEXT_LIMIT = 6000


def _google_usage_text() -> str:
    return (
        "Google Workspace subcommands:\n"
        "  /google drive-list [query] [--max N]\n"
        "  /google drive-search NAME [--max N] [--mime MIME]\n"
        "  /google drive-get FILE_ID [--download | --export MIME]\n"
        "  /google docs-get DOCUMENT_ID\n"
        "  /google sheets-values SPREADSHEET_ID RANGE\n"
        "  /google calendar-list [--max N] [--time-min RFC3339] [--time-max RFC3339]\n"
        "  /google gmail-list [query] [--max N] [--label LABEL]\n"
        "  /google gmail-get MESSAGE_ID\n"
        "  /google gmail-draft --to EMAIL --subject SUBJECT [--html-file PATH | --text-file PATH | BODY...] [--cc EMAIL] [--bcc EMAIL]\n"
        "  /google help"
    )


def _google_pop_option(tokens: list[str], option: str) -> str | None:
    value: str | None = None
    kept: list[str] = []
    i = 0
    while i < len(tokens):
        if tokens[i] == option:
            if i + 1 >= len(tokens):
                raise ValueError(f"{option} requires a value")
            value = tokens[i + 1]
            i += 2
        else:
            kept.append(tokens[i])
            i += 1
    tokens[:] = kept
    return value


def _google_pop_int_option(tokens: list[str], option: str, default: int) -> int:
    raw = _google_pop_option(tokens, option)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{option} must be an integer") from exc
    if value < 1:
        raise ValueError(f"{option} must be at least 1")
    return value


def _google_pop_flag(tokens: list[str], flag: str) -> bool:
    found = False
    kept: list[str] = []
    for token in tokens:
        if token == flag:
            found = True
        else:
            kept.append(token)
    tokens[:] = kept
    return found


_GOOGLE_MUTED_OPEN = "  [muted]("
_GOOGLE_MUTED_CLOSE = ")[/]  id="


def _google_line_text(line: str) -> Text:
    # The Drive/Calendar formatters wrap their parenthetical in [muted]...[/]; render that span as a
    # style while keeping API-supplied names and ids literal so they cannot inject or break markup.
    head, sep, rest = line.rpartition(_GOOGLE_MUTED_OPEN)
    if not sep:
        return Text(line)
    detail, close, tail = rest.rpartition(_GOOGLE_MUTED_CLOSE)
    if not close:
        return Text(line)
    text = Text(head + "  ")
    text.append(f"({detail})", style="muted")
    text.append("  id=" + tail)
    return text


def _google_print_lines(lines: list[str]) -> None:
    for line in lines:
        console.print(_google_line_text(line))


def _google_print_text(text: str, *, limit: int = _GOOGLE_TEXT_LIMIT) -> None:
    console.print(Text(text[:limit] + ("\n...[truncated]" if len(text) > limit else "")))


def run_google(arg: str = "") -> None:
    """Dispatch Google Workspace subcommands (reads plus Gmail draft creation)."""
    try:
        tokens_split = shlex.split(arg or "")
    except ValueError as exc:
        show_error(f"Invalid /google arguments: {exc}")
        return
    if not tokens_split or tokens_split[0] in {"help", "--help", "-h"}:
        show_info(_google_usage_text())
        return
    if not google_workspace_auth.get_valid_token():
        show_error("Not authenticated with Google Workspace. Run `algo-cli config auth google login` first.")
        return
    sub = tokens_split[0]
    rest = tokens_split[1:]
    client = google_workspace.GoogleWorkspaceClient()
    try:
        if sub == "drive-list":
            args = list(rest)
            max_n = _google_pop_int_option(args, "--max", 20)
            query = " ".join(args).strip() or None
            payload = client.drive_list(query=query, page_size=max_n)
            _google_print_lines(google_workspace.format_drive_files(payload))
        elif sub == "drive-search":
            args = list(rest)
            max_n = _google_pop_int_option(args, "--max", 20)
            mime_type = _google_pop_option(args, "--mime")
            name = " ".join(args).strip()
            if not name:
                show_error("Usage: /google drive-search NAME [--max N] [--mime MIME]")
                return
            payload = client.drive_search(name, mime_type=mime_type, page_size=max_n)
            _google_print_lines(google_workspace.format_drive_files(payload))
        elif sub == "drive-get":
            if not rest:
                show_error("Usage: /google drive-get FILE_ID [--download | --export MIME]")
                return
            args = list(rest[1:])
            file_id = rest[0]
            export_mime = _google_pop_option(args, "--export")
            download = _google_pop_flag(args, "--download")
            if args:
                show_error("Usage: /google drive-get FILE_ID [--download | --export MIME]")
                return
            if export_mime:
                data, _headers = client.drive_export(file_id, mime_type=export_mime)
                _google_print_text(data.decode("utf-8", errors="replace"))
            elif download:
                data, _headers = client.drive_download(file_id)
                _google_print_text(data.decode("utf-8", errors="replace"))
            else:
                console.print(Text(json.dumps(client.drive_get(file_id), indent=2, sort_keys=True)))
        elif sub == "docs-get":
            if len(rest) != 1:
                show_error("Usage: /google docs-get DOCUMENT_ID")
                return
            document = client.docs_get(rest[0])
            title = document.get("title")
            if title:
                console.print(Text(f"# {title}"))
            _google_print_text(google_workspace.format_docs_plain_text(document, client))
        elif sub == "sheets-values":
            if len(rest) != 2:
                show_error("Usage: /google sheets-values SPREADSHEET_ID RANGE")
                return
            payload = client.sheets_values_get(rest[0], rest[1])
            _google_print_text(google_workspace.format_sheet_values(payload))
        elif sub == "calendar-list":
            args = list(rest)
            max_n = _google_pop_int_option(args, "--max", 20)
            time_min = _google_pop_option(args, "--time-min")
            time_max = _google_pop_option(args, "--time-max")
            if args:
                show_error("Usage: /google calendar-list [--max N] [--time-min RFC3339] [--time-max RFC3339]")
                return
            payload = client.calendar_events_list(time_min=time_min, time_max=time_max, max_results=max_n)
            _google_print_lines(google_workspace.format_calendar_events(payload))
        elif sub == "gmail-list":
            args = list(rest)
            max_n = _google_pop_int_option(args, "--max", 20)
            label = _google_pop_option(args, "--label")
            query_parts = list(args)
            if label:
                query_parts.insert(0, f"label:{label}")
            payload = client.gmail_list(query=" ".join(query_parts).strip() or None, max_results=max_n)
            messages = payload.get("messages", []) or []
            if not messages:
                console.print("  (no messages)")
            for msg in messages:
                console.print(Text(f"  - id={msg.get('id', '?')}  thread={msg.get('threadId', '?')}"))
        elif sub == "gmail-get":
            if not rest:
                show_error("Usage: /google gmail-get MESSAGE_ID")
                return
            message = client.gmail_get(rest[0], fmt="metadata")
            _google_print_text(google_workspace.format_gmail_message(message))
        elif sub == "gmail-draft":
            args = list(rest)
            to = _google_pop_option(args, "--to")
            subject = _google_pop_option(args, "--subject")
            cc = _google_pop_option(args, "--cc")
            bcc = _google_pop_option(args, "--bcc")
            html_file = _google_pop_option(args, "--html-file")
            text_file = _google_pop_option(args, "--text-file")
            if not to or not subject:
                show_error(
                    "Usage: /google gmail-draft --to EMAIL --subject SUBJECT [--html-file PATH | --text-file PATH | BODY...] [--cc EMAIL] [--bcc EMAIL]"
                )
                return
            if html_file and text_file:
                show_error("Use either --html-file or --text-file, not both.")
                return
            html_body = None
            text_body = None
            if html_file:
                html_body = Path(html_file).expanduser().read_text(encoding="utf-8", errors="replace")
            elif text_file:
                text_body = Path(text_file).expanduser().read_text(encoding="utf-8", errors="replace")
            else:
                text_body = " ".join(args).strip()
            draft = client.gmail_create_draft(
                to=to, subject=subject, html_body=html_body, text_body=text_body, cc=cc, bcc=bcc
            )
            message = draft.get("message") or {}
            show_info(f"Gmail draft created: draft_id={draft.get('id', '?')} message_id={message.get('id', '?')}")
        else:
            show_error(f"Unknown /google subcommand: {sub}. Try /google help.")
    except ValueError as exc:
        show_error(str(exc))
    except Exception as exc:
        show_error(f"Google Workspace call failed: {exc}")


def run_chatgpt_login(arg: str = "") -> bool:
    tokens_split = (arg or "").split()
    no_browser = "--no-browser" in tokens_split
    manual_only = "--manual" in tokens_split
    device_code = "--device-code" in tokens_split or "--codex-device" in tokens_split
    if device_code:
        show_info("Starting ChatGPT Plus/Pro - Codex device-code login.")
        show_info(f"When Codex prints a one-time code, open {chatgpt_auth.CODEX_DEVICE_VERIFY_URL} and approve it.")
        try:
            tokens = chatgpt_auth.run_codex_device_login()
        except KeyboardInterrupt:
            show_info("ChatGPT login cancelled.")
            return False
        except Exception as exc:
            show_error(chatgpt_auth.safe_error_message(exc))
            return False
        chatgpt_client.reset_model_request_scope_cache()
        expires_in = max(0, int(tokens.get("expires_at", 0)) - int(time.time()))
        show_info(f"ChatGPT authentication successful (token valid for {expires_in}s).")
        _show_chatgpt_models_after_login()
        return True
    redirect_port = chatgpt_auth.CHATGPT_REDIRECT_PORT if manual_only else chatgpt_auth.select_redirect_port()
    if redirect_port is None:
        show_error(
            "ChatGPT loopback redirect port 1455 is not available. Retry with `algo-cli config setup chatgpt --manual`."
        )
        return False
    try:
        prep = chatgpt_auth.begin_login(no_browser=no_browser or manual_only, redirect_port=redirect_port)
    except Exception as exc:
        show_error(f"Could not start ChatGPT login: {chatgpt_auth.safe_error_message(exc)}")
        return False
    if no_browser or manual_only:
        show_info("Open this URL on any browser you're signed into ChatGPT/OpenAI with:")
        console.print(Text(prep["auth_url"]))
        if no_browser and not manual_only:
            show_info("If you're SSHed in, forward the callback port first:")
            console.print(Text(f"  {prep['ssh_tunnel_cmd']}"))
    else:
        show_info("Opening ChatGPT/OpenAI auth in your browser…")
        show_info("If the browser does not open, copy this URL manually:")
        console.print(Text(prep["auth_url"]))

    callback: dict[str, str] = {}
    if not manual_only:
        show_info(f"Listening on {prep['redirect_uri']} (waiting up to 5 minutes)…")
        try:
            callback = chatgpt_auth.run_loopback_capture(redirect_port=redirect_port)
        except KeyboardInterrupt:
            show_info("Loopback listener cancelled — falling back to manual paste.")
        except Exception as exc:
            show_error(f"Loopback listener failed: {exc} — falling back to manual paste.")

    if not callback:
        if not manual_only:
            show_info("Loopback redirect did not arrive. If ChatGPT showed you a code, paste it now.")
        try:
            pasted = input("ChatGPT callback URL (or blank to cancel): ").strip()
        except (EOFError, KeyboardInterrupt):
            show_info("ChatGPT login cancelled.")
            return False
        if not pasted:
            show_info("ChatGPT login cancelled.")
            return False
        parsed = urlparse(pasted)
        if parsed.query:
            qs = parse_qs(parsed.query)
            callback = {key: values[0] for key, values in qs.items() if values}
        else:
            show_error("Manual ChatGPT login requires the full callback URL so the OAuth state can be verified.")
            return False
        callback["redirect_uri"] = prep["redirect_uri"]

    try:
        callback.setdefault("redirect_uri", prep["redirect_uri"])
        tokens = chatgpt_auth.complete_login(prep["code_verifier"], prep["state"], callback)
    except Exception as exc:
        show_error(chatgpt_auth.safe_error_message(exc))
        return False
    chatgpt_client.reset_model_request_scope_cache()
    expires_in = max(0, int(tokens.get("expires_at", 0)) - int(time.time()))
    show_info(f"ChatGPT authentication successful (token valid for {expires_in}s).")
    _show_chatgpt_models_after_login()
    return True


def _show_chatgpt_models_after_login() -> None:
    names, _authenticated = chatgpt_model_names()
    if names:
        show_info(f"Codex models enabled: {', '.join(names)}")
        show_info("Codex reasoning is configurable per model with /thinking effort [MODEL] LEVEL.")


def run_chatgpt_logout() -> bool:
    had_tokens = chatgpt_auth.stored_auth_state_present()
    if chatgpt_auth.clear_tokens():
        chatgpt_client.reset_model_request_scope_cache()
        show_info("ChatGPT tokens cleared.")
        return True
    if had_tokens:
        show_error("Could not clear stored ChatGPT tokens.")
        return False
    chatgpt_client.reset_model_request_scope_cache()
    show_info("No stored ChatGPT tokens to clear.")
    return True


def run_chatgpt_status() -> None:
    status = chatgpt_auth.auth_status()
    if not status.get("authenticated"):
        show_info("ChatGPT: not authenticated. Run `algo-cli config setup chatgpt` to start Codex browser OAuth.")
        show_info(
            "Device-code fallback: `algo-cli config setup chatgpt --device-code` "
            f"({chatgpt_auth.CODEX_DEVICE_VERIFY_URL})"
        )
        return
    show_info(
        f"ChatGPT: authenticated. Token expires in {status['expires_in']}s "
        f"(refresh token: {'yes' if status['has_refresh_token'] else 'no'}, "
        f"scope: {status.get('scope') or '?'})."
    )
    names, _authenticated = chatgpt_model_names()
    if names:
        show_info(f"Codex models: {', '.join(names)}")


def run_model_check(arg: str = "", *, active_model: str = "") -> None:
    """Static compatibility report for Grok/xAI models (no chat API call)."""
    from . import model_info as _mi
    from .xai_client import is_multi_agent_model

    name = (arg or active_model or "").strip()
    if not name:
        show_error("Usage: /model-check MODEL_NAME  (e.g. grok-4.20-multi-agent-0309)")
        return
    bare = name.split(":", 1)[0].strip()
    lines: list[str] = [f"Model: {name}"]
    if not _mi.is_xai_model(name):
        lines.append("Family: not Grok/xAI — routed via Ollama host/cloud per /model and cfg.host.")
        for line in lines:
            console.print(Text(line))
        return
    lines.append("Family: Grok/xAI (documented API-key authentication)")
    auth = xai_auth.auth_status()
    lines.append(
        "API key configured: "
        + ("yes (redacted)" if auth.get("api_key_configured") else "no — run `algo-cli config setup xai`")
    )
    in_fallback = bare in XAI_MODEL_CHOICES
    lines.append(
        f"In XAI_MODEL_CHOICES fallback list: {'yes' if in_fallback else 'no (may still work if /v1/models lists it)'}"
    )
    if is_multi_agent_model(name):
        lines.append("API route: POST https://api.x.ai/v1/responses (multi-agent)")
        lines.append("Harness: prior tool calls/results folded into text; no client-side tools on this path.")
        lines.append("Timeout: up to 3600s per request in xai_client.chat().")
    else:
        lines.append("API route: POST https://api.x.ai/v1/chat/completions (OpenAI-compatible)")
    lines.append(
        "Billing: xAI API calls may consume paid API usage; the key is used only after you select a Grok model or call xAI tools."
    )
    lines.append("Sources: algo_cli/main.py (XAI_MODEL_CHOICES), xai_client.py, tests/test_xai_client.py")
    for line in lines:
        console.print(Text(line))


def run_xai_test() -> bool:
    from . import xai_client

    status = xai_auth.auth_status()
    if not status.get("api_key_configured"):
        show_error("xAI API key is not configured. Run `algo-cli config setup xai` first.")
        return False
    try:
        result = xai_client.get_models()
    except Exception as exc:
        show_error(f"xAI /v1/models failed: {xai_auth.safe_error_message(exc)}")
        show_info("Check XAI_API_KEY and xAI API credits/permissions, then retry the explicit verification.")
        return False
    items = result.get("data") or result.get("models") or []
    if not items:
        show_info(f"xAI returned no models. Raw payload: {result}")
        return False
    show_info(f"xAI returned {len(items)} accessible models:")
    for item in items:
        if isinstance(item, dict):
            name = item.get("id") or item.get("name") or "(unnamed)"
            owned = item.get("owned_by", "")
            console.print(Text.assemble(f"  - {name}", (f"  ({owned})", "muted") if owned else ""))
        else:
            console.print(Text(f"  - {item}"))
    return True


def run_x_account(arg: str = "") -> None:
    try:
        parts = shlex.split(arg or "")
    except ValueError as exc:
        show_error(f"Could not parse /x-account args: {exc}")
        return
    if not parts or parts[0] in {"help", "-h", "--help"}:
        show_info("X account commands use xurl and separate X API OAuth, not the xAI Grok API key.")
        console.print("  /x-account status")
        console.print('  /x-account draft-post "text"')
        console.print('  /x-account draft-reply POST_ID_OR_URL "text"')
        console.print('  /x-account post --confirm "text"')
        console.print('  /x-account reply --confirm POST_ID_OR_URL "text"')
        console.print("  /x-account like|unlike|repost|unrepost|bookmark|unbookmark|delete --confirm POST_ID_OR_URL")
        return

    sub = parts[0].lower()
    if sub == "status":
        result = x_account.status()
    elif sub == "draft-post":
        result = x_account.draft_post(" ".join(parts[1:]))
    elif sub == "draft-reply":
        if len(parts) < 3:
            show_error('Usage: /x-account draft-reply POST_ID_OR_URL "text"')
            return
        result = x_account.draft_reply(parts[1], " ".join(parts[2:]))
    elif sub == "post":
        confirm = "--confirm" in parts[1:]
        text_parts = [item for item in parts[1:] if item != "--confirm"]
        result = x_account.post(" ".join(text_parts), confirm=confirm)
    elif sub == "reply":
        confirm = "--confirm" in parts[1:]
        text_parts = [item for item in parts[1:] if item != "--confirm"]
        if len(text_parts) < 2:
            show_error('Usage: /x-account reply --confirm POST_ID_OR_URL "text"')
            return
        result = x_account.reply(text_parts[0], " ".join(text_parts[1:]), confirm=confirm)
    elif sub in x_account.CONFIRMED_POST_ACTIONS:
        confirm = "--confirm" in parts[1:]
        text_parts = [item for item in parts[1:] if item != "--confirm"]
        if len(text_parts) != 1:
            show_error(f"Usage: /x-account {sub} --confirm POST_ID_OR_URL")
            return
        result = x_account.post_action(sub, text_parts[0], confirm=confirm)
    else:
        show_error(f"Unknown /x-account subcommand: {sub}")
        return

    if result.ok:
        show_info(result.message)
    else:
        show_error(result.message)
    if result.data:
        console.print(Text(json.dumps(result.data, indent=2)))


def auth_hint_for_cloud() -> None:
    load_runtime_env(override=True)
    if os.environ.get("OLLAMA_API_KEY"):
        show_info("OLLAMA_API_KEY detected for Ollama Cloud direct API/web tools.")
    else:
        show_info(
            "For cloud models through local Ollama, run /login (`ollama signin`) and select a :cloud model. "
            "Set OLLAMA_API_KEY only for direct Cloud API/web tools."
        )


def maybe_prompt_cloud_login() -> None:
    load_runtime_env(override=True)
    if os.environ.get("OLLAMA_API_KEY"):
        auth_hint_for_cloud()
        return
    auth_hint_for_cloud()
    answer = input("Run `ollama signin` now? [Y/n] ").strip().lower()
    if answer in {"", "y", "yes"}:
        run_ollama_login()


# Set only while the status footer refreshes. The footer runs before every
# prompt, so it may observe the local server but must never spawn
# `ollama serve` and wait for it.
_MODEL_LISTING_OBSERVE_ONLY = False


def local_model_names(cfg: Config) -> list[str]:
    if _MODEL_LISTING_OBSERVE_ONLY:
        if host_is_local(cfg.host) and not ollama_server_ready(cfg.host):
            return []
    elif not start_local_ollama_host(cfg.host):
        return []
    cached = LOCAL_MODEL_CACHE.get(cfg.host)
    now = time.time()
    if cached and now - cached[0] <= LOCAL_MODEL_LIST_TTL_SECONDS:
        return cached[1]
    try:
        models = Client(host=cfg.host, timeout=LOCAL_MODEL_LIST_TIMEOUT_SECONDS).list()
    except Exception as exc:
        show_error(f"Could not list local models: {exc}")
        return []
    items = get_attr(models, "models", []) or []
    names: list[str] = []
    for model in items:
        name = get_attr(model, "name", None) or get_attr(model, "model", None)
        if name:
            names.append(str(name))
    result = sorted(set(names))
    LOCAL_MODEL_CACHE[cfg.host] = (now, result)
    return result


def cloud_model_names() -> list[str]:
    load_runtime_env(override=True)
    api_key = os.environ.get("OLLAMA_API_KEY", "")
    if not api_key:
        return []
    try:
        models = Client(
            host="https://ollama.com",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=LOCAL_MODEL_LIST_TIMEOUT_SECONDS,
        ).list()
    except Exception:
        return CLOUD_MODEL_CHOICES
    items = get_attr(models, "models", []) or []
    names: list[str] = []
    for model in items:
        name = get_attr(model, "name", None) or get_attr(model, "model", None)
        if name:
            names.append(str(name))
    return sorted(set(names)) or CLOUD_MODEL_CHOICES


def chatgpt_model_names() -> tuple[list[str], bool]:
    """Return (model_names, authenticated) for ChatGPT/Codex subscription OAuth."""
    if not chatgpt_auth.get_valid_token():
        return [], False
    try:
        models = chatgpt_client.get_codex_models()
    except Exception as exc:
        logger.debug("ChatGPT model discovery failed: %s", exc)
        return [], True
    names = [str(item["slug"]) for item in models if item.get("slug")]
    return names, True


def xai_model_names() -> tuple[list[str], bool]:
    """Return (model_names, authenticated) for configured xAI API-key access."""
    try:
        from . import xai_auth
    except Exception:
        return [], False
    if not xai_auth.get_valid_token():
        return [], False
    try:
        from . import xai_client

        response = xai_client.get_models()
    except Exception as exc:
        logger.debug("xAI model discovery failed: %s", exc)
        return [], True
    items = response.get("data") if isinstance(response, dict) else None
    names: list[str] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        name = item.get("id") or item.get("name")
        if not name:
            continue
        # Filter to chat/text models; skip embedding / image / video / audio entries.
        bare = str(name).lower()
        if any(skip in bare for skip in ("embed", "image", "video", "tts", "asr", "imagine")):
            continue
        names.append(str(name))
    return sorted(set(names)), True


def collect_dashboard_state(
    client: Client, cfg: Config
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[str]]:
    installed_models: list[dict[str, str]] = []
    running_models: list[dict[str, str]] = []
    event_lines: list[str] = []

    provider_mode = runtime_mode_label(cfg)
    if provider_mode == "local":
        try:
            list_response = client.list()
            items = get_attr(list_response, "models", []) or []
            for item in items:
                if len(installed_models) >= 4:
                    break
                details = get_attr(item, "details", {}) or {}
                installed_models.append(
                    {
                        "name": str(get_attr(item, "model", None) or get_attr(item, "name", "?")),
                        "size": _format_bytes(get_attr(item, "size", None)),
                        "quant": str(get_attr(details, "quantization_level", None) or "?"),
                    }
                )
        except Exception as exc:
            event_lines.append(f"installed models unavailable: {exc}")

        try:
            process_response = client.ps()
            items = get_attr(process_response, "models", []) or []
            for item in items:
                if len(running_models) >= 3:
                    break
                details = get_attr(item, "details", {}) or {}
                running_models.append(
                    {
                        "name": str(get_attr(item, "name", None) or get_attr(item, "model", None) or "?"),
                        "size_vram": _format_bytes(get_attr(item, "size_vram", None) or get_attr(item, "size", None)),
                        "context": str(
                            get_attr(item, "context_length", None) or get_attr(details, "parameter_size", None) or "?"
                        ),
                    }
                )
        except Exception as exc:
            event_lines.append(f"running models unavailable: {exc}")

    event_lines.extend(
        [
            f"connected {effective_runtime_host(cfg)}",
            f"mode {provider_mode}",
            f"context {cfg.num_ctx}",
            f"theme {cfg.theme}",
            f"memories {len(cfg.memories)}",
        ]
    )
    return installed_models, running_models, event_lines


def choose_from_menu(title: str, choices: list[tuple[str, str]], default: int = 1) -> int | None:
    console.print(Text.assemble("\n", (title, "bold")))
    for index, (label, detail) in enumerate(choices, 1):
        console.print(Text.assemble("  ", (str(index), "cyan"), f". {label}", (f" {detail}", "dim") if detail else ""))
    while True:
        raw = input(f"Select [{default}]: ").strip()
        if not raw:
            return default
        if raw.lower() in {"q", "quit", "exit"}:
            return None
        try:
            choice = int(raw)
        except ValueError:
            console.print("[red]Enter a number, or q to cancel.[/]")
            continue
        if 1 <= choice <= len(choices):
            return choice
        console.print("[red]Choice out of range.[/]")


def show_model_inventory(cfg: Config) -> None:
    """Print the current model and selectable catalogs without opening a picker."""

    show_info(f"Current model: {cfg.model}")
    local_names = local_model_names(cfg)
    if local_names:
        console.print("[muted]Local/Ollama:[/] " + ", ".join(local_names))
    cloud_names = [name for name in cloud_model_names() if name not in local_names]
    if cloud_names:
        console.print("[muted]Ollama Cloud:[/] " + ", ".join(cloud_names))
    chatgpt_names, chatgpt_authed = chatgpt_model_names()
    if chatgpt_authed and chatgpt_names:
        console.print("[muted]ChatGPT/Codex:[/] " + ", ".join(chatgpt_names))
    elif not chatgpt_authed:
        console.print("[muted]ChatGPT/Codex:[/] not authenticated")
    xai_names, xai_authed = xai_model_names()
    if xai_authed and xai_names:
        console.print("[muted]xAI Grok:[/] " + ", ".join(xai_names))
    elif not xai_authed:
        console.print("[muted]xAI Grok:[/] not configured")
    if not local_names and not cloud_names and not chatgpt_names and not xai_names:
        show_error(
            "No models are selectable yet. Pull a local model with `ollama pull qwen3`, "
            "or run /login and pull/select a :cloud model through local Ollama."
        )


def model_picker(cfg: Config, *, first_run: bool = False) -> bool:
    local_names = local_model_names(cfg)
    choices: list[tuple[str, str]] = []
    for name in local_names:
        detail = "cloud via local Ollama" if is_cloud_model_name(name) else "local"
        choices.append((name, detail))
    for name in cloud_model_names():
        if name not in local_names:
            choices.append((name, "direct cloud API"))
    chatgpt_names, chatgpt_authed = chatgpt_model_names()
    for name in chatgpt_names:
        effort = chatgpt_client.reasoning_effort_for_model(name, cfg.chatgpt_reasoning_efforts)
        family = {
            "gpt-6-astra": "Astra · complex reasoning",
            "gpt-5.6-sol": "Sol · detail and polish",
            "gpt-5.6-terra": "Terra · everyday workhorse",
            "gpt-5.6-luna": "Luna · fast repeatable work",
        }.get(name, "Codex")
        choices.append((name, f"OpenAI {family} · reasoning {effort} · subscription quota"))
    xai_names, xai_authed = xai_model_names()
    xai_suffix = "xAI Grok API key (may use API credits)"
    for name in xai_names:
        choices.append((name, xai_suffix))

    if not choices:
        show_error(
            "No models are selectable yet. Pull a local model with `ollama pull qwen3`, "
            "or run /login and pull/select a :cloud model through local Ollama."
        )
        return False

    prompt = "First-run model picker" if first_run else "Model picker"
    selected = choose_from_menu(prompt, choices)
    if selected is None:
        return False

    model, mode = choices[selected - 1]
    cfg.model = model
    if mode.startswith("OpenAI"):
        cfg.model_provider = "chatgpt"
    elif mode.startswith("xAI"):
        cfg.model_provider = "xai"
    else:
        cfg.model_provider = "ollama"
    # Cloud flag is only meaningful for Ollama Cloud; xAI uses its own client regardless.
    cfg.cloud = mode == "direct cloud API"
    cfg.save()
    show_info(f"Model set to {cfg.model} ({mode}).")
    if mode.startswith("OpenAI"):
        effort = chatgpt_client.reasoning_effort_for_model(cfg.model, cfg.chatgpt_reasoning_efforts)
        show_info(f"Reasoning effort for {cfg.model}: {effort} (/thinking effort LEVEL).")
    if mode.startswith("OpenAI") and not chatgpt_authed:
        show_info("ChatGPT/Codex OAuth is not authenticated. Run `algo-cli config setup chatgpt`.")
    elif mode.startswith("xAI") and not xai_authed:
        show_info("xAI API key is not configured. Run `algo-cli config setup xai` before using a Grok model.")
    elif cfg.cloud and cfg.auto_cloud_connect:
        maybe_prompt_cloud_login()
    elif cfg.cloud:
        show_info("Direct Cloud API model selected. OLLAMA_API_KEY is used for this route.")
    return True


def reload_runtime() -> Config:
    global tools_module, ALL_TOOLS, TOOL_MAP

    cfg = Config.load()
    from .protected_memory_preflight import prepare_protected_auxiliary_state

    # The pre-reload pass prevents stale plaintext-derived records from being
    # consumed by any module teardown/reload hook.  Reloading harness replaces
    # its in-memory index authority, so repeat the same fail-closed preparation
    # against the newly loaded module before configuring context roots.
    prepare_protected_auxiliary_state(cfg)
    _drop_plaintext_intuition_if_protected(cfg)
    for module_name in (
        "algo_cli.tools",
        "algo_cli.harness",
        "algo_cli.session_mode",
        "algo_cli.session_commands",
        "algo_cli.workspace_resolver",
        "algo_cli.task_router",
        "algo_cli.reflex",
        "algo_cli.samuel_policy",
    ):
        loaded = sys.modules.get(module_name)
        if loaded is not None:
            importlib.reload(loaded)
    tools_module = sys.modules["algo_cli.tools"]
    ALL_TOOLS = tools_module.ALL_TOOLS
    TOOL_MAP = tools_module.TOOL_MAP
    prepare_protected_auxiliary_state(cfg)
    _drop_plaintext_intuition_if_protected(cfg)
    harness.configure_context_sources(
        external=cfg.external_harness_sources_enabled,
        index_compute_lab=cfg.index_compute_lab_auto_inject,
    )
    try:
        set_theme(cfg.theme)
    except ValueError:
        cfg.theme = current_theme_name()
    return cfg


def handle_status_command(cfg: Config, client: Any | None = None) -> None:
    from .continuum_memory import ContinuumMemoryError

    try:
        used, total, remaining, runtime_cap, native_ctx = context_status(cfg, client=client)
        ctx_line = f"{used}/{total} tokens ({remaining} remaining)"
        if native_ctx and runtime_cap and native_ctx > runtime_cap:
            ctx_line += f" · runtime cap {runtime_cap:,}"
    except ContinuumMemoryError as exc:
        ctx_line = f"unavailable ({exc.reason_code}); model calls require verified Continuum context"
    features: list[str] = []
    for enabled, label in (
        (cfg.cloud, "cloud"),
        (cfg.auto_approve_active, "auto-approve"),
        (cfg.safe_mode, "safe-mode"),
        (cfg.show_thinking, "thinking"),
        (cfg.verify_mode, "verify"),
        (cfg.algorithmic_tool_policy_enabled, "policy"),
        (cfg.reflex_enabled, "reflex"),
        (cfg.intuition_recall_enabled, "intuition"),
        (code_rag_consent_granted(cfg), "code-rag"),
        (cfg.skill_crystallize_enabled, "skills"),
        (bool(cfg.session_summary.strip()), "summary"),
    ):
        if enabled:
            features.append(label)
    console.print(Text.assemble(("Model:", "label"), f" {cfg.model}"))
    console.print(Text.assemble(("Context:", "label"), f" {ctx_line}"))
    console.print(f"[label]Features:[/] {', '.join(features) if features else 'none'}")
    from .tools import intelligence_runtime_snapshot
    from .kernels.manifest import kernel_runtime_snapshot

    intelligence = intelligence_runtime_snapshot()
    if intelligence.get("wired"):
        caps = ", ".join(intelligence.get("capabilities") or []) or "none"
        console.print(
            Text.assemble(
                ("Intelligence:", "label"),
                f" wired · {intelligence.get('exports', 0)} exports · {caps}",
            )
        )
    else:
        console.print(
            Text.assemble(
                ("Intelligence:", "label"),
                f" unavailable ({intelligence.get('error', 'import failed')})",
            )
        )
    kernels = kernel_runtime_snapshot()
    counts = kernels.get("counts") or {}
    console.print(
        "[label]Kernels:[/] "
        f"{int(counts.get('active', 0))} active · "
        f"{int(counts.get('preview', 0))} preview · "
        f"{int(counts.get('planned', 0))} planned "
        f"({int(kernels.get('total', 0))} total)"
    )


def small_maintenance_client(cfg: Config, fallback_client: Client | None = None) -> tuple[Client, str]:
    local_names = [name for name in local_model_names(cfg) if not is_embedding_model_name(name)]
    preferred = ("qwen3:4b", "qwen3", "gemma3:4b", "gemma3")
    timeout = max(1.0, float(cfg.chat_stream_timeout_seconds))
    for model in preferred:
        if model in local_names:
            return Client(host=cfg.host, timeout=timeout), model
    if local_names:
        return Client(host=cfg.host, timeout=timeout), local_names[0]
    if cfg.cloud:
        return create_client(Config(model=MAINTENANCE_CLOUD_MODEL, cloud=True, host=cfg.host)), MAINTENANCE_CLOUD_MODEL
    return fallback_client or create_client(cfg), cfg.model


def local_maintenance_client(cfg: Config) -> tuple[Client, str] | None:
    """Return a genuinely local, non-embedding maintenance model or None."""

    if not host_is_local(cfg.host) or not ollama_server_ready(cfg.host):
        return None
    local_names = [name for name in local_model_names(cfg) if not is_embedding_model_name(name)]
    if not local_names:
        return None
    preferred = ("qwen3:4b", "qwen3", "gemma3:4b", "gemma3")
    model = next((name for name in preferred if name in local_names), local_names[0])
    timeout = max(1.0, float(cfg.chat_stream_timeout_seconds))
    return Client(host=cfg.host, timeout=timeout), model


def handle_diff_command() -> None:
    """Show the most recent verified Git diff captured by a requires_change block."""
    blocks = session_pipeline_blocks()
    if not blocks:
        show_info("No pipeline activity in this session. Run /agent first.")
        return
    for block in reversed(blocks):
        if block.requires_change and (block.git_evidence or "").strip():
            # Block fields carry model and tool text; Text segments keep brackets literal.
            console.print(
                Text.assemble(
                    ("Diff captured by ", "bold"),
                    (f"[{block.role}]", "bold"),
                    (" block", "bold"),
                    " — status: ",
                    (str(block.status), "text"),
                )
            )
            if block.status_reason:
                console.print(Text.assemble(("reason:", "muted"), f" {block.status_reason}"))
            if block.verification_warning:
                console.print(Text.assemble(("verification:", "warning"), f" {block.verification_warning}"))
            if block.successful_writes:
                console.print(Text.assemble(("successful_writes:", "muted"), f" {', '.join(block.successful_writes)}"))
            console.print()
            console.print(Text(block.git_evidence.strip()))
            return
    show_info(
        "No verified diff captured in this session. requires_change blocks have run "
        "but none recorded Git evidence (e.g., repository unavailable or no changes detected)."
    )


def handle_changes_command() -> None:
    """Summarize per-block activity from the most recent pipeline run."""
    blocks = session_pipeline_blocks()
    if not blocks:
        show_info("No pipeline activity in this session. Run /agent first.")
        return
    console.print(f"[bold]Pipeline activity[/] — {len(blocks)} block{'s' if len(blocks) != 1 else ''}")
    for block in blocks:
        duration_s = (block.duration_ms or 0) / 1000
        status_style = (
            "success" if block.status == "complete" else ("warning" if block.status == "partial" else "error")
        )
        console.print(
            Text.assemble(
                "  ",
                (f"[{block.role}]", "bold"),
                "  ",
                (str(block.status), status_style),
                f"  {duration_s:.1f}s  {block.tool_calls} tool call{'' if block.tool_calls == 1 else 's'}",
            )
        )
        if block.status_reason:
            console.print(Text.assemble("      ", ("reason:", "muted"), f" {block.status_reason}"))
        if block.verification_warning:
            console.print(Text.assemble("      ", ("verification:", "warning"), f" {block.verification_warning}"))
        if block.successful_writes:
            console.print(Text.assemble("      ", ("writes:", "muted"), f" {', '.join(block.successful_writes)}"))
        if block.mutation_actions:
            console.print(
                Text.assemble("      ", ("mutation_actions:", "muted"), f" {', '.join(block.mutation_actions)}")
            )


def handle_context_command(arg: str, cfg: Config, client: Client) -> None:
    subcommand = (arg or "status").strip().lower()
    if subcommand in {"", "status"}:
        used, total, remaining, runtime_cap, native_ctx = context_status(cfg, client=client)
        pct_left = int((remaining / total) * 100) if total > 0 else 0
        ctx_line = f"{used}/{total} tokens ({pct_left}% left)"
        if native_ctx and runtime_cap and native_ctx > runtime_cap:
            ctx_line += f" · runtime cap {runtime_cap:,}"
        console.print(f"[muted]Context window:[/] {ctx_line}")
        console.print(f"  messages       : [text]{len(cfg.messages)}[/]")
        console.print(f"  summary active : [text]{bool(cfg.session_summary.strip())}[/]")
        console.print(f"  summary chars  : [text]{len(cfg.session_summary)}[/]")
        console.print(f"  keep recent    : [text]{CONTEXT_KEEP_MESSAGES} messages[/]")
        console.print(f"  compact at     : [text]{int(CONTEXT_COMPACT_THRESHOLD * 100)}% used[/]")
        diagnostics = getattr(cfg, "_prompt_diagnostics", {})
        if diagnostics:
            console.print("[muted]Last prompt build (estimates, not provider token counts):[/]")
            for name, tokens in diagnostics["estimated_tokens"].items():
                console.print(f"  {name:23}: {tokens} tokens")
            console.print(f"  build time             : {diagnostics['build_ms']} ms")
            guidance = diagnostics["guidance_tokens"]
            console.print("  task guidance          : " + (", ".join(guidance) or "none"))
            memory = diagnostics["memory_selection"]
            if memory:
                requested = memory["requested_projects"]
                console.print(f"  memory project filter  : {requested} explicit" if requested else
                              "  memory project filter  : global (no explicit project selection)")
                for scope, counts in memory["scopes"].items():
                    effective = counts["effective_projects"]
                    project_scope = "global/unfiltered" if effective is None else f"{effective} effective projects"
                    console.print(f"  {scope} memory: {counts['required_items']} required, "
                                  f"{counts['optional_items']} optional; {project_scope}; "
                                  f"{counts['unknown_projects']} unknown projects")
    elif subcommand == "clear":
        if not cfg.session_summary:
            show_info("No context summary to clear.")
            return
        cfg.session_summary = ""
        cfg.save()
        show_info("Context summary cleared.")
    elif subcommand == "rebuild":
        ok, message = rebuild_context_summary(client, cfg)
        if ok:
            show_info(message)
        else:
            show_error(message)
    else:
        show_error("Usage: /context [status|rebuild|clear]")


def onboard_if_needed(cfg: Config) -> None:
    load_runtime_env(override=True)
    if cfg.onboarded:
        if cfg.cloud and not os.environ.get("OLLAMA_API_KEY"):
            auth_hint_for_cloud()
        return

    console.print("\n[bold cyan]First run setup[/]")
    console.print("Pick a default model once. The CLI will keep using it until you change it with /model or /models.")
    if model_picker(cfg, first_run=True):
        cfg.onboarded = True
        cfg.save()
    else:
        show_info("Setup is still pending. Install or authenticate a model, then restart Algo CLI to try again.")


LESSONS_TOP_K = 5
HARNESS_TOP_K = 6

# Tracks Gemini models we've already shown the workaround notice for this session.
_GEMINI_WORKAROUND_NOTICE_SHOWN: set[str] = set()

READ_ONLY_TOOLS = frozenset(
    {
        "read_file",
        "read_pdf",
        "list_directory",
        "search_files",
        "git_status",
        "git_diff",
        "harness_search",
        "harness_read",
        "harness_stats",
        "available_actions",
        "action_search",
        "memory_get",
        "memory_read",
        "memory_search",
        "memory_status",
        "memory_verify",
        "model_show",
    }
)


def _main_dispatch_dependencies() -> DispatchDependencies:
    """Build canonical dispatcher dependencies while preserving test injection points."""

    dependencies = default_dispatch_dependencies()
    trusted_invoke = dependencies.invoke

    def invoke(name: str, args: dict[str, Any], cfg: Config) -> str:
        if name in TRUSTED_ADAPTER_ACTIONS:
            return trusted_invoke(name, args, cfg)
        return run_tool(name, args, cfg)

    dependencies.invoke = invoke
    dependencies.approve = ask_approval
    return dependencies


PARALLEL_INTERRUPT_GRACE_SECONDS = 2.0
PARALLEL_INTERRUPTED_RESULT = (
    "[interrupted] The user pressed Ctrl+C before this read-only call returned; no result was recorded."
)


def _drain_interrupted_batch(
    future_to_index: dict[Any, int],
    ordered_results: list[DispatchResult | None],
    cancellation: DispatchCancellation,
) -> None:
    """Collect finished results within a bounded grace; unfinished slots stay None."""

    cancellation.cancel("keyboard_interrupt")
    for future in future_to_index:
        future.cancel()
    try:
        futures_wait(list(future_to_index), timeout=PARALLEL_INTERRUPT_GRACE_SECONDS)
    except KeyboardInterrupt:
        pass  # A second Ctrl+C ends the grace period early.
    for future, index in future_to_index.items():
        if not future.done() or future.cancelled():
            continue
        try:
            ordered_results[index] = future.result(timeout=0)
        except BaseException:
            ordered_results[index] = None  # Reported as interrupted so the call still gets a result.


def _parallel_dispatch_allowed(
    calls: list[tuple[str, dict[str, Any]]],
    cfg: Config,
) -> bool:
    """Allow concurrency only for distinct, pure, no-confirmation observations."""

    if len(calls) <= 1 or bool(getattr(cfg, "reflex_enabled", False)):
        return False
    actions = []
    try:
        for name, args in calls:
            if name not in READ_ONLY_TOOLS:
                return False
            action = resolve_action(
                name,
                tool_runtime_args(name, args, cfg),
                cwd=cfg.cwd,
            )
            if (
                action.effect_class is not EffectClass.OBSERVE
                or action.confirmation_mode is not ConfirmationMode.NONE
                or action.idempotency is not IdempotencyClass.PURE
                or action.target.endswith(":unresolved")
            ):
                return False
            actions.append(action)
    except Exception:
        return False
    return len({action.action_digest for action in actions}) == len(actions)


def _terminal_answer_from_tool_calls(tool_calls: list[Any]) -> str | None:
    """Normalize a declared final-answer control call into assistant content."""

    if not tool_calls:
        return None
    normalized = [normalize_tool_call(call) for call in tool_calls]
    if any(name != "final_answer" for name, _args in normalized):
        return None
    answers = [str(args.get("answer") or "").strip() for _name, args in normalized]
    return "\n\n".join(answer for answer in answers if answer)


def configured_embed_dimensions(cfg: Config) -> int | None:
    """Return a valid configured vector width, or None for model default."""
    return harness.resolve_embed_dimensions(cfg)


def make_local_embed_fn(
    cfg: Config, model: str, *, timeout_seconds: float | None = None, bind_identity: bool = False
) -> identity.EmbedFn:
    raise RuntimeError("CLI embedding support is retired; use native Continuum context and lexical reference search.")


# Per-session backend resolution cache. Cloud embeddings are not currently
# served by Ollama Cloud, so all supported embedding work remains local.
_EMBED_BACKEND_CACHE: dict[str, tuple[str, str]] = {}
_EMBED_BACKEND_ANNOUNCED: set[str] = set()


def resolve_embed_backend(cfg: Config) -> tuple[str, str]:
    return "retired", "CLI embedding calls were removed."


def reset_embed_backend_cache() -> None:
    """Clear the resolver cache. For tests and config-change handlers."""
    _EMBED_BACKEND_CACHE.clear()
    _EMBED_BACKEND_ANNOUNCED.clear()


def make_embed_fn(
    cfg: Config, local_model: str, *, bind_identity: bool = False
) -> tuple[identity.EmbedFn, str, str]:
    raise RuntimeError("CLI embedding support is retired; use native Continuum context and lexical reference search.")


def make_maintenance_llm_fn(cfg: Config) -> skills.LLMFn:
    """Closure wrapping the small local maintenance model as a (system, user) -> text fn."""

    def _llm(system: str, user: str) -> str:
        client, model = small_maintenance_client(cfg)
        response = client.chat(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            stream=False,
            think=False,
            keep_alive=cfg.keep_alive,
            options={"temperature": 0.2, "num_ctx": min(cfg.num_ctx, 8192)},
        )
        return get_attr(get_attr(response, "message", {}), "content", "") or ""

    return _llm


def make_local_maintenance_llm_fn(cfg: Config) -> skills.LLMFn | None:
    """Build a maintenance closure that cannot fall back to a cloud provider."""

    resolved = local_maintenance_client(cfg)
    if resolved is None:
        return None
    client, model = resolved

    def _llm(system: str, user: str) -> str:
        response = client.chat(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            stream=False,
            think=False,
            keep_alive=cfg.keep_alive,
            options={"temperature": 0.2, "num_ctx": min(cfg.num_ctx, 8192)},
        )
        return get_attr(get_attr(response, "message", {}), "content", "") or ""

    return _llm


def intuition_embed_fn(cfg: Config) -> identity.EmbedFn | None:
    return None


def capture_intuition_block(
    cfg: Config,
    block_type: str,
    content: str,
    *,
    source: str,
    force: bool = False,
) -> str | None:
    if force:
        show_error("Embedded Intuition is retired; use native Continuum.")
    return None


def handle_icl_command(arg: str, cfg: Config) -> None:
    show_error("Lab-index is retired. Use native Continuum search/context.")


def handle_intuition_command(arg: str, cfg: Config) -> None:
    show_error("Embedded Intuition is retired. Use native Continuum memory.")


def handle_intelligence_command(arg: str = "", cfg: Config | None = None) -> None:
    raw = (arg or "").strip()
    sub, _, rest = raw.partition(" ")
    sub = (sub or "status").lower()
    if sub in {"help", "?"}:
        show_info("Usage: /intelligence [status|query <term>|reindex|init] (alias: /intel)")
        return
    if sub == "init":
        _init_personal_library()
        return
    try:
        from . import intelligence
    except Exception as exc:
        show_error(f"Intelligence layer unavailable: {exc}")
        return

    root = Path(getattr(cfg, "cwd", "") or os.getcwd()).expanduser().resolve()
    if sub == "query":
        term = rest.strip()
        if not term:
            show_error("Usage: /intelligence query <term> (alias: /intel query <term>)")
            return
        graph = intelligence.build_project_graph(root, persist=False)
        rows = intelligence.query_project_graph(graph, term, limit=10)
        console.print(Text.assemble(("Intelligence query:", "muted"), f" {term}"))
        if not rows:
            console.print("  [text]no matches[/]")
            return
        for row in rows:
            kind = str(row.get("kind", "?"))
            path = str(row.get("path", row.get("id", "?")))
            line = row.get("line")
            suffix = f":{line}" if line else ""
            label = str(row.get("qualname") or row.get("module") or row.get("id") or "")
            console.print(Text.assemble("  ", (kind, "primary"), " ", (f"{path}{suffix}", "text"), f" {label}"))
        return

    if sub == "reindex":
        graph = intelligence.build_project_graph(root, persist=True)
        console.print("[muted]Intelligence graph indexed:[/]")
        console.print(Text.assemble("  root   : ", (str(graph.root), "text")))
        console.print(f"  files  : [text]{len(graph.files)}[/]")
        console.print(f"  symbols: [text]{len(graph.symbols)}[/]")
        console.print(f"  imports: [text]{len(graph.imports)}[/]")
        return

    if sub != "status":
        show_error("Usage: /intelligence [status|query <term>|reindex|init] (alias: /intel)")
        return

    exports = set(getattr(intelligence, "__all__", ()))
    capability_names = [
        "build_project_graph",
        "query_project_graph",
        "GraphRAGIndex",
        "DeepResearchEngine",
        "LSPManager",
        "TaskClassifier",
        "MemoryEngine",
    ]
    available = [name for name in capability_names if name in exports or hasattr(intelligence, name)]
    console.print("[muted]Intelligence layer:[/] wired")
    console.print("  commands    : [text]status, query <term>, reindex, init[/]")
    console.print(Text.assemble("  root        : ", (str(root), "text")))
    console.print(f"  module      : [text]{intelligence.__name__}[/]")
    console.print(f"  exports     : [text]{len(exports)}[/]")
    console.print(f"  capabilities: [text]{', '.join(available) if available else 'none'}[/]")
    _print_personal_library()


def _print_personal_library() -> None:
    """Show this user's own catalog and kernels, or how to start them when empty."""
    from .config import CONFIG_DIR
    from .kernels.manifest import load_user_kernels
    from .pattern_catalog import parse_patterns

    catalog = CONFIG_DIR / "ALGO.md"
    user_kernels = load_user_kernels()
    patterns: int | None = None
    if catalog.is_file():
        try:
            patterns = len(parse_patterns(catalog.read_text(encoding="utf-8")))
        except (OSError, UnicodeDecodeError, ValueError):
            patterns = None
    console.print("[muted]Your library:[/]")
    if not catalog.is_file():
        console.print("  catalog     : [text]empty[/]")
    elif patterns is None:
        console.print(Text.assemble("  catalog     : ", (f"{catalog} (could not be parsed)", "text")))
    else:
        console.print(Text.assemble("  catalog     : ", (f"{patterns} patterns in {catalog}", "text")))
    console.print(f"  kernels     : [text]{len(user_kernels.kernels) or 'none'}[/]")
    for issue in user_kernels.issues:
        console.print(Text.assemble("  issue       : ", (str(issue), "text")))
    if not catalog.is_file() or not user_kernels.kernels:
        console.print("[muted]Build your own:[/]")
        if not catalog.is_file() or not user_kernels.path.is_file():
            console.print("  - run /intelligence init to create a starter catalog and kernel file")
        console.print(Text(f"  - add patterns to {catalog}, then /harness refresh"))
        console.print(Text(f"  - declare kernels in {user_kernels.path} (see /kernel help)"))


def _init_personal_library() -> None:
    """Create this user's empty catalog and kernel file; never overwrite existing ones."""
    from .config import CONFIG_DIR
    from .harness import _algo_cli_docs_dir
    from .kernels.manifest import USER_KERNELS_FILENAME, user_kernels_dir

    catalog = CONFIG_DIR / "ALGO.md"
    kernels_file = user_kernels_dir() / USER_KERNELS_FILENAME
    template = _algo_cli_docs_dir() / "ALGO.md"
    if catalog.exists():
        show_info(f"Catalog already exists: {catalog}")
    elif not template.is_file():
        show_error(f"Catalog template is missing from this install: {template}")
    else:
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_text(template.read_text(encoding="utf-8"), encoding="utf-8")
        show_info(f"Created catalog: {catalog}")
    if kernels_file.exists():
        show_info(f"Kernel file already exists: {kernels_file}")
    else:
        kernels_file.parent.mkdir(parents=True, exist_ok=True)
        kernels_file.write_text('{\n  "kernels": []\n}\n', encoding="utf-8")
        show_info(f"Created kernel file: {kernels_file}")


USER_KERNEL_EXAMPLE = """{
  "kernels": [
    {
      "name": "my-summarizer",
      "description": "What this kernel does.",
      "modules": ["my_kernels.summarize"],
      "actions": [],
      "slash_commands": ["/kernel show my-summarizer"],
      "safety_level": "low",
      "status": "preview"
    }
  ]
}"""


def handle_kernel_command(arg: str = "") -> None:
    from .kernels.manifest import audit_kernels, get_kernel, list_kernels, render_kernel_audit

    raw = (arg or "").strip()
    sub, _, rest = raw.partition(" ")
    sub = (sub or "list").lower()

    if sub in {"help", "?"}:
        from .kernels.manifest import user_kernels_dir

        show_info("Usage: /kernel list | /kernel show NAME | /kernel check [NAME]")
        console.print(Text(f"Add your own kernels in {user_kernels_dir() / 'kernels.json'}:"))
        console.print(USER_KERNEL_EXAMPLE, markup=False, highlight=False)
        console.print("Modules are imported from that folder, e.g. my_kernels/summarize.py.")
        return

    if sub == "list":
        from .kernels.manifest import load_user_kernels

        specs = list_kernels()
        console.print("Built-in kernels:")
        for spec in specs:
            if spec.source == "built-in":
                console.print(Text(f"  {spec.name} ({spec.status}/{spec.safety_level}) - {spec.description}"))
        user_catalog = load_user_kernels()
        console.print("Your kernels:")
        if not user_catalog.kernels:
            console.print(Text(f"  none yet - declare them in {user_catalog.path} (/kernel help shows the format)"))
        for spec in user_catalog.kernels:
            console.print(Text(f"  {spec.name} ({spec.status}/{spec.safety_level}) - {spec.description}"))
        for issue in user_catalog.issues:
            console.print(Text(f"  issue: {issue}"))
        return

    if sub == "show":
        name = rest.strip().lower()
        if not name:
            show_error("Usage: /kernel show NAME")
            return
        selected_spec = get_kernel(name)
        if selected_spec is None:
            show_error(f"Unknown kernel: {name}")
            return
        console.print(Text(f"Kernel: {selected_spec.name}"))
        console.print(Text(f"Description: {selected_spec.description}"))
        console.print(Text(f"Status: {selected_spec.status}"))
        console.print(Text(f"Safety: {selected_spec.safety_level}"))
        console.print("Modules:")
        for module in selected_spec.modules:
            console.print(Text(f"  - {module}"))
        console.print("Actions:")
        for action in selected_spec.actions:
            console.print(Text(f"  - {action}"))
        console.print("Slash commands:")
        for command in selected_spec.slash_commands:
            console.print(Text(f"  - {command}"))
        console.print(Text(f"Readiness: /kernel check {selected_spec.name}"))
        return

    if sub == "check":
        check_name = rest.strip().lower() or None
        try:
            audits = audit_kernels(check_name)
        except KeyError as exc:
            show_error(str(exc).strip("'"))
            return
        console.print(Text(render_kernel_audit(audits)))
        return

    show_error("Usage: /kernel list | /kernel show NAME | /kernel check [NAME]")


def maybe_crystallize_skills(
    cfg: Config,
    *,
    receipt_authority: Any | None = None,
    anchor_store: Any | None = None,
) -> None:
    """Every N substantive runs, review recent run history and crystallize new skills."""
    if not cfg.skill_crystallize_enabled:
        return
    if cfg.runs_since_crystallize < max(1, int(cfg.skill_crystallize_every)):
        return
    from .continuum_memory import selected
    from .grace_memory_receipts import ElsieReceiptError

    protected = selected(cfg)
    llm_fn = make_local_maintenance_llm_fn(cfg) if not protected else (lambda _system, _user: "[]")
    if llm_fn is None:
        return
    cfg.runs_since_crystallize = 0
    cfg.save()
    show_info("Crystallizing skills from recent runs…")
    try:
        result = skills.crystallize(
            llm_fn,
            protected=protected,
            receipt_authority=receipt_authority,
            anchor_store=anchor_store,
        )
    except (ElsieReceiptError, OSError, ValueError):
        if not protected:
            raise
        cfg.skill_crystallize_enabled = False
        try:
            cfg.save()
        except OSError:
            pass
        show_error("Protected skill history could not be authenticated; automatic crystallization was disabled.")
        return
    quarantined = result.get("quarantined", [])
    if quarantined:
        show_info(
            f"Quarantined {len(quarantined)} skill candidate(s): {', '.join(quarantined)}. "
            "Review with /skills status, then use /skills approve NAME to promote one."
        )
    else:
        show_info(f"No skill candidates quarantined ({result.get('reason', 'nothing qualified')}).")


def ensure_harness_index(cfg: Config, local_names: list[str] | None = None, *, max_records: int = 0) -> bool:
    """Prepare lexical reference records without an embedding provider."""
    return bool(harness.load_index().get("records"))


def _parse_benchmark_embed_args(arg: str) -> tuple[int, str | None]:
    count = 20
    model: str | None = None
    tokens = arg.split()[1:] if arg else []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token == "--count" and i + 1 < len(tokens):
            try:
                count = max(1, int(tokens[i + 1]))
            except ValueError:
                pass
            i += 2
        elif token == "--model" and i + 1 < len(tokens):
            model = tokens[i + 1]
            i += 2
        else:
            i += 1
    return count, model


def _synthetic_embed_text(index: int) -> str:
    base = (
        "Title: Synthetic harness record\n"
        "Kind: skill\n"
        "Path: synthetic/record_{i}.md\n"
        "Summary: This is a synthetic benchmark record approximating the length of a "
        "typical harness preamble. It exercises tokenization, batching, and Ollama "
        "embed round-trip overhead under a controlled workload."
    ).format(i=index)
    return base + " " + ("filler " * 30)


def run_harness_benchmark_embed(cfg: Config, arg: str) -> None:
    show_error("Embedding benchmarks are retired; no model call was made.")


def ensure_lessons_index(cfg: Config) -> bool:
    return False


def _model_round_indices(max_iterations: int | None) -> Iterator[int]:
    """Yield work-round indices; a bounded budget adds one extra finalization round."""

    if max_iterations is None:
        index = 0
        while True:
            yield index
            index += 1
    else:
        yield from range(max_iterations + 1)


GENERATION_INTERRUPTED_MARKER = "\n\n[response interrupted by user]"
STREAM_INTERRUPTED_MARKER = "\n\n[response incomplete: provider stream interrupted; no final answer accepted]"


def generation_interrupted_message(exc: BaseException) -> str:
    if getattr(exc, "partial_output_kept", False):
        return "Generation interrupted. Partial response kept in the conversation."
    if getattr(exc, "no_response_text", False):
        return "Generation interrupted. No response text was received."
    return "Generation interrupted."


def repl_error_hint(exc: BaseException, cfg: Config) -> str | None:
    # httpx (used by the Ollama client) and urllib raise their own classes, so match on
    # the class name as well as the stdlib hierarchy.
    name = type(exc).__name__
    if isinstance(exc, TimeoutError) or "Timeout" in name:
        return "the request timed out; retry, or pick a smaller or faster model with /model"
    if isinstance(exc, ConnectionError) or name in {"ConnectError", "URLError", "RemoteProtocolError"}:
        if routes_to_xai(cfg) or routes_to_chatgpt(cfg) or uses_ollama_cloud(cfg):
            return "could not reach the provider; check your network connection"
        return f"could not reach Ollama at {cfg.host}; is `ollama serve` running?"
    status = getattr(exc, "status_code", None)
    if status == 404 and "not found" in str(exc).lower():
        # A signed-in local daemon serves ":cloud" tags only after `ollama pull`, so only direct
        # provider routes skip the pull hint.
        if uses_ollama_cloud(cfg) or routes_to_xai(cfg) or routes_to_chatgpt(cfg):
            return f"check the model name `{cfg.model}` or choose an available model with /models"
        return f"pull it with `ollama pull {cfg.model}` or choose another with /models"
    return None


def show_repl_error(exc: BaseException, cfg: Config) -> None:
    show_error(str(exc) or type(exc).__name__, error_class=type(exc).__name__, hint=repl_error_hint(exc, cfg))


def _model_wait_is_local(cfg: Config) -> bool:
    # A ":cloud" model served through a signed-in local daemon never loads local weights.
    return not (
        uses_ollama_cloud(cfg)
        or is_cloud_model_name(cfg.model)
        or routes_to_xai(cfg)
        or routes_to_chatgpt(cfg)
    )


def agent_loop(
    client: Client,
    cfg: Config,
    user_message: str,
    *,
    _receipt_key_store: Any | None = None,
    _receipt_anchor_store: Any | None = None,
) -> None:
    """Run one interactive turn; keep status bar visible for the whole generation."""
    from . import sticky_status

    # False until the turn is accepted, so an early return is never read as success.
    setattr(cfg, "_turn_completed_normally", False)

    show_sticky_status = json_sink() is None
    if show_sticky_status:
        sticky_status.start(lambda: sticky_status.FooterLine(
            build_status_toolbar(cfg), build_prompt_style(theme_colors(cfg.theme)),
        ))
    try:
        _agent_loop_body(
            client,
            cfg,
            user_message,
            _receipt_key_store=_receipt_key_store,
            _receipt_anchor_store=_receipt_anchor_store,
        )
    finally:
        if show_sticky_status:
            sticky_status.stop()


def _agent_loop_body(
    client: Client,
    cfg: Config,
    user_message: str,
    *,
    _receipt_key_store: Any | None = None,
    _receipt_anchor_store: Any | None = None,
) -> None:
    agent_loop_started = time.perf_counter()
    from .protected_memory_preflight import (
        ProtectedMemoryPreflightError,
        prepare_protected_auxiliary_state,
    )

    try:
        prepare_protected_auxiliary_state(
            cfg,
            receipt_key_store=_receipt_key_store,
            receipt_anchor_store=_receipt_anchor_store,
        )
    except ProtectedMemoryPreflightError:
        show_error("This turn stopped before model execution because Continuum-protected auxiliary state is unavailable.")
        return
    from . import continuum_memory

    try:
        continuum_memory_authority = continuum_memory.selected(cfg)
        if continuum_memory_authority:
            continuum_memory.doctor(cfg)
    except continuum_memory.ContinuumMemoryError:
        show_error("Continuum Memory preflight failed; this turn stopped before model execution. No fallback was used.")
        return
    external_memory_authority = continuum_memory_authority
    required_memory_protection = continuum_memory_authority
    if json_sink() is None:
        console.rule(style="border")
    persisted_user_message = user_message
    flash = _model_info_module.is_flash_cloud(cfg.model) and not (routes_to_xai(cfg) or routes_to_chatgpt(cfg))
    if flash:
        setattr(cfg, "_flash_task_budget", model_profile.flash_task_budget(user_message))
    context_query_message = user_message
    optional_context_blocks: list[OptionalContextBlock] = []
    system_source_tokens: dict[str, int] = {}
    optional_source_tokens: dict[str, int] = {}
    guidance_tools: set[str] = set()
    broker_omitted_contexts: list[str] = []
    reconciliation_guidance = reconciliation.guidance_for_prompt(user_message)
    if reconciliation_guidance:
        optional_context_blocks.append(
            OptionalContextBlock("reconciliation", "Structured Reconciliation", reconciliation_guidance)
        )
    active_tools = select_tools_for_prompt(
        user_message, ALL_TOOLS, decision_coordinator=cfg.decision_routing_mode == "jev",
    )
    active_schema_tokens = estimate_tool_schema_tokens(active_tools)
    full_schema_tokens = estimate_tool_schema_tokens(ALL_TOOLS)
    schema_reduction_pct = round(
        100.0 * (full_schema_tokens - active_schema_tokens) / max(1, full_schema_tokens),
        3,
    )
    cfg.context_state["tool_context"] = {
        "catalog_tools": len(ALL_TOOLS),
        "visible_tools": len(active_tools),
        "schema_tokens": active_schema_tokens,
        "full_schema_tokens": full_schema_tokens,
        "reduction_pct": schema_reduction_pct,
    }
    record_perf_event(
        "tool_context",
        catalog_tools=len(ALL_TOOLS),
        visible_tools=len(active_tools),
        schema_tokens=active_schema_tokens,
        full_schema_tokens=full_schema_tokens,
        reduction_pct=schema_reduction_pct,
    )
    for changed_path in _changed_plaintext_identity_files(
        protected=external_memory_authority,
    ):
        show_info(f"↻ identity updated · {changed_path.name}")
    # Continuum owns memory; local references use lexical retrieval only.
    try:
        _active_model_info = _model_info_module.resolve_model_info(cfg, client)
    except Exception:
        _active_model_info = _model_info_module.resolve_model_info(cfg, None)
    _turn_local_models: list[str] = []
    if not cfg.cloud and not routes_to_xai(cfg) and not routes_to_chatgpt(cfg):
        _turn_local_models = local_model_names(cfg)
    retrieved_lessons: list[str] | None = []
    from .session_mode import active_mode, completion_recovery_limit, work_iteration_limit
    harness_tools_available = any(getattr(tool, "__name__", "").startswith("harness_") for tool in active_tools)
    reference_provenance = "harness-reference-index"
    if active_mode(cfg) != "execute" and (json_sink() is None or harness_tools_available):
        reference_index = harness.retrieval_index(protected_memory=external_memory_authority)
        if reference_index.get("retrieval_backend") == "lexical":
            reference_provenance = "harness-lexical-index"
        retrieved_context = harness.search_index(
            context_query_message, limit=HARNESS_TOP_K,
            pattern_context=harness.runtime_pattern_context(active_tools=active_tools), index=reference_index,
        )
        context_block = harness.format_retrieved_context(retrieved_context)
        if context_block:
            optional_context_blocks.append(OptionalContextBlock("harness", "Relevant References", context_block))
    if getattr(cfg, "reasoning_chat_enabled", False):
        if json_sink() is None:
            show_info(f"↳ reasoning preflight ({cfg.reasoning_mode})…")
        plan_block = reasoning_bridge.maybe_reasoning_plan(cfg, client, persisted_user_message)
        if plan_block:
            optional_context_blocks.append(OptionalContextBlock("reasoning", "", plan_block))
    context_policies: dict[
        str,
        tuple[int, str, str, str],
    ] = {
        "reconciliation": (
            120,
            "runtime_reconciliation",
            "session",
            "reconciliation-runtime",
        ),
        "memory": (
            110,
            "governed_memory",
            "workspace",
            "julia-memory-runtime",
        ),
        "code": (
            100,
            "code_retrieval",
            "workspace",
            "code-rag-index",
        ),
        "harness": (
            90,
            "harness_retrieval",
            "workspace",
            reference_provenance,
        ),
        "index-compute-lab": (
            80,
            "knowledge_graph",
            "workspace",
            "index-compute-lab",
        ),
        "reasoning": (
            70,
            "reasoning_plan",
            "session",
            "reasoning-preflight",
        ),
        "intuition": (
            50,
            "heuristic_memory",
            "workspace",
            "intuition-runtime",
        ),
    }
    context_titles = {
        "intuition": "Heuristic Intuition Memory",
        "reasoning": "Reasoning Preflight",
    }
    broker_sources: list[agent_context.AgentContextSource] = []
    for index, optional_block in enumerate(optional_context_blocks):
        (
            priority,
            trust,
            scope,
            provenance,
        ) = context_policies.get(
            optional_block.name,
            (
                40,
                "harness_retrieval",
                "workspace",
                "runtime-context",
            ),
        )
        broker_sources.append(
            agent_context.AgentContextSource(
                name=optional_block.name,
                title=(
                    optional_block.title
                    or context_titles.get(
                        optional_block.name,
                        optional_block.name.replace("-", " ").title(),
                    )
                ),
                body=optional_block.body,
                priority=priority,
                trust=trust,
                scope=scope,
                freshness_rank=max(
                    0,
                    1_000 - index,
                ),
                provenance=provenance,
                answerable=bool(optional_block.body.strip()),
            )
        )
    try:
        context_admission = agent_context.admit_agent_context_sources(
            broker_sources,
            allowed_scopes={
                "global",
                "workspace",
                "session",
            },
        )
        optional_context_blocks = [
            OptionalContextBlock(
                source.name,
                "",
                source.render(),
            )
            for source in context_admission.sources
        ]
        broker_omitted_contexts = list(context_admission.omitted_sources)
        cfg.context_state["context_broker"] = {
            "schema_version": (agent_context.AGENT_CONTEXT_SCHEMA_VERSION),
            "admitted_sources": [source.name for source in context_admission.sources],
            "omitted_sources": broker_omitted_contexts,
            "source_metadata": [item.payload() for item in context_admission.source_metadata],
        }
    except agent_context.AgentContextError as exc:
        logger.debug(
            "Context broker rejected optional chat context: %s",
            exc,
        )
        broker_omitted_contexts = [block.name for block in optional_context_blocks]
        optional_context_blocks = []
        cfg.context_state["context_broker"] = {
            "schema_version": (agent_context.AGENT_CONTEXT_SCHEMA_VERSION),
            "admitted_sources": [],
            "omitted_sources": broker_omitted_contexts,
            "error": type(exc).__name__,
        }
    active_user_message = {"role": "user", "content": persisted_user_message}
    cfg.messages.append(active_user_message)
    max_iterations = work_iteration_limit(cfg)
    recovery_limit = completion_recovery_limit(cfg, bounded_default=MAX_COMPLETION_RECOVERY_ROUNDS)
    # Model-aware params: adapt num_ctx/temperature/reflection cadence to the
    # active model's size + provider, honoring any explicit user overrides.
    if getattr(cfg, "model_adaptive", True):
        _profile_params = model_profile.effective_params(cfg, _active_model_info)
        if model_profile.promote_stale_remote_context(cfg, _active_model_info):
            _profile_params = model_profile.EffectiveParams(
                num_ctx=int(cfg.num_ctx),
                temperature=_profile_params.temperature,
                tool_think_every=_profile_params.tool_think_every,
                adapted_fields=_profile_params.adapted_fields,
            )
        if _profile_params.adapted_fields and json_sink() is None:
            show_info(
                f"↳ model-adaptive ({', '.join(_profile_params.adapted_fields)}): "
                f"ctx={_profile_params.num_ctx} temp={_profile_params.temperature} "
                f"reflect={_profile_params.tool_think_every}"
            )
    else:
        _profile_params = model_profile.EffectiveParams(
            num_ctx=int(cfg.num_ctx),
            temperature=float(cfg.temperature),
            tool_think_every=max(1, int(cfg.tool_think_every)),
            adapted_fields=(),
        )
    reflection_interval = max(1, _profile_params.tool_think_every)
    tool_calls_since_reflection = 0
    from .decision_checkpoints import TaskCheckpoints, checkpoint_notice
    checkpoints = TaskCheckpoints(
        cfg, persisted_user_message, {tool.__name__ for tool in active_tools}, dispatch_action,
        notify=(lambda receipt: show_info(checkpoint_notice(receipt))) if json_sink() is None else None,
    )
    run_started = time.perf_counter()
    run_tool_calls: list[dict[str, Any]] = []
    final_content = ""
    turn_completed_normally = False
    iterations_used = 0
    context_selection_notified = False
    small_context_ledger: small_context.SmallContextLedger | None = None
    small_context_notified = False
    completion_nudged = False
    completion_recovery_rounds = 0
    structural_finalization_pending = False
    no_progress_tool_rounds = 0
    progress_guard = tool_progress.ToolProgressGuard(str(cfg.cwd))
    progress_stop_reason = ""
    setattr(cfg, "_tool_progress_stop_reason", "")
    # Progress is counted per action: an identical call blocked repeatedly stalls
    # the turn even when other calls in the same batch execute.
    blocked_action_counts: dict[str, int] = {}
    blocked_boundary_sent = False
    begin_tool_turn(cfg)
    turn_text_received = False
    next_round_trigger = "initial_plan"
    tool_ms_since_previous_round = 0.0
    loop_state = nathan_provider_protocol.ProviderToolLoopState()

    def record_protocol_dispatch(
        name: str,
        args: dict[str, Any],
        tool_call_id: str | None,
    ) -> None:
        try:
            action = resolve_action(name, args, cwd=cfg.cwd)
            mutating = action.effect_class is not EffectClass.OBSERVE
        except Exception:
            mutating = True
        loop_state.record_tool_dispatch(
            tool_call_id,
            mutating=mutating,
        )

    def _round_context_sources(
        request_messages: list[dict[str, Any]],
        system_prompt: str,
    ) -> dict[str, Any]:
        """Partition the estimated request without rereading any context source."""

        conversation_tokens = 0
        tool_result_tokens = 0
        artifact_referenced_chars = 0
        for message in request_messages[1:]:
            tokens = estimate_message_tokens(message)
            if message.get("role") == "tool":
                tool_result_tokens += tokens
                content = str(message.get("content") or "")
                if "artifact://private/v1/" in content or "receipt://sha256/" in content:
                    artifact_referenced_chars += len(content)
            else:
                conversation_tokens += tokens
        identity_tokens = system_source_tokens.get("identity", 0)
        memory_tokens = system_source_tokens.get("memory", 0)
        system_tokens = estimate_message_tokens({"role": "system", "content": system_prompt})
        optional_memory_tokens = sum(optional_source_tokens.get(name, 0) for name in ("memory", "intuition"))
        return {
            "identity": identity_tokens,
            "policy_and_runtime": max(0, system_tokens - identity_tokens - memory_tokens),
            "repository_instructions": optional_source_tokens.get("code", 0),
            "tool_schemas": 0 if finalization_turn else active_schema_tokens,
            "harness_rag": optional_source_tokens.get("harness", 0),
            "memory": memory_tokens + optional_memory_tokens,
            "knowledge_graph": optional_source_tokens.get("index-compute-lab", 0),
            "conversation": max(0, conversation_tokens - sum(optional_source_tokens.values())),
            "tool_results": tool_result_tokens,
            # A shell command's name does not turn its output into verification evidence.
            "verification_receipts": 0,
            "other_optional": sum(
                value
                for name, value in optional_source_tokens.items()
                if name not in {"code", "harness", "index-compute-lab", "memory", "intuition"}
            ),
            "artifact_referenced_chars": artifact_referenced_chars,
        }

    def _fit_request_user_message(system_prompt: str) -> tuple[str, int, list[str], list[str]]:
        nonlocal small_context_ledger, small_context_notified
        base_used = estimate_usage_with_system_prompt(system_prompt, cfg, tools=active_tools)
        if not any(message is active_user_message for message in cfg.messages):
            base_used += estimate_message_tokens(active_user_message)
        _used, _total, _remaining, runtime_cap, _native = context_status(
            cfg,
            client=client,
            model_info=_active_model_info,
            usage_override=base_used,
        )
        checkpoint_context = checkpoints.context_for_request()
        base_message = persisted_user_message + checkpoint_context
        adjusted_base_used = base_used + estimate_text_tokens(checkpoint_context)
        live_optional_blocks = optional_context_blocks
        if optional_context_blocks and small_context.is_small_context(runtime_cap):
            if small_context_ledger is None:
                try:
                    small_context_ledger = small_context.write_ledger(
                        model=cfg.model,
                        runtime_cap=runtime_cap,
                        cwd=str(cfg.cwd),
                        base_message=persisted_user_message,
                        optional_blocks=optional_context_blocks,
                        session_summary=cfg.session_summary,
                        messages=cfg.messages,
                        protected_memory=external_memory_authority,
                    )
                except OSError as exc:
                    logger.debug("Small-context ledger write failed: %s", exc)
            if small_context_ledger is not None:
                trigger = small_context.refresh_trigger(small_context_ledger)
                base_message = f"{persisted_user_message}\n\n{trigger}" + checkpoint_context
                adjusted_base_used += estimate_text_tokens("\n\n" + trigger)
                if not small_context_notified and json_sink() is None:
                    show_info(f"↳ small-context ledger: {small_context_ledger.path}")
                    small_context_notified = True
        fitted, included, omitted, optional_used = fit_optional_context_blocks(
            base_message,
            live_optional_blocks,
            base_used_tokens=adjusted_base_used,
            runtime_cap=runtime_cap,
            model_info=_active_model_info,
            source_token_counts=optional_source_tokens,
        )
        omitted = list(
            dict.fromkeys(
                [
                    *broker_omitted_contexts,
                    *omitted,
                ]
            )
        )
        return fitted, adjusted_base_used + optional_used, included, omitted

    try:
        execution_scope = execution_guardrails.begin_execution_scope(cfg.cwd)
    except execution_guardrails.ExecutionGuardrailError as exc:
        show_error(f"Cannot start a safe execution scope: {exc}")
        return

    from .nathan_program_runtime import authorization_for_actions

    _program_auth_missing = object()
    _previous_program_authorization = getattr(cfg, "_algo_program_authorization", _program_auth_missing)
    setattr(
        cfg,
        "_algo_program_authorization",
        # Ordinary chat deliberately owns the full registered capability
        # ceiling so action_search can defer schemas without making actions
        # unreachable. Restricted Agent Blocks bind their narrower tool set in
        # agent_pipeline; discovery never bypasses either ceiling or approval.
        authorization_for_actions(tuple(TOOL_MAP)),
    )

    try:
        # Keep the configured tool/model iteration ceiling strict, but reserve
        # one tool-free response turn when the final capped iteration leaves a
        # verified state. This prevents a correct run from being reported as
        # partial solely because its verifier consumed the last work turn.
        # YOLO leaves work ceilings unset. Evidence-progress detection still
        # redirects repetitive inspection and ends a persistently stalled turn.
        for _ in _model_round_indices(max_iterations):
            checkpoints.start_if_due()
            context_build_started = agent_loop_started if iterations_used == 0 else time.perf_counter()
            recovery_finalization = (
                completion_nudged
                and recovery_limit is not None
                and completion_recovery_rounds >= recovery_limit
            )
            if recovery_finalization and not progress_stop_reason and (max_iterations is None or _ < max_iterations):
                completion = execution_guardrails.completion_decision()
                if not completion.allowed:
                    completion = execution_guardrails.auto_verify_working_tree(cfg.cwd)
                    if completion.allowed:
                        show_info("Auto-verified the last workspace mutation with git diff --check.")
                if not completion.allowed:
                    final_content = ""
                    show_error(
                        "Completion blocked: verification recovery exhausted after "
                        f"{recovery_limit} model rounds. Workspace changes are retained; "
                        "no successful task completion is claimed."
                    )
                    break
            finalization_turn = bool(progress_stop_reason) or structural_finalization_pending or recovery_finalization or (
                max_iterations is not None and _ == max_iterations
            )
            if finalization_turn:
                if no_progress_tool_rounds and not progress_stop_reason:
                    show_error(
                        "Max tool iterations reached "
                        f"({max_iterations if max_iterations is not None else 'unlimited'}) "
                        "with actions still blocked before execution. No successful task completion is claimed."
                    )
                    break
                completion = execution_guardrails.completion_decision()
                if not completion.allowed and not progress_stop_reason:
                    limit_hint = (
                        "Verification recovery is exhausted before a passing workspace verifier."
                        if recovery_limit is not None and max_iterations is None
                        else f"Max tool iterations reached ({max_iterations}) before successful "
                        "post-mutation verification. Use /toolmax to raise or lower the limit."
                    )
                    show_error(limit_hint)
                    break
                optional_context_blocks.clear()
                cfg.messages.append(
                    {
                        "role": "user",
                        "content": (
                            tool_progress.ProgressBoundary(True, progress_stop_reason).prompt()
                            if progress_stop_reason else
                            "[Internal finalization turn] "
                            + ("Automatic structural verification has finished. " if structural_finalization_pending else
                               "The " + ("verification recovery" if recovery_finalization else "configured work-iteration")
                               + " budget is exhausted. ")
                            + "The mutation-completion gate has no outstanding check; "
                            "this alone does not prove the user's task is complete. Do not call more tools. "
                            "Describe the observed result, verification actually performed, and remaining blockers. "
                            "Never describe an unexecuted action as completed."
                        ),
                    }
                )
            if completion_nudged and not finalization_turn:
                completion_recovery_rounds += 1
            iterations_used += 1
            chars_before_prune = sum(len(str(message.get("content") or "")) for message in cfg.messages)
            prune_stale_tool_messages(cfg)
            chars_after_prune = sum(len(str(message.get("content") or "")) for message in cfg.messages)
            superseded_chars = max(0, chars_before_prune - chars_after_prune)
            from .prompt_guidance import task_tool_names

            guidance_tools.update(task_tool_names(cfg.messages, persisted_user_message))
            try:
                system_prompt = build_system_prompt(
                    cfg,
                    retrieved_lessons=retrieved_lessons,
                    active_model_info=_active_model_info,
                    user_message=persisted_user_message,
                    source_token_counts=system_source_tokens,
                    guidance_tools=guidance_tools,
                )
            except Exception as exc:
                if not required_memory_protection:
                    raise
                logger.debug(
                    "Required Continuum Memory system context failed: %s",
                    type(exc).__name__,
                )
                show_error("This turn stopped before model execution because required protected memory is unavailable.")
                break
            request_user_message, precomputed_used, included_contexts, omitted_contexts = _fit_request_user_message(
                system_prompt
            )
            if maybe_compact_context(
                client,
                cfg,
                precomputed_used=precomputed_used,
                model_info=_active_model_info,
            ):
                invalidate_context_usage_cache()
                try:
                    system_prompt = build_system_prompt(
                        cfg,
                        retrieved_lessons=retrieved_lessons,
                        active_model_info=_active_model_info,
                        user_message=persisted_user_message,
                        source_token_counts=system_source_tokens,
                        guidance_tools=guidance_tools,
                    )
                except Exception as exc:
                    if not required_memory_protection:
                        raise
                    logger.debug(
                        "Required Continuum Memory compacted context failed: %s",
                        type(exc).__name__,
                    )
                    show_error(
                        "This turn stopped before model execution because required protected memory is unavailable."
                    )
                    break
                request_user_message, precomputed_used, included_contexts, omitted_contexts = _fit_request_user_message(
                    system_prompt
                )
            request_messages = [{"role": "system", "content": system_prompt}] + cfg.messages
            rendered_user_message = {"role": "user", "content": request_user_message}
            for i, message in enumerate(request_messages):
                if message is active_user_message:
                    request_messages[i] = rendered_user_message
                    break
            else:
                # Compaction may drop the active request. Restore it only in the
                # provider request; runtime nudges and persisted history stay intact.
                request_messages.insert(1, rendered_user_message)
            if optional_context_blocks and not context_selection_notified and json_sink() is None:
                if included_contexts:
                    show_info(f"↳ auto context attached: {', '.join(included_contexts)}")
                if omitted_contexts:
                    show_info(f"↳ context budget omitted: {', '.join(omitted_contexts)}")
                context_selection_notified = True
            thinking_text = ""
            content_text = ""
            tool_calls: list[Any] = []
            message_signature: str | None = None
            completion_pending_before_response = (
                not progress_stop_reason and not execution_guardrails.completion_decision().allowed
            )

            # Use the model's real context window when known; cap at the
            # model-adaptive window (which already honors user overrides and the
            # native ceiling).
            _model_ctx = _model_info_module.get_context_length(_active_model_info)
            if flash and cfg.model_adaptive:
                # Advice can request a wider working window, never additional tools or permissions.
                if checkpoints.resource_hint == "deep":
                    setattr(cfg, "_flash_task_budget", max(getattr(cfg, "_flash_task_budget", 0), 131072))
                _profile_params = model_profile.effective_params(cfg, _active_model_info)
            _effective_ctx = min(_profile_params.num_ctx, _model_ctx) if _model_ctx else _profile_params.num_ctx
            # Gemini-3 ignores think=False at the SDK layer (model thinks by default
            # at MINIMAL levels and still requires thought_signature on every
            # functionCall). Disable thinking on our side AND collapse prior tool_call
            # history into content turns. Pending Ollama PR #14676 / issue #14567.
            _think: str | bool
            if flash:
                _think = model_profile.flash_thinking(
                    cfg, cfg.model, _active_model_info, getattr(cfg, "_flash_task_budget"), checkpoints.resource_hint,
                )
            elif _model_info_module.is_gemini_model(cfg.model):
                _think = False
                request_messages = collapse_tool_history_for_gemini(request_messages)
                if cfg.model not in _GEMINI_WORKAROUND_NOTICE_SHOWN:
                    _GEMINI_WORKAROUND_NOTICE_SHOWN.add(cfg.model)
                    show_info(
                        f"Note: {cfg.model} is using a tool-call workaround pending "
                        "Ollama issue #14567. Tool history is collapsed into content "
                        "turns instead of native functionCall parts — slight reasoning "
                        "tradeoff but tool use works end-to-end."
                    )
            else:
                _think = cfg.show_thinking and _model_info_module.supports_thinking(_active_model_info)
            chat_options: dict[str, Any] = {
                "num_ctx": _effective_ctx,
                "temperature": _profile_params.temperature,
                # num_keep pins the system prompt in the KV cache slot so it is
                # never evicted by sliding-window truncation during long sessions.
                "num_keep": estimate_text_tokens(system_prompt),
            }
            if routes_to_chatgpt(cfg):
                chat_options["reasoning_effort"] = chatgpt_client.reasoning_effort_for_model(
                    cfg.model, cfg.chatgpt_reasoning_efforts
                )
                chat_options["recover_partial_answer"] = True
            status = None
            if json_sink() is None:
                from .display import model_wait_status

                status = model_wait_status(cfg.model, local=_model_wait_is_local(cfg))
                status.start()
            stream_started = False
            stream_error: Exception | None = None
            provider_metrics: dict[str, Any] = {}
            context_build_ms = (time.perf_counter() - context_build_started) * 1000
            model_started = time.perf_counter()
            loop_state.begin_model_round(_)
            stream: Any = None
            try:
                def continue_text(prefix: str) -> Any:
                    return client.chat(
                        model=cfg.model,
                        messages=[*request_messages, {"role": "assistant", "content": prefix},
                                  {"role": "user", "content": (
                                      "Your text was cut off. Finish only that answer, without tools. "
                                      "Begin with this exact overlap (JSON string), then add the missing text: "
                                      + json.dumps(prefix[-48:])
                                  )}],
                        tools=[], stream=True, think=False, keep_alive=cfg.keep_alive,
                        options={**chat_options, "num_predict": 4096},
                    )

                stream = model_stream.recover_model_stream(
                    lambda: model_stream.chat(
                        client,
                        model=cfg.model,
                        messages=request_messages,
                        tools=[] if finalization_turn else provider_tools(active_tools),
                        stream=True,
                        think=_think,
                        keep_alive=cfg.keep_alive,
                        options=chat_options,
                    ),
                    retries=not routes_to_chatgpt(cfg),
                    continue_text=continue_text if not (routes_to_chatgpt(cfg) or routes_to_xai(cfg)) else None,
                )

                for chunk in stream:
                    if status is not None:
                        status.stop()
                        status = None
                    response_retry = get_attr(chunk, "response_retry", None)
                    model_retry = get_attr(chunk, "model_retry", None)
                    if isinstance(model_retry, dict):
                        finish_thinking_block()
                        thinking_text = ""
                        show_info(
                            f"Model returned no usable answer ({model_retry['reason']}); "
                            f"retrying inference ({model_retry['attempt']}/{model_retry['max_retries']}). "
                            "No tool actions will be replayed."
                        )
                    if get_attr(chunk, "response_recovery", None):
                        finish_thinking_block()
                        show_info("Continuing interrupted answer once, without tools. Completed actions will not be replayed.")
                        record_perf_event("stream_recovery", model=cfg.model, phase="text_continuation",
                                          status="attempted", reason=get_attr(chunk, "response_recovery")["reason"])
                    if isinstance(response_retry, dict):
                        finish_thinking_block()
                        thinking_text = ""
                        show_info(
                            "Codex Responses returned no usable answer; "
                            f"retrying ({response_retry['attempt']}/{response_retry['max_retries']}) "
                            f"in {response_retry['delay_seconds']:g}s. No tool actions will be replayed."
                        )
                    record_chat_metrics(cfg, chunk)
                    for metric_name in (
                        "total_duration",
                        "load_duration",
                        "prompt_eval_count",
                        "prompt_eval_duration",
                        "eval_count",
                        "eval_duration",
                        "queue_duration",
                    ):
                        metric_value = get_attr(chunk, metric_name, None)
                        if metric_value is not None:
                            provider_metrics[metric_name] = metric_value
                    event_sink = json_sink()
                    record_usage = getattr(event_sink, "chat_usage", None)
                    if callable(record_usage):
                        record_usage(
                            prompt_tokens=get_attr(chunk, "prompt_eval_count", None),
                            completion_tokens=get_attr(chunk, "eval_count", None),
                        )
                    message = get_attr(chunk, "message", {})
                    thinking = get_attr(message, "thinking", "")
                    content = get_attr(message, "content", "")
                    calls = get_attr(message, "tool_calls", None)
                    if thinking:
                        loop_state.record_model_event("reasoning")
                        if cfg.show_thinking:
                            if cfg.thinking_display:
                                show_thinking_text(thinking)
                            thinking_text += thinking
                    if content:
                        loop_state.record_model_event("content")
                        finish_thinking_block()
                        if not completion_pending_before_response:
                            if not stream_started:
                                start_streaming_response()
                                stream_started = True
                            show_stream_text(content)
                        content_text += content
                    if calls:
                        loop_state.record_model_event("tool")
                        tool_calls.extend(calls)
                    # Forward-compat: capture any message-level thought_signature
                    # for round-tripping when the SDK starts exposing it.
                    sig = get_attr(message, "thought_signature", None) or get_attr(message, "thoughtSignature", None)
                    if sig:
                        message_signature = sig
            except KeyboardInterrupt as exc:
                # Keep the text the user already saw so a follow-up like "continue" has it,
                # and history does not end with back-to-back user turns.
                if content_text:
                    cfg.messages.append(
                        {"role": "assistant", "content": content_text + GENERATION_INTERRUPTED_MARKER}
                    )
                exc.partial_output_kept = bool(content_text)  # type: ignore[attr-defined]
                exc.no_response_text = not (content_text or turn_text_received)  # type: ignore[attr-defined]
                close_stream = getattr(stream, "close", None)
                if callable(close_stream):
                    try:
                        close_stream()
                    except Exception:
                        pass
                raise
            except Exception as exc:
                stream_error = exc
            finally:
                if stream is not None:
                    stream.close()
                if status is not None:
                    status.stop()
                finish_thinking_block()
                finish_streaming_response()

            model_elapsed_ms = (time.perf_counter() - model_started) * 1000
            event_sink = json_sink()
            emit_round = getattr(event_sink, "model_round", None)
            if callable(emit_round):

                def _duration_ms(name: str) -> float | None:
                    try:
                        value = provider_metrics.get(name)
                        return round(float(value) / 1_000_000.0, 2) if value is not None else None
                    except (TypeError, ValueError):
                        return None

                context_sources = _round_context_sources(
                    request_messages,
                    system_prompt,
                )
                round_phase = "finalization" if finalization_turn else "execution" if tool_calls else "response"
                round_receipt = {
                    "round": iterations_used,
                    "phase": round_phase,
                    "trigger": "finalization" if finalization_turn else next_round_trigger,
                    "prompt_tokens": provider_metrics.get("prompt_eval_count"),
                    "completion_tokens": provider_metrics.get("eval_count"),
                    "context_build_ms": round(context_build_ms, 2),
                    "queue_ms": _duration_ms("queue_duration"),
                    "model_load_ms": _duration_ms("load_duration"),
                    "prompt_eval_ms": _duration_ms("prompt_eval_duration"),
                    "generation_ms": _duration_ms("eval_duration"),
                    "model_elapsed_ms": round(model_elapsed_ms, 2),
                    "tool_ms_since_previous_round": round(tool_ms_since_previous_round, 2),
                    "message_count": len(request_messages),
                    "tool_schema_count": 0 if finalization_turn else len(active_tools),
                    "superseded_chars": superseded_chars,
                    "artifact_referenced_chars": context_sources.pop("artifact_referenced_chars"),
                    "context_sources": context_sources,
                    "context_accounting_version": 2,
                }
                emit_round(**round_receipt)
                record_perf_event("model_round", model=cfg.model, **round_receipt)
            tool_ms_since_previous_round = 0.0

            if json_sink() is None:
                console.print()
            serialized_calls: list[dict[str, Any]] = []
            if stream_error is not None:
                loop_state.interrupt(
                    str(stream_error),
                    timed_out=isinstance(stream_error, TimeoutError),
                )
                if (
                    isinstance(stream_error, chatgpt_client.CodexResponseStreamError)
                    and stream_error.code == "retry_exhausted"
                ):
                    show_error(f"{stream_error} Existing tool results retained; request can be continued.")
                    break
                if not (content_text or thinking_text):
                    raise stream_error
            else:
                terminal_answer = _terminal_answer_from_tool_calls(tool_calls)
                if terminal_answer is not None:
                    tool_calls = []
                    if terminal_answer:
                        content_text = terminal_answer
                        if not completion_pending_before_response:
                            start_streaming_response()
                            show_stream_text(terminal_answer)
                            finish_streaming_response()
                serialized_calls = loop_state.complete_model_round(tool_calls)
            assistant: dict[str, Any] = {"role": "assistant"}
            if content_text:
                assistant["content"] = content_text + (STREAM_INTERRUPTED_MARKER if stream_error is not None else "")
                final_content = content_text
                turn_text_received = True
            if thinking_text:
                assistant["thinking"] = thinking_text
            if tool_calls and stream_error is None:
                assistant["tool_calls"] = serialized_calls
            if message_signature:
                assistant["thought_signature"] = message_signature
            if len(assistant) > 1:
                cfg.messages.append(assistant)

            if stream_error is not None:
                retained = bool(content_text.strip())
                show_error(
                    ("Response stream interrupted after partial output: " if retained else "Model response failed before an answer: ")
                    + f"{str(stream_error).rstrip('.')}. "
                    + ("Partial response retained; " if retained else "No answer or tool call was accepted; ")
                    + "retry the request to continue."
                )
                break

            if finalization_turn and tool_calls:
                loop_state.cancel("finalization turn attempted a tool call")
                assistant.pop("tool_calls", None)
                if len(assistant) == 1 and cfg.messages and cfg.messages[-1] is assistant:
                    cfg.messages.pop()
                final_content = ""
                show_error("Finalization turn attempted an additional tool call; completion withheld.")
                break

            if not tool_calls:
                loop_state.finish_without_tools()
                if progress_stop_reason:
                    # A useful blocker report is still an incomplete task, even
                    # if the model writes a confident completion claim.
                    break
                if not content_text.strip():
                    final_content = ""
                    show_error("Model returned no final answer or valid tool call; completion withheld.")
                    break
                completion = execution_guardrails.completion_decision()
                if completion.allowed:
                    turn_completed_normally = True
                    break
                if not completion_nudged:
                    if max_iterations is not None and _ + 1 >= max_iterations:
                        final_content = ""
                        show_error(
                            "Completion blocked: the tool-iteration budget ended before successful "
                            "post-mutation verification."
                        )
                        break
                    completion_nudged = True
                    next_round_trigger = "program_completed"
                    final_content = ""
                    optional_context_blocks.clear()
                    show_info(
                        "Unverified final text was withheld. Completion is deferred until the last "
                        "workspace mutation has a passing "
                        "test, lint/type check, or git diff verification."
                    )
                    cfg.messages.append(
                        {
                            "role": "user",
                            "content": completion_recovery_prompt(cfg),
                        }
                    )
                    continue
                auto_decision = execution_guardrails.auto_verify_working_tree(cfg.cwd)
                if auto_decision.allowed:
                    final_content = ""
                    if auto_decision.verifier_kind == "git_diff":
                        show_info("Auto-verified the last workspace mutation with git diff --check.")
                    else:
                        show_info(f"{auto_decision.reason}.")
                    structural_finalization_pending = True
                    cfg.messages.append({
                        "role": "user",
                        "content": (
                            "[Internal structural-verification result] Automatic verification passed: "
                            f"{auto_decision.reason}. This is only structural evidence, not a functional test "
                            "or proof the task is finished. The previous withheld completion claim was not "
                            "accepted. Give a fresh final answer stating the actual changes, checks and "
                            "remaining limitations. No more tools are available."
                        ),
                    })
                    continue
                final_content = ""
                if (max_iterations is None or _ + 1 < max_iterations) and (
                    recovery_limit is None or completion_recovery_rounds < recovery_limit
                ):
                    next_round_trigger = "program_completed"
                    optional_context_blocks.clear()
                    show_info(
                        "Verification is still missing; continuing bounded recovery. "
                        f"Automatic structural verification was unavailable: {auto_decision.reason}."
                    )
                    cfg.messages.append(
                        {
                            "role": "user",
                            "content": completion_recovery_prompt(cfg)
                            + f" Automatic structural verification did not qualify: {auto_decision.reason}.",
                        }
                    )
                    continue
                show_error(
                    "Completion blocked: the available verification recovery budget ended "
                    "without successful verification after the last workspace mutation. "
                    f"Workspace changes are retained. {auto_decision.reason}."
                )
                break

            normalized_calls = [normalize_tool_call(call) for call in tool_calls]
            batch = [
                (normalized, str(serialized.get("id") or "") or None)
                for normalized, serialized in zip(normalized_calls, serialized_calls)
            ]
            loop_state.begin_tool_batch()
            policy_ceiling_codes = batch_policy_ceiling_codes(batch, cfg)
            state_ceiling_codes = loop_state.tool_batch_ceiling_codes()
            batch_ceiling_codes = tuple(
                state_code or policy_code
                for state_code, policy_code in zip(
                    state_ceiling_codes,
                    policy_ceiling_codes,
                )
            )
            dependencies = _main_dispatch_dependencies()
            next_round_trigger = "tool_result_requires_interpretation"
            batch_has_execution = False
            batch_blocked: dict[str, str] = {}
            batch_cancellation = DispatchCancellation()

            def dispatch_in_batch(
                name: str,
                args: dict[str, Any],
                *,
                tool_call_id: str | None,
                queue_position: int | None = None,
                policy_ceiling_code: str = "",
            ) -> DispatchResult:
                try:
                    return dispatch_action(
                        name,
                        args,
                        cfg,
                        tool_call_id=tool_call_id,
                        dependencies=dependencies,
                        render=False,
                        queue_position=queue_position,
                        policy_ceiling_code=policy_ceiling_code,
                        cancellation=batch_cancellation,
                    )
                except DispatchInterrupted as exc:
                    batch_cancellation.cancel("keyboard_interrupt")
                    return exc.result

            def consume_dispatch(
                name: str,
                args: dict[str, Any],
                tool_call_id: str | None,
                dispatched: DispatchResult,
            ) -> None:
                nonlocal \
                    tool_ms_since_previous_round, \
                    tool_calls_since_reflection, \
                    batch_has_execution, \
                    next_round_trigger

                batch_has_execution = batch_has_execution or dispatched.outcome.invoked or dispatched.status == "worked"
                try:
                    observation = resolve_action(name, args, cwd=cfg.cwd).effect_class is EffectClass.OBSERVE
                except Exception:
                    observation = False
                progress_guard.observe(
                    name, args, dispatched.outcome.result,
                    status=dispatched.outcome.status.value,
                    invoked=dispatched.outcome.invoked,
                    observation=observation,
                    deduplicated=dispatched.outcome.deduplicated,
                )
                if dispatched.status == "denied":
                    next_round_trigger = "policy_or_approval"
                if not dispatched.outcome.invoked and dispatched.status in {"denied", "skipped"}:
                    try:
                        blocked_key = tool_attempt_signature(name, dispatched.preflight.signature_args)
                    except Exception:
                        blocked_key = f"name:{name}"
                    batch_blocked[blocked_key] = name
                tool_ms_since_previous_round += dispatched.duration_ms
                show_typed_tool_result(
                    name,
                    dispatched.result,
                    outcome_status=dispatched.outcome.status,
                    duration_ms=(dispatched.duration_ms if dispatched.outcome.invoked else None),
                    call_id=tool_call_id,
                )
                cfg.messages.append(dispatched.message)
                checkpoints.observe(dispatched.message, args)
                loop_state.record_tool_result(
                    tool_call_id,
                    mutation_outcome_uncertain=dispatched.status == "unknown_outcome",
                )
                run_tool_calls.append(
                    {
                        "name": name,
                        "status": dispatched.status,
                        "args": _run_args_preview(args, name=name),
                        "explicit_memory_write": dispatched.outcome.explicit_memory_write,
                    }
                )
                tool_calls_since_reflection += 1

            def consume_unfinished(name: str, args: dict[str, Any], tool_call_id: str | None) -> None:
                # Every dispatched call needs a paired result, or the provider rejects the next turn.
                nonlocal tool_calls_since_reflection

                show_typed_tool_result(
                    name,
                    PARALLEL_INTERRUPTED_RESULT,
                    outcome_status=OutcomeStatus.CANCELLED,
                    call_id=tool_call_id,
                )
                cfg.messages.append(tool_result_message(name, PARALLEL_INTERRUPTED_RESULT, tool_call_id))
                loop_state.record_tool_result(tool_call_id)
                run_tool_calls.append(
                    {
                        "name": name,
                        "status": "cancelled",
                        "args": _run_args_preview(args, name=name),
                        "explicit_memory_write": False,
                    }
                )
                tool_calls_since_reflection += 1

            if not any(batch_ceiling_codes) and _parallel_dispatch_allowed(
                normalized_calls,
                cfg,
            ):
                for (name, args), tool_call_id in batch:
                    show_tool_call(name, args, call_id=tool_call_id)

                ordered_results: list[DispatchResult | None] = [None] * len(batch)
                dispatch_order = order_tool_batch_by_qos([item[0] for item in batch])
                pool = ThreadPoolExecutor(max_workers=min(4, len(batch)))
                interrupted_batch = False
                try:
                    future_to_index = {}
                    for queue_position, batch_index in enumerate(dispatch_order):
                        (name, args), tool_call_id = batch[batch_index]
                        record_protocol_dispatch(
                            name,
                            args,
                            tool_call_id,
                        )
                        context = copy_context()
                        future = pool.submit(
                            context.run,
                            dispatch_in_batch,
                            name,
                            args,
                            tool_call_id=tool_call_id,
                            queue_position=queue_position,
                        )
                        future_to_index[future] = batch_index
                    try:
                        for future in as_completed(future_to_index):
                            ordered_results[future_to_index[future]] = future.result()
                    except KeyboardInterrupt:
                        interrupted_batch = True
                        _drain_interrupted_batch(future_to_index, ordered_results, batch_cancellation)
                finally:
                    # Parallel batches are pure observations, so an abandoned worker may finish in the background.
                    pool.shutdown(wait=not interrupted_batch, cancel_futures=interrupted_batch)

                for index, ((name, args), tool_call_id) in enumerate(batch):
                    dispatched = ordered_results[index]
                    if dispatched is None:
                        if not batch_cancellation.cancelled:  # pragma: no cover - executor invariant
                            raise RuntimeError("canonical dispatcher returned no result")
                        consume_unfinished(name, args, tool_call_id)
                        continue
                    consume_dispatch(name, args, tool_call_id, dispatched)
            else:
                for index, ((name, args), tool_call_id) in enumerate(batch):
                    show_tool_call(name, args, call_id=tool_call_id)
                    record_protocol_dispatch(
                        name,
                        args,
                        tool_call_id,
                    )
                    dispatched = dispatch_in_batch(
                        name,
                        args,
                        tool_call_id=tool_call_id,
                        policy_ceiling_code=batch_ceiling_codes[index],
                    )
                    consume_dispatch(name, args, tool_call_id, dispatched)
            loop_state.finish_tool_batch()
            if batch_cancellation.cancelled:
                loop_state.cancel("user interrupted tool dispatch")
                raise KeyboardInterrupt
            no_progress_tool_rounds = 0 if batch_has_execution else no_progress_tool_rounds + 1
            for blocked_key in batch_blocked:
                blocked_action_counts[blocked_key] = blocked_action_counts.get(blocked_key, 0) + 1
            stalled_actions = sorted(
                {batch_blocked[key] for key in batch_blocked if blocked_action_counts[key] >= 3}
            )
            if no_progress_tool_rounds >= 3:
                final_content = ""
                show_error(
                    "Tool progress stopped after 3 consecutive rounds without an executed action. "
                    "Review the approval or policy blocker before continuing; no task completion is claimed."
                )
                break
            if stalled_actions:
                final_content = ""
                show_error(
                    f"Tool progress stopped: {', '.join(stalled_actions)} was blocked 3 times in this turn "
                    "without executing. Review the approval or policy blocker before continuing; "
                    "no task completion is claimed."
                )
                break
            progress_boundary = progress_guard.finish_batch()
            if progress_boundary is not None:
                if progress_boundary.stop:
                    progress_stop_reason = progress_boundary.reason
                    setattr(cfg, "_tool_progress_stop_reason", progress_stop_reason)
                    final_content = ""
                    optional_context_blocks.clear()
                    show_error(progress_stop_reason)
                    # Reserve exactly the next tool-free inference round for a
                    # partial handoff. YOLO cannot disable this liveness guard.
                    continue
                cfg.messages.append({
                    "role": "user",
                    "content": progress_boundary.prompt(tool.__name__ for tool in active_tools),
                })
            if no_progress_tool_rounds != 1 and batch_blocked and not blocked_boundary_sent:
                blocked_boundary_sent = True
                cfg.messages.append(
                    {
                        "role": "user",
                        "content": (
                            "[Internal recovery boundary] Some requested actions were blocked before execution: "
                            f"{', '.join(sorted(set(batch_blocked.values())))}. Each result states whether the "
                            "blocker is resolvable in this session. Do not repeat blocked actions or vary their "
                            "spelling to bypass approval. Choose a permitted alternative that advances the task, "
                            "or report the blocker."
                        ),
                    }
                )
            if no_progress_tool_rounds == 1:
                blocked_boundary_sent = True
                cfg.messages.append(
                    {
                        "role": "user",
                        "content": (
                            "[Internal recovery boundary] No requested action executed in the last tool batch. "
                            "Do not repeat blocked actions or vary their spelling to bypass approval. "
                            "Choose a permitted alternative that advances the task, or report the blocker. "
                            "Noninteractive auto mode cannot provide action-time or trusted-handoff approval."
                        ),
                    }
                )

            if tool_calls_since_reflection >= reflection_interval:
                if json_sink() is None:
                    reflection_checkpoint(client, cfg, persisted_user_message, reflection_interval)
                tool_calls_since_reflection -= reflection_interval
    finally:
        if progress_stop_reason and not final_content.strip():
            final_content = (
                progress_stop_reason + " The task remains incomplete. Existing results and changes are retained. "
                "Resolve the reported capability or approval blocker before retrying; "
                "no new execution or successful task completion is claimed."
            )
            cfg.messages.append({"role": "assistant", "content": final_content})
            start_streaming_response()
            show_stream_text(final_content)
            finish_streaming_response()
        checkpoints.close()
        end_tool_turn(cfg)
        try:
            execution_guardrails.end_execution_scope(execution_scope)
        except execution_guardrails.ExecutionGuardrailError as exc:
            logger.error("Could not close execution guardrail scope: %s", exc)
            turn_completed_normally = False
        if _previous_program_authorization is _program_auth_missing:
            try:
                delattr(cfg, "_algo_program_authorization")
            except AttributeError:
                pass
        else:
            setattr(cfg, "_algo_program_authorization", _previous_program_authorization)
        try:
            cfg.save()
        except Exception as exc:
            logger.error("Could not persist session state: %s", exc)
            show_error(f"Session completed, but its local state could not be saved: {exc}")
        flush_perf_records()

    # Callers such as goal mode must not treat withheld or stale assistant text
    # as this turn's accepted answer.
    setattr(cfg, "_turn_completed_normally", turn_completed_normally)

    # Tier-3: claim-grounding verify pass when verify_mode is active.
    if (
        turn_completed_normally
        and cfg.verify_mode
        and final_content
        and host_is_local(cfg.host)
        and ollama_server_ready(cfg.host)
    ):
        try:
            llm_fn = make_maintenance_llm_fn(cfg)
            report = _verify_module.verify_response(final_content, llm_fn)
            summary = _verify_module.format_verification_report(report)
            if summary:
                show_info(summary)
                if report["confidence"] < 0.5:
                    show_info(
                        "⚠ Less than half the model's claims are grounded in the harness. "
                        "Treat specific facts with caution and verify with tool calls."
                    )
        except Exception:
            pass

    memory_result = memory_runtime.capture_completed_user_turn(
        cfg,
        persisted_user_message,
        completed=turn_completed_normally,
        tool_calls=run_tool_calls,
        source="chat",
    )
    flush_perf_records()
    if memory_result.get("status") == "stored":
        show_info("Saved 1 durable memory automatically; review it with /memories.")

    # Post-run: record the completed run, then periodically crystallize skills.
    if cfg.skill_crystallize_enabled and run_tool_calls and turn_completed_normally:
        run_duration_ms = round((time.perf_counter() - run_started) * 1000, 2)
        from .grace_memory_receipts import ElsieReceiptAuthority, ElsieReceiptError

        receipt_authority = None
        try:
            if external_memory_authority and _receipt_key_store is not None:
                receipt_authority = ElsieReceiptAuthority.from_key_store(store=_receipt_key_store)
            skills.record_run(
                goal=user_message,
                tool_calls=run_tool_calls,
                outcome=final_content,
                iterations=iterations_used,
                duration_ms=run_duration_ms,
                protected=external_memory_authority,
                receipt_authority=receipt_authority,
                anchor_store=_receipt_anchor_store,
            )
        except (ElsieReceiptError, OSError, ValueError):
            if not external_memory_authority:
                raise
            show_error("Protected skill history could not be authenticated; run history was not saved.")
            return
        cfg.runs_since_crystallize += 1
        cfg.save()
        maybe_crystallize_skills(
            cfg,
            receipt_authority=receipt_authority,
            anchor_store=_receipt_anchor_store,
        )


GOAL_COMPLETE_MARKER = "GOAL COMPLETE"
GOAL_BLOCKED_MARKER = "GOAL BLOCKED:"
GOAL_DEFAULT_MAX_ROUNDS = 10

_GOAL_INSTRUCTIONS = (
    "\n\n[Goal mode] Work toward the goal above until it is 100% complete.\n"
    "- Verify progress with tools (run tests, read files) before claiming completion.\n"
    f"- When and ONLY when the goal is fully complete and verified, end your reply with a line containing exactly: {GOAL_COMPLETE_MARKER}\n"
    f"- If you cannot proceed without input only the user can give, end with: {GOAL_BLOCKED_MARKER} <one-line reason>\n"
    "- Otherwise just keep working; you will be asked to continue."
)

_GOAL_CONTINUE_PROMPT = (
    "[Goal mode] The goal is not yet marked complete. Re-check what remains, "
    "continue working, and verify with tools. End with the completion or "
    "blocked marker per the goal-mode rules."
)


def _last_assistant_content(cfg: Config) -> str:
    for message in reversed(cfg.messages):
        if message.get("role") == "assistant" and message.get("content"):
            return str(message["content"])
    return ""


def parse_goal_args(arg: str) -> tuple[str, int]:
    """Parse '/goal [--rounds N] TASK' into (task, max_rounds)."""
    tokens = (arg or "").split()
    max_rounds = GOAL_DEFAULT_MAX_ROUNDS
    rest: list[str] = []
    i = 0
    while i < len(tokens):
        if tokens[i] == "--rounds" and i + 1 < len(tokens):
            try:
                max_rounds = max(1, int(tokens[i + 1]))
            except ValueError:
                pass
            i += 2
            continue
        rest.append(tokens[i])
        i += 1
    return " ".join(rest).strip(), max_rounds


def _drive_goal(client: Client, cfg: Config, record: task_ledger.GoalRecord, *, first_prompt: str) -> None:
    """Run rounds for an (already-persisted) goal record until done/blocked/cap."""
    from .continuum_memory import selected
    from .grace_memory_receipts import ElsieReceiptError

    protected = selected(cfg)

    def persist_goal() -> bool:
        try:
            task_ledger.save_goal(record, protected=protected)
        except (ElsieReceiptError, OSError, ValueError):
            show_error("Protected goal state could not be authenticated or saved; goal mode stopped.")
            return False
        return True

    prompt = first_prompt
    remaining = record.max_rounds - record.rounds_done
    if remaining <= 0:
        show_error(
            f"Goal already used its {record.max_rounds}-round budget. "
            "Raise it with /goal resume --rounds N, or /goal clear to drop it."
        )
        return
    show_info(f"Goal mode: {remaining} round(s) remaining of {record.max_rounds}. Ctrl+C to stop.")
    for _ in range(remaining):
        round_number = record.rounds_done + 1
        show_info(f"Goal round {round_number}/{record.max_rounds}")
        try:
            setattr(cfg, "_tool_progress_stop_reason", "")
            setattr(cfg, "_turn_completed_normally", None)
            agent_loop(client, cfg, prompt)
        except KeyboardInterrupt:
            record.status = task_ledger.STATUS_STOPPED
            record.reason = "interrupted by user"
            record.add_round("(interrupted)")
            persist_goal()
            show_info(f"Goal stopped after round {round_number}. Resume with /goal resume.")
            return
        # The last assistant message in history can be text the completion gate
        # withheld earlier in this round; only an accepted turn may complete or
        # block the goal through its markers.
        final = "" if getattr(cfg, "_turn_completed_normally", None) is False else _last_assistant_content(cfg)
        record.add_round(final[:500] or "(no accepted final answer this round)")
        progress_stop_reason = getattr(cfg, "_tool_progress_stop_reason", "")
        if progress_stop_reason:
            record.status = task_ledger.STATUS_BLOCKED
            record.reason = progress_stop_reason
            persist_goal()
            show_error(f"Goal blocked: {progress_stop_reason}")
            return
        if GOAL_COMPLETE_MARKER in final:
            record.status = task_ledger.STATUS_COMPLETE
            if not persist_goal():
                return
            show_info(f"Goal marked complete after {round_number} round(s).")
            return
        blocked_at = final.find(GOAL_BLOCKED_MARKER)
        if blocked_at != -1:
            reason_lines = final[blocked_at + len(GOAL_BLOCKED_MARKER) :].strip().splitlines()
            reason = reason_lines[0] if reason_lines else "(no reason given)"
            record.status = task_ledger.STATUS_BLOCKED
            record.reason = reason
            if not persist_goal():
                return
            show_error(f"Goal blocked: {reason}")
            return
        record.status = task_ledger.STATUS_RUNNING
        if not persist_goal():
            return
        prompt = _GOAL_CONTINUE_PROMPT
    record.status = task_ledger.STATUS_STOPPED
    record.reason = "round cap reached"
    if not persist_goal():
        return
    show_error(
        f"Goal not marked complete after {record.max_rounds} rounds. "
        "Continue with /goal resume [--rounds N], or /goal clear to drop it."
    )


def _prepare_goal_command_state(cfg: Config) -> bool:
    """Run the protected auxiliary gate before a goal-store operation."""

    from .protected_memory_preflight import (
        ProtectedMemoryPreflightError,
        prepare_protected_auxiliary_state,
    )

    try:
        prepare_protected_auxiliary_state(cfg)
    except ProtectedMemoryPreflightError:
        show_error("Continuum-protected auxiliary state is unavailable; goal command was refused.")
        return False
    return True


def show_goal_status(cfg: Config, *, _preflighted: bool = False) -> None:
    from .continuum_memory import selected

    if not _preflighted and not _prepare_goal_command_state(cfg):
        return

    protected = selected(cfg)
    from .grace_memory_receipts import ElsieReceiptError

    try:
        record = task_ledger.load_goal(protected=protected)
    except (ElsieReceiptError, OSError, ValueError):
        show_error("Protected goal state could not be authenticated; status was withheld.")
        return
    if record is None:
        show_info("No active goal. Start one with /goal <task>.")
        return
    try:
        projected = task_ledger.goal_status_projection(record, protected=protected)
    except ElsieReceiptError:
        show_error("Protected goal state could not be authenticated; status was withheld.")
        return
    console.print(Text.assemble(("Goal:", "label"), f" {projected['goal']}"))
    console.print(Text.assemble("  status : ", (str(projected['status']), "text")))
    console.print(f"  rounds : [text]{projected['rounds_done']}/{projected['max_rounds']}[/]")
    if projected["cwd"]:
        console.print(Text.assemble("  cwd    : ", (str(projected['cwd']), "text")))
    if projected["reason"]:
        console.print(Text.assemble("  reason : ", (str(projected['reason']), "text")))
    elif projected["reason_receipt"]:
        console.print(Text.assemble("  reason : ", (str(projected['reason_receipt']), "muted")))
    if projected["last_summary"]:
        console.print(Text.assemble("  last   : ", (str(projected['last_summary']), "muted")))
    elif projected["last_summary_receipt"]:
        console.print(Text.assemble("  last   : ", (str(projected['last_summary_receipt']), "muted")))
    if record.is_open:
        console.print("[muted]Resume with /goal resume; drop with /goal clear.[/]")


def run_goal_loop(client: Client, cfg: Config, arg: str) -> None:
    """Drive agent_loop rounds until the model marks the goal complete/blocked.

    Subcommands: /goal status, /goal resume [--rounds N], /goal clear.
    """
    if not _prepare_goal_command_state(cfg):
        return
    stripped = (arg or "").strip()
    sub = stripped.split(maxsplit=1)[0].lower() if stripped else ""
    from .continuum_memory import selected
    from .grace_memory_receipts import ElsieReceiptError

    protected = selected(cfg)

    if sub == "status":
        show_goal_status(cfg, _preflighted=True)
        return
    if sub == "clear":
        try:
            cleared = task_ledger.clear_goal(protected=protected)
        except (ElsieReceiptError, OSError, ValueError):
            show_error("Protected goal state could not be authenticated; clear was refused.")
            return
        show_info("Cleared active goal." if cleared else "No active goal to clear.")
        return
    if sub == "resume":
        try:
            record = task_ledger.load_goal(protected=protected)
        except (ElsieReceiptError, OSError, ValueError):
            show_error("Protected goal state could not be authenticated; resume was refused.")
            return
        if record is None:
            show_error("No saved goal to resume. Start one with /goal <task>.")
            return
        if not record.is_open:
            show_error(f"Saved goal is '{record.status}', not resumable. Use /goal <task> to start fresh.")
            return
        _, extra_rounds = parse_goal_args(stripped[len(sub) :])
        if "--rounds" in stripped:
            record.max_rounds = record.rounds_done + extra_rounds
        if record.cwd:
            cfg.cwd = record.cwd
        show_info(f"Resuming goal: {record.goal}")
        _drive_goal(client, cfg, record, first_prompt=_GOAL_CONTINUE_PROMPT)
        return

    goal, max_rounds = parse_goal_args(stripped)
    if not goal:
        show_error(
            "Usage: /goal [--rounds N] <task>  |  /goal resume|status|clear  "
            f"(default rounds: {GOAL_DEFAULT_MAX_ROUNDS}; Ctrl+C stops)"
        )
        return
    record = task_ledger.GoalRecord(goal=goal, max_rounds=max_rounds, cwd=cfg.cwd)
    try:
        task_ledger.save_goal(record, protected=protected)
    except (ElsieReceiptError, OSError, ValueError):
        show_error("Protected goal state could not be authenticated; goal mode was not started.")
        return
    _drive_goal(client, cfg, record, first_prompt=f"GOAL: {goal}{_GOAL_INSTRUCTIONS}")


def print_models(client: Client) -> None:
    models = client.list()
    items = get_attr(models, "models", []) or []
    if not items:
        show_info("No local models returned.")
        return
    for model in items:
        name = get_attr(model, "name", None) or get_attr(model, "model", "?")
        size = get_attr(model, "size", 0) or 0
        size_text = f"{size / 1e9:.1f} GB" if size else "?"
        console.print(Text(f"  {name} ({size_text})"))


def print_harness_results(
    query: str,
    cfg: Config | None = None,
    harness_name: str | None = None,
    kind: str | None = None,
) -> None:
    console.print(Text(tools_module.harness_search(query, harness_name=harness_name, kind=kind, limit=12, cfg=cfg)))


def build_rust_indexer() -> None:
    source_dir = Path(__file__).resolve().parents[1] / "harness-indexer"
    cargo = shutil.which("cargo") or (
        str(Path.home() / ".cargo" / "bin" / "cargo.exe")
        if (Path.home() / ".cargo" / "bin" / "cargo.exe").exists()
        else ""
    )
    if not source_dir.exists():
        show_error(f"Rust indexer source not found: {source_dir}")
        return
    if not cargo:
        show_error("Cargo was not found. Install Rust or add cargo to PATH.")
        return
    show_info("Building optional Rust harness indexer with `cargo build --release`.")
    try:
        proc = subprocess.run(
            [cargo, "build", "--release"],
            cwd=source_dir,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=180,
        )
    except Exception as exc:
        show_error(f"Could not build Rust indexer: {exc}")
        return
    if proc.returncode != 0:
        show_error((proc.stderr or proc.stdout or "Rust indexer build failed.").strip())
        return
    binary = harness.find_rust_indexer()
    if binary:
        show_info(f"Rust harness indexer built: {binary}")
        try:
            harness.INDEX_PATH.unlink(missing_ok=True)
            harness._INDEX_CACHE = None
            index = harness.load_index(refresh=True)
        except Exception as exc:
            show_error(f"Rust indexer built, but immediate refresh failed: {exc}")
            return
        show_info(f"Rust harness indexer exercised. Records: {index.get('record_count', 0)}.")
    else:
        show_error("Cargo build finished, but the Rust indexer binary was not found.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Agent runtime for tools, durable context, and verified work.")
    parser.add_argument("--model", help="Model to use for this session.")
    parser.add_argument("--host", help="Local Ollama host.")
    parser.add_argument("--cloud", action="store_true", help="Use Ollama Cloud client defaults.")
    parser.add_argument("--cwd", help="Working directory for tools.")
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show full version manifest (CLI, Python, platform, harness, plugins) and exit.",
    )
    parser.add_argument(
        "--oneshot",
        action="store_true",
        help="Run a single non-interactive turn and exit. Requires --json. Prompt comes from positional arg or stdin.",
    )
    parser.add_argument(
        "--json",
        dest="json_events",
        action="store_true",
        help="Emit one JSON event per line to stdout (NDJSON). Implies non-Rich output; only valid with --oneshot.",
    )
    parser.add_argument(
        "--approval-mode",
        choices=["never", "auto", "interactive"],
        default="never",
        help="In --oneshot: never denies protected actions; auto grants session-preapproval only; interactive requires --approval-fd or --review-actions for exact confirmations. Handoff authority remains unavailable.",
    )
    review = parser.add_mutually_exclusive_group()
    review.add_argument(
        "--approval-fd", type=int, help="Inherited connected Unix socket for one-shot exact-action review."
    )
    review.add_argument(
        "--review-actions",
        action="store_true",
        help="Review each exact one-shot action on the controlling terminal; requires interactive approval mode.",
    )
    parser.add_argument(
        "--thinking",
        choices=["auto", "on", "off"],
        default="auto",
        help="In --oneshot, use adaptive deliberation (default), force model thinking on, or force it off.",
    )
    parser.add_argument(
        "prompt",
        nargs="*",
        help="Prompt for --oneshot mode. If omitted, read from stdin. Use `update`, `doctor`, `daemon <start|run|status|stop>`, `plugin list`, `credential list`, or `url-scheme <url>` for built-in command surfaces.",
    )
    ns = parser.parse_args(argv)
    if ns.approval_fd is not None or ns.review_actions or ns.approval_mode == "interactive":
        if (
            not ns.oneshot
            or not ns.json_events
            or ns.approval_mode != "interactive"
            or (ns.approval_fd is None and not ns.review_actions)
        ):
            parser.error("--approval-fd or --review-actions requires --oneshot --json --approval-mode interactive")
        if ns.approval_fd is not None and ns.approval_fd < 3:
            parser.error("--approval-fd must not be a standard input/output descriptor")
    # Normalize nargs="*" list into a single string for downstream code
    if ns.prompt:
        ns.prompt = " ".join(ns.prompt)
    else:
        ns.prompt = None
    return ns


def _run_oneshot_entry(args: argparse.Namespace) -> int:
    if not args.json_events:
        sys.stderr.write("--oneshot requires --json (NDJSON output). Exiting.\n")
        return 64
    # args.prompt is normalized to a string by parse_args()/main()
    prompt = args.prompt or sys.stdin.read()
    prompt = (prompt or "").strip()
    if not prompt:
        sys.stderr.write("No prompt provided (positional arg empty and stdin empty). Exiting.\n")
        return 64
    if getattr(args, "review_actions", False):
        from .nathan_approval_channel import ApprovalChannelError
        from .nathan_approval_reviewer import run_reviewed_command

        def reviewed_command(descriptor: int) -> list[str]:
            command = [
                sys.executable,
                "-m",
                "algo_cli",
                "--oneshot",
                "--json",
                "--approval-mode",
                "interactive",
                "--approval-fd",
                str(descriptor),
                "--thinking",
                args.thinking,
            ]
            for flag, value in (("--model", args.model), ("--host", args.host), ("--cwd", args.cwd)):
                if value:
                    command.extend((flag, value))
            if args.cloud:
                command.append("--cloud")
            return [*command, "--", prompt]

        try:
            return run_reviewed_command(reviewed_command)
        except (ApprovalChannelError, OSError):
            sys.stderr.write("Terminal action review is unavailable; no agent was authorized through a fallback.\n")
            return 64
        except KeyboardInterrupt:
            return 130
    overrides: dict[str, Any] = {}
    if args.model:
        overrides["model"] = chatgpt_client.normalize_codex_model(args.model)
    if args.host:
        overrides["host"] = args.host
        overrides["cloud"] = False
    if args.cloud:
        overrides["cloud"] = True
    if args.cwd:
        overrides["cwd"] = str(Path(args.cwd).expanduser().resolve())
    if args.thinking != "auto":
        overrides["show_thinking"] = args.thinking == "on"
    from . import oliver_oneshot as _oneshot_module

    return _oneshot_module.run_oneshot(
        prompt=prompt,
        approval_mode=args.approval_mode,
        approval_fd=getattr(args, "approval_fd", None),
        cfg_overrides=overrides or None,
    )


def _run_update_entry() -> int:
    """Upgrade the published package without initializing user runtime state."""
    result = updater.update_algo_cli()
    style = "green" if result.returncode == 0 else "red"
    console.print(Text(str(result.message), style=style))
    if result.returncode != 0 and result.details:
        console.print(result.details, markup=False, soft_wrap=True)
    return result.returncode


def _run_daemon_entry(prompt: str | None) -> int | None:
    """Handle explicit Phase 1 daemon lifecycle commands.

    ``None`` preserves the normal in-process runtime for every non-daemon
    invocation. Automatic client routing, auto-start, launchd, and background
    refresh workers are deliberately outside this Phase 1 command surface.
    """
    parts = (prompt or "").strip().split()
    if not parts or parts[0].casefold() != "daemon":
        return None
    actions = {"start", "run", "status", "stop"}
    if len(parts) != 2 or parts[1].casefold() not in actions:
        console.print("[yellow]Usage: algo-cli daemon [start|run|status|stop][/]")
        return 64

    from . import __version__
    from .daemon import (
        AlgoDaemon,
        DAEMON_PROTOCOL_VERSION,
        get_default_pid_path,
        get_default_socket_path,
        rpc_call,
        start_daemon_process,
        stop_daemon_process,
    )

    configured_dir = os.environ.get("ALGO_CLI_DAEMON_DIR", "").strip()
    base_dir = Path(configured_dir).expanduser() if configured_dir else None
    socket_path = get_default_socket_path(base_dir)
    pid_path = get_default_pid_path(base_dir)
    action = parts[1].casefold()

    if action == "run":
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )
        try:
            AlgoDaemon(socket_path, pid_path).start()
        except (OSError, RuntimeError) as exc:
            show_error(str(exc))
            return 1
        return 0

    if action == "start":
        try:
            ok, message = start_daemon_process(base_dir=base_dir)
        except (OSError, RuntimeError, TimeoutError) as exc:
            show_error(str(exc))
            return 1
        console.print(Text(str(message), style="green" if ok else "red"))
        return 0 if ok else 1

    if action == "stop":
        try:
            ok, message = stop_daemon_process(base_dir=base_dir)
        except (OSError, RuntimeError, TimeoutError) as exc:
            show_error(str(exc))
            return 1
        console.print(Text(str(message), style="green" if ok else "yellow"))
        return 0 if ok else 1

    try:
        response = rpc_call(socket_path, "status")
    except ConnectionError:
        console.print("[yellow]Daemon is not running; Algo CLI will use in-process mode.[/]")
        return 1
    result = response.get("result")
    if not isinstance(result, dict):
        show_error("Daemon returned an invalid status response.")
        return 1
    compatible = (
        result.get("ready") is True
        and result.get("protocol_version") == DAEMON_PROTOCOL_VERSION
        and result.get("app_version") == __version__
    )
    state = "running" if compatible else "incompatible"
    console.print(
        Text(
            f"Daemon {state}: PID {result.get('pid', '?')}, "
        f"uptime {result.get('uptime_seconds', '?')}s, "
        f"protocol {result.get('protocol_version', '?')}, "
            f"Algo CLI {result.get('app_version', '?')}"
        )
    )
    return 0 if compatible else 1


def _force_utf8_console() -> None:
    """Reconfigure Windows console + Python streams to use UTF-8.

    Source files are now clean UTF-8, but Windows consoles default to cp1252
    and downgrade glyphs (●, ·, →, ⚡, ✓, ⏵, etc.) at render time. Without
    this helper the status bar would re-mojibake even after the source-level
    repair. On non-Windows or when stdout/stderr are not real TTYs this is a
    no-op.
    """
    try:
        if sys.platform == "win32":
            import ctypes

            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            # CP_UTF8 = 65001
            kernel32.SetConsoleOutputCP(65001)
            kernel32.SetConsoleCP(65001)
            # Best-effort: enable VT processing so Rich can paint colors/unicode
            ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            for handle_id in (-11, -12):  # stdout and stderr
                mode = ctypes.c_uint32()
                handle = kernel32.GetStdHandle(handle_id)
                if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                    if not (mode.value & ENABLE_VIRTUAL_TERMINAL_PROCESSING):
                        kernel32.SetConsoleMode(
                            handle,
                            mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING,
                        )
    except Exception:
        # Never let codec setup crash startup; log and fall through.
        try:
            logging.getLogger(__name__).debug("utf8 console setup failed", exc_info=True)
        except Exception:
            pass
    # Python stream encoding (works on every platform).
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None:
            continue
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, OSError):
            pass


def main() -> None:
    _force_utf8_console()
    if Path(sys.argv[0]).name.lower().startswith("ollama-cli"):
        console.print("[warning]`ollama-cli` is deprecated; use `algo-cli` instead.[/]")

    # Package recovery must not depend on, inspect, or migrate application state.
    if len(sys.argv) == 2 and sys.argv[1].strip().casefold() == "update":
        raise SystemExit(_run_update_entry())

    # Migration precedes application commands. In particular, a first
    # invocation of ``algo-cli config`` must see legacy credentials/settings.
    migrated = False
    if has_legacy_data():
        try:
            migrated = perform_legacy_migration()
        except LegacyMigrationError:
            show_error("Legacy state could not be migrated without weakening protected memory; startup stopped.")
            raise SystemExit(1) from None

    sidecar = migrate_legacy_sidecar_files()
    if sidecar:
        show_info(f"Imported legacy config file(s) into {CONFIG_DIR}: {', '.join(sidecar)}")

    load_runtime_env(override=True)
    # After the env file (NO_COLOR, COLORTERM) and VT enablement above; import-time detection saw neither.
    refresh_color_profile()
    raw_argv = sys.argv[1:]
    if raw_argv and raw_argv[0].strip().lower() == "config":
        from . import cli_config

        raise SystemExit(cli_config.run(raw_argv[1:]))
    args = parse_args()
    if args.version:
        from .version_manifest import build_manifest, format_version_string

        console.print(Text(format_version_string(build_manifest())))
        return
    if (args.prompt or "").strip().casefold() == "update" and not args.oneshot:
        raise SystemExit(_run_update_entry())
    if args.oneshot:
        _exit = _run_oneshot_entry(args)
        sys.exit(_exit)
    daemon_exit = _run_daemon_entry(args.prompt)
    if daemon_exit is not None:
        if daemon_exit:
            raise SystemExit(daemon_exit)
        return
    cfg = Config.load()
    from .protected_memory_preflight import (
        ProtectedMemoryPreflightError,
        prepare_protected_auxiliary_state,
    )

    try:
        prepare_protected_auxiliary_state(cfg)
    except ProtectedMemoryPreflightError as exc:
        message = "Continuum-protected auxiliary state could not be prepared safely; startup stopped."
        if exc.reason_code != "protected_auxiliary_unavailable":
            message += f" Repair code: {exc.reason_code}."
        if exc.reason_code == "memory_config_requires_repair":
            message += " Run `algo-cli config memory repair`, then retry."
        if exc.reason_code == "goal_store_conflict_requires_repair":
            message += " Run `algo-cli config memory repair-goal`, then retry."
        if exc.reason_code == "memory_anchor_provisioning_required":
            message += " Run `algo-cli config memory provision`, then retry."
        show_error(message)
        raise SystemExit(1) from None
    _drop_plaintext_intuition_if_protected(cfg)
    harness.configure_context_sources(
        external=cfg.external_harness_sources_enabled,
        index_compute_lab=cfg.index_compute_lab_auto_inject,
    )
    if args.model:
        cfg.model = chatgpt_client.normalize_codex_model(args.model)
        cfg.model_provider = "auto"
    if args.host:
        cfg.host = args.host
        cfg.cloud = False
        cfg.model_provider = "ollama"
    if args.cloud:
        cfg.cloud = True
        cfg.model_provider = "ollama"
    if args.cwd:
        cfg.cwd = str(Path(args.cwd).expanduser().resolve())
    if (args.prompt or "").strip().lower() == "doctor" and not args.oneshot:
        from .action_registry import build_doctor_report, render_doctor

        report = build_doctor_report(cfg)
        console.print(render_doctor(report))
        if report.overall_status == "blocked":
            raise SystemExit(1)
        return

    created = _scaffold_plaintext_identity_if_allowed(cfg)
    if created:
        show_info(
            f"Scaffolded identity in {identity.IDENTITY_DIR} ({len(created)} files). Edit USER.md to teach the CLI about yourself."
        )
    skills.ensure_dirs()

    # --- Subcommand: plugin list ---
    _prompt_lower = (args.prompt or "").strip().lower()
    if _prompt_lower.startswith("plugin ") and not args.oneshot:
        from .william_plugins import discover_plugins, plugin_status

        sub = _prompt_lower.split(maxsplit=1)[1].strip() if " " in _prompt_lower else ""
        if sub in ("", "list"):
            discovered = discover_plugins()
            if not discovered:
                console.print("[dim]No plugins discovered in ~/.algo_cli/plugins/[/dim]")
            else:
                table = Table(title="Discovered Plugins", box=box.ROUNDED)
                table.add_column("Name", style="cyan")
                table.add_column("Version", style="green")
                table.add_column("Description")
                table.add_column("Enabled", style="yellow")
                for manifest in sorted(discovered, key=lambda item: item.name.lower()):
                    table.add_row(
                        Text(manifest.name),
                        Text(manifest.version),
                        Text(manifest.description),
                        "yes" if manifest.enabled else "no",
                    )
                console.print(table)
            return
        elif sub == "status":
            statuses = plugin_status()
            if not statuses:
                console.print("[dim]No plugin manifests found.[/dim]")
            else:
                table = Table(title="Plugin Status", box=box.ROUNDED)
                table.add_column("Name", style="cyan")
                table.add_column("State", style="yellow")
                table.add_column("Loaded", style="green")
                table.add_column("Error", style="red")
                for s in statuses:
                    table.add_row(
                        Text(str(s.get("name", "?"))),
                        Text(str(s.get("state", "unknown"))),
                        "yes" if s.get("loaded") else "no",
                        Text(str(s.get("load_error", "") or "")),
                    )
                console.print(table)
            return
        else:
            console.print("[yellow]Usage: algo-cli plugin [list|status][/yellow]")
            return

    # --- Subcommand: credential list ---
    if _prompt_lower.startswith("credential ") and not args.oneshot:
        from .credential_helpers import list_helpers, get_helper

        sub = _prompt_lower.split(maxsplit=1)[1].strip() if " " in _prompt_lower else ""
        if sub in ("", "list"):
            helpers = sorted(list_helpers())
            if not helpers:
                console.print("[dim]No credential helpers registered.[/dim]")
            else:
                table = Table(title="Credential Helpers", box=box.ROUNDED)
                table.add_column("Name", style="cyan")
                table.add_column("Description")
                for name in helpers:
                    h = get_helper(name)
                    table.add_row(name, h.description if h else "?")
                console.print(table)
            return
        elif sub.startswith("get "):
            raw_prompt = args.prompt.strip()
            parts = raw_prompt.split(maxsplit=3)
            if len(parts) != 4:
                console.print("[yellow]Usage: algo-cli credential get <helper> <key>[/yellow]")
                return
            _command, _verb, helper, key = parts
            from .credential_helpers import get_credential

            val = get_credential(helper, key)
            if val is None:
                console.print(Text(f"No credential found for '{key}' in helper '{helper}'", style="dim"))
            else:
                console.print(Text.assemble((f"{helper}/{key}", "green"), ": configured (value redacted)"))
            return
        else:
            console.print("[yellow]Usage: algo-cli credential [list|get <helper> <key>][/yellow]")
            return

    # --- Subcommand: url-scheme <url> ---
    if _prompt_lower.startswith("url-scheme ") and not args.oneshot:
        from .url_scheme import handle_deep_link, format_help

        url = args.prompt.strip().split(maxsplit=1)[1] if " " in args.prompt.strip() else ""
        if not url or url == "help":
            console.print(Text(format_help()))
            return
        result = handle_deep_link(url)
        if not result.get("valid"):
            console.print(Text(f"Invalid URL: {result.get('error', 'unknown error')}", style="red"))
            return
        console.print(Text.assemble(("Action:", "green"), f" {result.get('action', '?')}"))
        if result.get("target"):
            console.print(Text.assemble(("Target:", "green"), f" {result['target']}"))
        if result.get("query"):
            console.print(Text.assemble(("Query:", "green"), f" {result['query']}"))
        return
    try:
        cfg.theme = set_theme(cfg.theme)
    except ValueError:
        cfg.theme = current_theme_name()
    from .session_mode import activate_startup_default

    startup_mode_notes = activate_startup_default(cfg)
    show_banner()
    for note in startup_mode_notes:
        show_info(note)
    show_info("Ask naturally. Type / for commands or /status for runtime details.")

    # Report migration after banner/theme initialization so the message is visible.
    if migrated:
        migration_receipt = load_legacy_migration_receipt()
        show_info("Legacy configuration was migrated to the new Algo CLI config directory.")
        if migration_receipt.get("protected_memory_selected") is True:
            blocked = sum(
                int(value)
                for value in migration_receipt.get(
                    "blocked_artifact_counts",
                    {},
                ).values()
            )
            show_info(
                "Protected memory was selected, so only safe settings were projected. "
                f"{blocked} legacy artifact(s) remain in the original directory for "
                "explicit review; no plaintext backup shadow was created."
            )
        elif migration_receipt.get("backup_created") is True:
            show_info(f"A bounded legacy backup was preserved at {get_legacy_backup_dir()} (originals untouched).")
        show_info(
            "You are now using the new default config directory. "
            "Legacy OLLAMA_CLI_* environment variables and the `ollama-cli` command "
            "remain available as compatibility aliases."
        )

    # Deprecation notice when old OLLAMA_CLI_* vars are still in use
    used_old = [k for k in os.environ if k.startswith(OLD_ENV_PREFIX) and not k.startswith(NEW_ENV_PREFIX)]
    if used_old:
        show_info(
            "Compatibility notice: legacy OLLAMA_CLI_* environment variables are active. "
            "Use ALGO_CLI_* for new configuration."
        )

    onboard_if_needed(cfg)
    cfg.save()

    if cfg.cloud:
        start_supplemental_gateway(cfg)
    else:
        start_ollama_server(cfg)
    client = create_client(cfg)

    try:
        from prompt_toolkit import PromptSession

        slash_completer = SlashCommandCompleter(SLASH_COMMANDS)
        palette = theme_colors(cfg.theme)
        session: PromptSession[str] | None = PromptSession(
            history=SafeFileHistory(str(PROMPT_HISTORY_FILE), cfg=cfg),
            completer=slash_completer,
            complete_while_typing=True,
            complete_style=CompleteStyle.MULTI_COLUMN,
            style=build_prompt_style(palette),
            color_depth=prompt_color_depth(),
            bottom_toolbar=lambda: build_status_toolbar(cfg),
            rprompt=lambda: build_status_rprompt(cfg),
            reserve_space_for_menu=8,
        )
    except Exception:
        session = None

    interrupt_state = PromptInterruptState()
    while True:
        try:
            refresh_runtime_status(cfg, client)
            user_input = read_repl_input(session, interrupt_state)
        except (EOFError, KeyboardInterrupt):
            user_input = None
        if user_input is None:
            console.print("\n[dim]Bye.[/]")
            break
        if not user_input:
            continue
        user_input = sanitize_prompt_text(user_input)
        if user_input.startswith("/"):
            try:
                handled, client = handle_command(user_input, cfg, client, session, user_initiated=True)
            except EOFError:
                console.print("\n[dim]Bye.[/]")
                break
            except Exception as exc:
                show_repl_error(exc, cfg)
                refresh_runtime_status(cfg, client)
                invalidate_prompt_toolbar(session)
                continue
            if handled:
                continue
            show_error(unknown_command_message(user_input))
            continue
        try:
            if cfg.cloud:
                start_supplemental_gateway(cfg)
            elif not start_ollama_server(cfg):
                continue
            maybe_show_route_suggestion(user_input)
            agent_loop(client, cfg, user_input)
            refresh_runtime_status(cfg, client)
            invalidate_prompt_toolbar(session)
            if session is None:
                used, total, _remaining, _runtime_cap, _native = context_status(cfg, client=client)
                show_status_footer(
                    cfg.model,
                    used,
                    total,
                    summary_active=bool(cfg.session_summary.strip()),
                )
        except KeyboardInterrupt as exc:
            console.print()
            console.print(generation_interrupted_message(exc), style="warning")
            refresh_runtime_status(cfg, client)
            invalidate_prompt_toolbar(session)
        except Exception as exc:
            show_repl_error(exc, cfg)
            refresh_runtime_status(cfg, client)
            invalidate_prompt_toolbar(session)


if __name__ == "__main__":
    main()
