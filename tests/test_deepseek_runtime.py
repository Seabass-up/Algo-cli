"""Ollama cloud capabilities, transport integrity, and agent integration."""

from types import SimpleNamespace

import pytest

from algo_cli import model_stream
from algo_cli.config import Config


MODEL = "deepseek-v4.1-flash:1214-cloud"


def event(text="", *, reason=None, calls=None):
    return {"message": {"content": text, "tool_calls": calls}, "done": reason is not None,
            "done_reason": reason}


@pytest.mark.parametrize("reason", ["length", "cancelled", None])
def test_incomplete_ollama_batch_never_completes_or_replays(reason):
    attempts = []
    def request():
        attempts.append(1)
        return iter([event("partial", calls=[{"function": {"name": "run_shell"}}]), event(reason=reason)])

    with pytest.raises(model_stream.IncompleteStreamError):
        list(model_stream.recover_model_stream(request, continue_text=lambda _: pytest.fail("tool replay")))
    assert attempts == [1]


def test_cutoff_can_only_extend_proven_overlap_once():
    original = "This is a complete prefix of a longer response which is cut off here."
    seen = []

    def extend(prefix):
        seen.append(prefix)
        return iter([event(prefix[-48:]), event(" More."), event(reason="stop")])

    events = list(model_stream.recover_model_stream(
        lambda: iter([event(original), event(reason="length")]), continue_text=extend,
    ))
    assert seen == [original]
    assert "".join(x.get("message", {}).get("content", "") for x in events) == original + " More."


@pytest.mark.parametrize("problem", ["wrong_overlap", "tool", "length", "missing", "trailing"])
def test_unsafe_continuation_is_not_delivered(problem):
    seen = []
    text = "a valid beginning"
    def extend(prefix):
        seen.append(prefix)
        yield event("incorrect" if problem == "wrong_overlap" else prefix + " and end",
                    calls=[{"function": {"name": "write_file"}}] if problem == "tool" else None)
        if problem != "missing":
            yield event(reason="length" if problem == "length" else "stop")
        if problem == "trailing":
            yield event("bad")
    received = []
    with pytest.raises(model_stream.IncompleteStreamError):
        for chunk in model_stream.recover_model_stream(
            lambda: iter([event(text), event(reason="length")]), continue_text=extend,
        ):
            received.append(chunk)
    assert seen == [text]
    assert [c["message"]["content"] for c in received if c.get("message")] == [text]


def test_agent_does_not_claim_success_on_missing_terminal_chunk(monkeypatch, tmp_path):
    from algo_cli import main
    from test_main_helpers import _patch_agent_loop_for_tool_policy_test

    _patch_agent_loop_for_tool_policy_test(monkeypatch)
    monkeypatch.setattr(Config, "save", lambda *_: None)
    cfg = Config(cwd=str(tmp_path), model=MODEL, session_mode="execute",
                 decision_checkpoints_enabled=False, skill_crystallize_enabled=False,
                 memory_auto_capture_enabled=False)
    client = SimpleNamespace(chat=lambda **kw: iter([event("unfinished")]))
    main.agent_loop(client, cfg, "Return an integer sequence.")
    assert not cfg._turn_completed_normally


@pytest.mark.parametrize("has_tool", [False, True])
def test_ollama_explicit_done_does_not_require_optional_reason(has_tool):
    from ollama import ChatResponse

    message = {"role": "assistant", "content": "" if has_tool else "ok"}
    if has_tool:
        message["tool_calls"] = [{"function": {"name": "run_shell", "arguments": {"command": "pwd"}}}]
    frame = ChatResponse(message=message, done=True)
    assert list(model_stream.recover_model_stream(lambda: iter([frame]))) == [frame]


def test_final_frame_published_only_after_clean_end():
    seen = []
    with pytest.raises(model_stream.IncompleteStreamError):
        for frame in model_stream.recover_model_stream(lambda: iter([event("ok", reason="stop"), event("late")])):
            seen.append(frame)
    assert not seen


def test_terminal_content_continuation_has_single_stop():
    chunks = list(model_stream.recover_model_stream(
        lambda: iter([event("fragment", reason="length")]),
        continue_text=lambda _: iter([event("fragment continued", reason="stop")]),
    ))
    assert [c.get("done_reason") for c in chunks if c.get("done")] == ["stop"]
    assert "".join(c["message"].get("content", "") for c in chunks) == "fragment continued"


def test_shell_visible_without_search_and_catalog_visibility_is_task_specific():
    from algo_cli import tool_context, tools

    def offered(prompt):
        return {fn.__name__ for fn in tool_context.select_tools_for_prompt(
            prompt, tools.ALL_TOOLS, decision_coordinator=True,
        )}

    regular = offered("What is the result?")
    assert {"run_shell", "decision_decide"} <= regular
    assert not any(name.startswith("algorithm_catalog_") for name in regular)
    assert offered("Allowed tool classes: shell") == {"run_shell"}
    assert "run_shell" not in offered("Allowed tool classes: filesystem")
    catalog = offered("Review my ALGO.md and find patterns")
    assert {"algorithm_catalog_read", "harness_search", "harness_read"} <= catalog
    assert "algorithm_catalog_edit" not in catalog
    assert not any(name.startswith("memory_") for name in offered("What is the Continuum integration priority?"))
    assert "memory_verify" in offered("Verify Continuum integrity with memory_verify")


def test_shell_and_mail_routes_coexist_without_expanding_declared_classes():
    from algo_cli import tool_context, tools

    for coordinated in (True, False):
        selected = tool_context.select_tools_for_prompt(
            "Review email drafts", tools.ALL_TOOLS, decision_coordinator=coordinated,
        )
        assert {"session_command", "run_shell"} <= {fn.__name__ for fn in selected}
    restricted = tool_context.select_tools_for_prompt(
        "Review email drafts.\nAllowed tool classes: shell", tools.ALL_TOOLS,
    )
    assert [fn.__name__ for fn in restricted] == ["run_shell"]


def test_catalog_compatibility_view_is_explicitly_read_only(monkeypatch):
    import json
    from algo_cli import algorithm_catalog as catalog

    monkeypatch.setattr(catalog, "_read", lambda: (catalog._GENERATED + "\nfixture").encode())
    page = json.loads(catalog.algorithm_catalog_read(limit=4))
    assert page["generated_view"] and page["read_only"] and not page["action_authority"]


@pytest.mark.parametrize(("task", "expected"), [
    ("What is a loop?", 32768), ("Write a test", 65536), ("Debug a regression", 131072),
    ("Inspect repository architecture", 262144), ("Extensive research", 524288),
])
def test_cloud_via_local_task_budget_honors_limits_and_explicit_context(task, expected):
    from algo_cli import model_profile as mp

    cfg = Config(model=MODEL, cloud=False)
    cfg._flash_task_budget = mp.flash_task_budget(task)
    assert mp.effective_params(cfg, {"context_length": 1048576}).num_ctx == expected
    assert mp.effective_params(cfg, {"context_length": 16384}).num_ctx == 16384
    cfg.num_ctx_explicit = True
    cfg.num_ctx = 8192
    assert mp.effective_params(cfg, {"context_length": 1048576}).num_ctx == 8192
    assert not cfg.cloud


def test_effort_bound_to_advertised_levels_and_independent_display(monkeypatch):
    from algo_cli import model_info, model_profile, oliver_slash_dispatch

    info = model_info._normalize_sdk_show({
        "capabilities": ["tools", "thinking", "vision"],
        "thinking": {"values": ["low", "high", "max", "unsupported", None], "default": "high"},
    }, MODEL)
    assert info["thinking_levels"] == ["low", "high", "max"] and info["supports_vision"]
    cfg = Config(model=MODEL, show_thinking=True)
    monkeypatch.setattr(Config, "save", lambda *_: None)
    monkeypatch.setattr(model_info, "resolve_model_info", lambda *_: info)
    oliver_slash_dispatch.handle_command("/thinking display off", cfg, None)
    assert not cfg.thinking_display and cfg.show_thinking
    assert model_profile.flash_thinking(cfg, MODEL, info, 32768) == "low"
    assert model_profile.flash_thinking(cfg, MODEL, info, 32768, "deep") == "high"
    oliver_slash_dispatch.handle_command("/thinking effort max", cfg, None)
    assert model_profile.flash_thinking(cfg, MODEL, info, 32768) == "max"
    with pytest.raises(ValueError):
        model_profile.flash_thinking(cfg, MODEL, {}, 32768)
    oliver_slash_dispatch.handle_command("/thinking off", cfg, None)
    assert model_profile.flash_thinking(cfg, MODEL, info, 131072, "deep") is False


def test_max_effort_preserves_sdk_transport_and_tools(monkeypatch):
    from ollama import Client

    request = {}
    client = Client(host="http://localhost:11434")
    monkeypatch.setattr(client, "_request", lambda *args, **kw: request.update(kw))
    model_stream.chat(client, model=MODEL, stream=True, think="max",
                      messages=[{"role": "user", "content": "fixture"}],
                      tools=[{"type": "function", "function": {"name": "run_shell"}}])
    assert request["json"]["think"] == "max" and request["stream"]
    assert request["json"]["tools"][0]["function"]["name"] == "run_shell"


@pytest.mark.parametrize(("ok", "confidence", "expected"), [
    (True, 0.8, "deep"), (False, 0.98, ""), (True, 0.79, ""), (True, True, ""),
])
def test_jev_advisory_bound_to_task_and_confidence(ok, confidence, expected):
    from algo_cli.decision_checkpoints import TaskCheckpoints

    cfg = Config(model=MODEL, decision_routing_mode="jev")
    checkpoint = TaskCheckpoints(cfg, "Debug a failing test", {"decision_decide"}, lambda *_: None)
    assert "workload" in checkpoint._args()["questions"]
    checkpoint._finish({"ok": ok, "answers": {"workload": {"choice": "deep", "confidence": confidence}}}, False)
    assert checkpoint.resource_hint == expected
    checkpoint.phase = "evidence"
    assert "workload" not in checkpoint._args()["questions"]


@pytest.mark.parametrize("saved", [8192, 131072])
def test_direct_flash_compaction_uses_request_budget_not_native_stamp(saved):
    from algo_cli import model_info, model_profile

    cfg = Config(model=MODEL, cloud=True, model_adaptive=True, num_ctx=saved)
    info = {"context_length": 1048576}
    for budget in (32768, 65536):
        cfg._flash_task_budget = budget
        assert not model_profile.promote_stale_remote_context(cfg, info)
        assert model_profile.effective_params(cfg, info).num_ctx == budget
        assert model_info.effective_context_limits(cfg, info) == (budget, 1048576)
    assert cfg.num_ctx == saved
    cfg.num_ctx_explicit = True
    assert model_info.effective_context_limits(cfg, info) == (saved, 1048576)


@pytest.mark.parametrize("host,model", [
    ("https://example.invalid:11434", "gemma3"),
    ("http://localhost:11434", "vision:latest-CLOUD"),
    ("http://localhost:11434", "vision:cloud "),
])
def test_model_vision_cannot_send_to_remote_routes(monkeypatch, tmp_path, host, model):
    from algo_cli import tools

    monkeypatch.setattr(tools, "load_runtime_env", lambda **_: None)
    monkeypatch.setenv("OLLAMA_HOST", host)
    monkeypatch.setattr(tools, "Client", lambda **_: pytest.fail("unauthorized image route"))
    image = tmp_path / "test.jpg"
    image.write_bytes(b"fixture")
    assert "--allow-cloud" in tools.vision_describe(str(image), model=model)


def test_local_vision_pins_transport(monkeypatch, tmp_path):
    from algo_cli import tools

    monkeypatch.setattr(tools, "load_runtime_env", lambda **_: None)
    monkeypatch.setenv("OLLAMA_HOST", "127.0.0.1:11434")
    seen = []
    client = SimpleNamespace(chat=lambda **_: {"message": {"content": "ok"}})
    monkeypatch.setattr(tools, "Client", lambda **kw: seen.append(kw) or client)
    image = tmp_path / "test.jpg"
    image.write_bytes(b"fixture")
    assert tools.vision_describe(str(image)) == "ok"
    assert seen == [{"host": "http://127.0.0.1:11434", "follow_redirects": False, "trust_env": False}]


def test_cloud_vision_requires_operator_model_and_capability(monkeypatch, tmp_path):
    from algo_cli import main, model_info

    cfg = Config(model=MODEL, cwd=str(tmp_path))
    (tmp_path / "fixture.jpg").write_bytes(b"fixture")
    seen = []
    client = SimpleNamespace(chat=lambda **kw: seen.append(kw) or {"message": {"content": "fixture"}})
    monkeypatch.setattr(main, "Client", lambda **_: client)
    monkeypatch.setattr(main, "local_model_names", lambda _: [MODEL])
    monkeypatch.setattr(model_info, "load_model_info", lambda _: {"supports_vision": False})
    main.handle_vision_command("--allow-cloud fixture.jpg", cfg, client, user_initiated=True)
    monkeypatch.setattr(model_info, "load_model_info", lambda _: {"supports_vision": True})
    main.handle_vision_command("--allow-cloud fixture.jpg", cfg, client)
    main.handle_vision_command("fixture.jpg", cfg, client, user_initiated=True)
    assert not seen
    main.handle_vision_command("--allow-cloud fixture.jpg", cfg, client, user_initiated=True)
    assert len(seen) == 1 and seen[0]["model"] == MODEL


def test_actual_agent_request_contains_shell_and_effort(monkeypatch, tmp_path):
    from algo_cli import main, model_info
    from test_main_helpers import _patch_agent_loop_for_tool_policy_test

    _patch_agent_loop_for_tool_policy_test(monkeypatch)
    monkeypatch.setattr(Config, "save", lambda *_: None)
    monkeypatch.setattr(model_info, "resolve_model_info", lambda *_a, **_kw: {
        "context_length": 1048576, "supports_thinking": True, "thinking_levels": ["low", "high", "max"],
    })
    cfg = Config(cwd=str(tmp_path), model=MODEL, session_mode="execute", show_thinking=True,
                 decision_checkpoints_enabled=False, skill_crystallize_enabled=False,
                 memory_auto_capture_enabled=False, thinking_display=False, model_adaptive=True)
    seen = []
    client = SimpleNamespace(chat=lambda **kw: seen.append(kw) or iter([event("done", reason="stop")]))
    main.agent_loop(client, cfg, "Debug the failing regression.")
    assert cfg._turn_completed_normally and len(seen) == 1
    assert "run_shell" in {tool["function"]["name"] for tool in seen[0]["tools"]}
    assert seen[0]["think"] == "high" and seen[0]["options"]["num_ctx"] == 131072
