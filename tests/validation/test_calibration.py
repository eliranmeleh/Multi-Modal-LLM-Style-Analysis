"""Calibration: repeated rewrites of the same chunks vary little (docs/SPEC.md section 7)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.validation.conftest import assert_recorded_verdict


def test_calibration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert_recorded_verdict("calibration", tmp_path, monkeypatch)
