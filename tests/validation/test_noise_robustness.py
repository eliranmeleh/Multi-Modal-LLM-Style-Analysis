"""Noise robustness: labels hold with and without noise injection (docs/SPEC.md section 7)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.validation.conftest import assert_recorded_verdict


def test_noise_robustness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert_recorded_verdict("noise", tmp_path, monkeypatch)
