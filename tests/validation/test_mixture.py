"""Synthetic mixture: spliced passages are flagged and located (docs/SPEC.md section 7)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.validation.conftest import assert_recorded_verdict


def test_mixture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert_recorded_verdict("mixture", tmp_path, monkeypatch)
