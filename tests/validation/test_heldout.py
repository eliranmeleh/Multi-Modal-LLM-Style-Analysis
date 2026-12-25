"""Held-out generalization: reserved texts are classified as expected (docs/SPEC.md section 7)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.validation.conftest import assert_recorded_verdict


def test_heldout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert_recorded_verdict("heldout", tmp_path, monkeypatch)
