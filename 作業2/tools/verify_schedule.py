"""Verify the coursework schedule using only Python's standard library.

Run from any working directory:
    python 作業2/tools/verify_schedule.py

The JSON is the editable schedule source. This check independently recomputes
the dependency graph, PERT expected durations, CPM timings and inclusive dates.
It does not change any file.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from graphlib import TopologicalSorter
from math import isclose
from pathlib import Path


def verify_schedule(path: Path) -> dict:
    schedule = json.loads(path.read_text(encoding="utf-8"))
    project_start = date.fromisoformat(schedule["project_start"])
    project_end = date.fromisoformat(schedule["project_end"])
    assert project_start == date(2026, 10, 1), "開始日期應為 2026-10-01"
    assert project_end == date(2026, 12, 21), "結束日期應為 2026-12-21"
    assert (project_end - project_start).days + 1 == 82
    assert schedule["total_duration"] == 82
    assert schedule["calendar_days"] is True, "本規劃包含週末與假日"

    rows = schedule["tasks"]
    by_id = {task["id"]: task for task in rows}
    assert len(by_id) == len(rows), "活動代號不可重複"
    assert set(by_id) == set("ABCDEFGHIJK"), "應包含 A～K 共 11 個活動"
    dependencies = {}
    successors = {task_id: [] for task_id in by_id}
    for task_id, task in by_id.items():
        duration = task["duration"]
        assert isinstance(duration, int) and duration > 0, task_id
        assert task["owner"] and task["name"], task_id
        predecessors = task["predecessors"]
        assert len(set(predecessors)) == len(predecessors), task_id
        assert task_id not in predecessors, task_id
        assert set(predecessors) <= by_id.keys(), task_id
        dependencies[task_id] = set(predecessors)
        for predecessor in predecessors:
            successors[predecessor].append(task_id)

        optimistic, likely, pessimistic = (
            task["optimistic"], task["most_likely"], task["pessimistic"]
        )
        assert 0 < optimistic <= likely <= pessimistic, task_id
        expected_duration = (optimistic + 4 * likely + pessimistic) / 6
        assert isclose(expected_duration, duration), f"{task_id}: PERT 期望工期錯誤"

    # TopologicalSorter raises CycleError if there is a dependency cycle.
    ordered = tuple(TopologicalSorter(dependencies).static_order())
    earliest_start, earliest_finish = {}, {}
    for task_id in ordered:
        earliest_start[task_id] = max(
            (earliest_finish[pred] for pred in dependencies[task_id]), default=0
        )
        earliest_finish[task_id] = earliest_start[task_id] + by_id[task_id]["duration"]

    roots = {task_id for task_id, preds in dependencies.items() if not preds}
    terminals = {task_id for task_id, children in successors.items() if not children}
    assert roots == {"A"} and terminals == {"K"}, "網路端點應為 A、K"
    computed_duration = max(earliest_finish[task_id] for task_id in terminals)
    assert computed_duration == 82, "前向計算的總工期應為 82 天"

    latest_start, latest_finish = {}, {}
    for task_id in reversed(ordered):
        latest_finish[task_id] = min(
            (latest_start[child] for child in successors[task_id]),
            default=computed_duration,
        )
        latest_start[task_id] = latest_finish[task_id] - by_id[task_id]["duration"]

    critical_tasks = set()
    for task_id in ordered:
        task = by_id[task_id]
        slack = latest_start[task_id] - earliest_start[task_id]
        expected = {
            "es": earliest_start[task_id],
            "ef": earliest_finish[task_id],
            "ls": latest_start[task_id],
            "lf": latest_finish[task_id],
            "slack": slack,
        }
        for field, calculated in expected.items():
            assert task[field] == calculated, f"{task_id}: {field} 應為 {calculated}"
        assert slack >= 0, task_id
        assert task["ef"] - task["es"] == task["duration"], task_id
        assert task["lf"] - task["ls"] == task["duration"], task_id
        assert task["slack"] == task["lf"] - task["ef"], task_id
        assert task["critical"] is (slack == 0), task_id
        expected_start = project_start + timedelta(days=task["es"])
        expected_end = project_start + timedelta(days=task["ef"] - 1)
        assert date.fromisoformat(task["start"]) == expected_start, task_id
        assert date.fromisoformat(task["end"]) == expected_end, task_id
        assert (expected_end - expected_start).days + 1 == task["duration"], task_id
        if slack == 0:
            critical_tasks.add(task_id)

    critical_paths = []

    def trace(task_id: str, path_ids: list[str]) -> None:
        if task_id in terminals:
            critical_paths.append(path_ids)
            return
        for child in successors[task_id]:
            if (
                child in critical_tasks
                and earliest_finish[task_id] == earliest_start[child]
            ):
                trace(child, path_ids + [child])

    for root in sorted(roots & critical_tasks):
        trace(root, [root])
    expected_path = ["A", "B", "C", "F", "H", "I", "J", "K"]
    assert critical_paths == [expected_path], "關鍵路徑應為 A-B-C-F-H-I-J-K"
    assert schedule["critical_path"] == expected_path
    assert critical_tasks == set(expected_path)
    assert sum(by_id[task_id]["duration"] for task_id in expected_path) == 82
    assert by_id["A"]["start"] == project_start.isoformat()
    assert by_id["K"]["end"] == project_end.isoformat()
    return schedule


if __name__ == "__main__":
    source = Path(__file__).resolve().parents[1] / "diagrams" / "schedule.json"
    result = verify_schedule(source)
    print("PASS: 11 activities; PERT estimates, dependencies, CPM and dates agree.")
    print("Period: 2026-10-01 through 2026-12-21, inclusive (82 calendar days).")
    print("Critical path: " + " -> ".join(result["critical_path"]))
