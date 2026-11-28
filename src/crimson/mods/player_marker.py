"""Mod: make living players easier to spot in a crowd of monsters.

Each living player gets a dark halo (separates the sprite from the monsters
around it) and a bright, gently pulsing ring, drawn above the monsters and
below the player sprite. Purely presentational: nothing here touches the simulation.
"""

from __future__ import annotations

import math
import os
from typing import TYPE_CHECKING

from grim.math import clamp
from grim.raylib_api import rl, rl_color

from ..render.world import viewport

if TYPE_CHECKING:
    from ..render.world.context import WorldRenderCtx

# Set to "0" to turn the marker off (the upstream test suite does).
DISABLE_ENV_VAR = "CRIMSON_PLAYER_MARKER"

# Radii relative to the player's size (48 world units for a normal player).
HALO_RADIUS = 0.75
RING_RADIUS = 0.62
RING_WIDTH = 3.0
HALO_ALPHA = 0.45
RING_ALPHA = 0.9
PULSE_SPEED = 4.0
PULSE_AMOUNT = 0.15

# Single player: cyan. Two players: the trooper overlay colors (blue, orange).
_SOLO_COLOR = (90, 230, 255)
_PLAYER_COLORS = ((110, 140, 255), (255, 150, 90))
_SEGMENTS = 48


def player_marker_enabled() -> bool:
    return os.environ.get(DISABLE_ENV_VAR) != "0"


def marker_color(index: int, player_count: int) -> tuple[int, int, int]:
    if player_count <= 1:
        return _SOLO_COLOR
    return _PLAYER_COLORS[min(max(index, 0), len(_PLAYER_COLORS) - 1)]


def ring_pulse(elapsed_ms: float) -> float:
    """Ring alpha multiplier in [1 - PULSE_AMOUNT, 1]."""

    return 1.0 - PULSE_AMOUNT * 0.5 * (1.0 + math.sin(elapsed_ms * 0.001 * PULSE_SPEED))


def draw_player_markers(render_ctx: WorldRenderCtx, *, alpha: float) -> None:
    alpha = clamp(float(alpha), 0.0, 1.0)
    if alpha <= 1e-3 or not player_marker_enabled():
        return
    view = render_ctx.view
    players = render_ctx.frame.players
    pulse = ring_pulse(float(render_ctx.frame.elapsed_ms))
    rl.rl_set_texture(0)
    rl.begin_blend_mode(rl.BlendMode.BLEND_ALPHA)
    for player in players:
        if player.health <= 0.0:
            continue
        center = viewport.world_to_screen_with(player.pos, camera=view.camera, view_scale=view.view_scale).to_rl()
        size = float(player.size) * view.scale
        r, g, b = marker_color(int(player.index), len(players))
        halo = rl_color(0, 0, 0, int(255 * HALO_ALPHA * alpha + 0.5))
        rl.draw_circle_sector(center, size * HALO_RADIUS, 0.0, 360.0, _SEGMENTS, halo)
        ring = rl_color(r, g, b, int(255 * RING_ALPHA * pulse * alpha + 0.5))
        inner = size * RING_RADIUS
        rl.draw_ring(center, inner, inner + RING_WIDTH * view.scale, 0.0, 360.0, _SEGMENTS, ring)
    rl.end_blend_mode()
