"""Regression tests for faults in seven intelligence library modules (2026-12-24)."""

from __future__ import annotations

import inspect
from typing import Annotated, Optional

import pytest

from algo_cli.intelligence import gatherer
from algo_cli.intelligence.boundary_compaction import BoundaryAwareCompactor, Message
from algo_cli.intelligence.gatherer import GathererEntry, GathererQueue
from algo_cli.intelligence.kernel_plugins import introspect_tool
from algo_cli.intelligence.log2_histogram import Log2Histogram
from algo_cli.intelligence.occ_editor import OCCEditor
from algo_cli.intelligence.prefetch import PredictivePrefetch
from algo_cli.intelligence.research_workspace import ResearchArtifact, ResearchWorkspace


# --- occ_editor -------------------------------------------------------------


def test_occ_unchanged_save_keeps_the_exact_bytes(tmp_path) -> None:
    path = tmp_path / "a.txt"
    path.write_bytes(b"one\r\ntwo\r\n")
    editor = OCCEditor()
    content, version = editor.read(str(path))
    assert editor.write(str(path), content, version).success
    assert path.read_bytes() == b"one\r\ntwo\r\n"


def test_occ_detects_a_change_of_line_endings_alone(tmp_path) -> None:
    path = tmp_path / "a.txt"
    path.write_bytes(b"one\r\n")
    editor = OCCEditor()
    content, version = editor.read(str(path))
    path.write_bytes(b"one\n")
    assert not editor.check_version(str(path), version)
    assert editor.write(str(path), content, version).error == "VERSION_MISMATCH"
    assert path.read_bytes() == b"one\n"


def test_occ_can_still_create_a_missing_file(tmp_path) -> None:
    path = tmp_path / "new.txt"
    assert OCCEditor().write(str(path), "one\n", OCCEditor._hash("")).success
    assert path.read_bytes() == b"one\n"


# --- log2_histogram ---------------------------------------------------------


def test_percentile_never_exceeds_the_largest_observation() -> None:
    histogram = Log2Histogram()
    for _ in range(10):
        histogram.observe(5)
    assert histogram.percentile(100) == 5
    assert histogram.percentile(10) == 5


def test_percentile_without_a_recorded_maximum_keeps_the_bucket_estimate() -> None:
    histogram = Log2Histogram(count=1)
    histogram.buckets[1] = 1
    assert histogram.percentile(100) == 256


def test_first_bucket_tells_a_missing_maximum_from_an_observed_zero() -> None:
    assert Log2Histogram.from_dict({"count": 1, "buckets": [1] + [0] * 15}).percentile(50) == 64
    histogram = Log2Histogram()
    histogram.observe(0)
    assert histogram.percentile(50) == 0


# --- gatherer ---------------------------------------------------------------


@pytest.fixture
def clock(monkeypatch):
    now = [1_000_000.0]
    monkeypatch.setattr(gatherer.time, "time", lambda: now[0])
    return now


def test_low_priority_work_is_reached_while_urgent_work_keeps_arriving(clock) -> None:
    queue = GathererQueue()
    queue.enqueue(GathererEntry("old", priority=7))
    clock[0] += 201 * 3600
    queue.enqueue(GathererEntry("new", priority=5))
    assert queue.next_batch(1)[0].path == "old"


def test_an_old_file_does_not_jump_the_queue(clock) -> None:
    queue = GathererQueue()
    queue.enqueue(GathererEntry("first"))
    clock[0] += 60
    queue.enqueue(GathererEntry("second", last_modified=1.0))
    assert queue.next_batch(1)[0].path == "first"


def test_queue_time_survives_a_repeat_and_resets_after_success(clock) -> None:
    queue = GathererQueue()
    queue.enqueue(GathererEntry("a"))
    start = clock[0]
    clock[0] += 3600
    queue.enqueue(GathererEntry("a"))
    assert queue.entries["a"].queued_at == start
    queue.mark_success(queue.entries["a"])
    queue.enqueue(GathererEntry("a"))
    assert queue.entries["a"].queued_at == clock[0]


# --- prefetch ---------------------------------------------------------------


def test_warming_keeps_requested_paths_that_are_already_cached() -> None:
    cache = PredictivePrefetch(max_cache=2)
    cache.warm_cache(["a", "b"], str.upper)
    assert cache.warm_cache(["a", "x"], str.upper) == 1
    assert set(cache.cached_paths()) == {"a", "x"}


# --- kernel_plugins ---------------------------------------------------------


def test_schema_keeps_unions_and_leaves_out_variable_arguments() -> None:
    def tool(
        a: int | None,
        b: Annotated[int | str, "either"] = 1,
        c: Optional[int] = None,
        d: list[str] = [],
        *args: int,
        **kwargs: int,
    ) -> int | None: ...

    schema = introspect_tool(tool)
    types = {param.name: param.type for param in schema.params}
    assert list(types) == ["a", "b", "c", "d"]
    assert (types["a"], types["b"], types["d"]) == ("int | None", "int | str", "list")
    assert "int" in types["c"] and types["c"] != "Optional"
    assert schema.return_type == "int | None"
    assert [param.required for param in schema.params] == [True, False, False, False]
    assert "args" in inspect.signature(tool).parameters


# --- boundary_compaction ----------------------------------------------------


def call(*ids: str | None) -> Message:
    return Message("assistant", "", tool_calls=[{"id": i} for i in ids])


def reply(call_id: str | None, content: str = "r") -> Message:
    return Message("tool", content, tool_call_id=call_id)


def test_each_result_belongs_to_one_call() -> None:
    pairs = BoundaryAwareCompactor()._find_call_pairs
    assert pairs([call("x"), call("x"), reply("x")]) == [(0, 2)]
    assert pairs([call("x"), call("x"), reply("x"), reply("x")]) == [(0, 2), (1, 3)]
    assert pairs([call("x"), reply("x"), call("x"), reply("x")]) == [(0, 1), (2, 3)]


def test_a_call_without_an_id_is_not_paired_with_plain_messages() -> None:
    messages = [call(None), Message("user", "hello")]
    assert BoundaryAwareCompactor()._find_call_pairs(messages) == []


# --- research_workspace -----------------------------------------------------


def test_different_content_under_one_id_is_refused() -> None:
    space = ResearchWorkspace()
    first = ResearchArtifact("a", "note", "first")
    space.add_artifact("main", first)
    space.add_artifact("main", ResearchArtifact("a", "note", "first"))
    with pytest.raises(ValueError, match="different content"):
        space.add_artifact("main", ResearchArtifact("a", "note", "second"))
    assert space.get_artifact("main", "a").content == "first"


def test_a_conflicting_merge_changes_nothing() -> None:
    space = ResearchWorkspace()
    branch = space.create_branch("side", "main")
    space.add_artifact("main", ResearchArtifact("a", "note", "first"))
    space.add_artifact("side", ResearchArtifact("new", "note", "extra"))
    space.add_artifact("side", ResearchArtifact("a", "note", "second"))
    with pytest.raises(ValueError, match="a"):
        space.merge("side", "main")
    assert space.get_artifact("main", "new") is None
    assert branch.status == "active"
