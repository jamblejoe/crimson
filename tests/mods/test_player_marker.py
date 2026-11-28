from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest
from pytest_mock import MockerFixture

from crimson.mods import player_marker
from crimson.mods.player_marker import PULSE_AMOUNT, draw_player_markers, marker_color, ring_pulse
from grim.geom import Vec2


def _render_ctx(*healths: float) -> Any:
    players = [SimpleNamespace(pos=Vec2(100.0, 100.0), size=48.0, index=i, health=h) for i, h in enumerate(healths)]
    view = SimpleNamespace(camera=Vec2(0.0, 0.0), view_scale=Vec2(1.0, 1.0), scale=1.0)
    return cast(Any, SimpleNamespace(view=view, frame=SimpleNamespace(players=players, elapsed_ms=0.0)))


def test_marker_colors() -> None:
    assert marker_color(0, 1) != marker_color(0, 2)
    assert marker_color(0, 2) != marker_color(1, 2)


def test_ring_pulse_stays_in_range() -> None:
    values = [ring_pulse(float(ms)) for ms in range(0, 5000, 37)]
    assert min(values) >= 1.0 - PULSE_AMOUNT - 1e-9
    assert max(values) <= 1.0 + 1e-9


def test_markers_only_for_living_players(monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture) -> None:
    monkeypatch.setenv("CRIMSON_PLAYER_MARKER", "1")
    rl = mocker.patch.object(player_marker, "rl")
    draw_player_markers(_render_ctx(100.0, 0.0), alpha=1.0)
    assert rl.draw_ring.call_count == 1
    assert rl.draw_circle_sector.call_count == 1


def test_markers_can_be_disabled(monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture) -> None:
    monkeypatch.setenv("CRIMSON_PLAYER_MARKER", "0")
    rl = mocker.patch.object(player_marker, "rl")
    draw_player_markers(_render_ctx(100.0), alpha=1.0)
    rl.draw_ring.assert_not_called()
