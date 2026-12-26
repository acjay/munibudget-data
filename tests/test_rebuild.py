"""Tests of the order the rebuild runs its steps in, with stand-ins for the scripts."""

import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import rebuild


def test_steps_name_real_scripts_and_earlier_steps() -> None:
    earlier: set[str] = set()
    for name, step in rebuild.STEPS.items():
        assert (rebuild.SCRIPTS / step.script).exists()
        assert set(step.needs) <= earlier
        earlier.add(name)


def test_each_step_waits_for_the_ones_it_needs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ran: list[tuple[str, str | None]] = []
    lock = threading.Lock()

    def record(folder: Path, script: str, argument: str | None) -> None:
        with lock:
            ran.append((script, argument))

    monkeypatch.setattr(rebuild, 'run_script', record)
    rebuild.run_steps(tmp_path)

    scripts = [script for script, _ in ran]
    assert len(ran) == sum(len(step.arguments or [None]) for step in rebuild.STEPS.values())
    for step in rebuild.STEPS.values():
        for need in step.needs:
            last_needed = len(scripts) - 1 - scripts[::-1].index(rebuild.STEPS[need].script)
            assert last_needed < scripts.index(step.script)


def test_a_failure_stops_the_steps_that_need_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ran: list[str] = []

    def fail_on_budgets(folder: Path, script: str, argument: str | None) -> None:
        ran.append(script)
        if script == rebuild.STEPS['budgets'].script:
            raise RuntimeError('budgets failed')

    monkeypatch.setattr(rebuild, 'run_script', fail_on_budgets)
    with pytest.raises(SystemExit, match='budgets failed'):
        rebuild.run_steps(tmp_path)

    assert rebuild.STEPS['debt statements'].script not in ran
    assert rebuild.STEPS['demographics'].script in ran
