"""Mod: on-screen banner for the auto perk picker.

When a perk is auto-picked, its name shows big at the top middle of the screen
and fades out; the offered perks that were passed over are listed small below it.
Purely presentational: nothing here touches the simulation.
"""

from __future__ import annotations

from collections.abc import Sequence

import msgspec

from grim import canvas
from grim.fonts.grim_mono import GrimMonoFont, draw_grim_mono_text
from grim.fonts.small import SmallFontData, draw_small_text, measure_small_text_width
from grim.geom import Vec2
from grim.raylib_api import rl_color

BANNER_FADE_IN_MS = 150.0
BANNER_HOLD_MS = 2500.0
BANNER_FADE_OUT_MS = 1000.0
BANNER_TOTAL_MS = BANNER_FADE_IN_MS + BANNER_HOLD_MS + BANNER_FADE_OUT_MS
# Several perks can be picked back to back (multiple level-ups); keep the newest few on screen.
BANNER_MAX_ENTRIES = 3

BANNER_TOP_Y = 72.0
PICKED_SCALE = 1.5
PICKED_LINE_HEIGHT = 28.0 * PICKED_SCALE
SKIPPED_GAP = 2.0
ENTRY_GAP = 14.0


class BannerEntry(msgspec.Struct):
    picked: str
    skipped: tuple[str, ...]
    age_ms: float = 0.0


def banner_alpha(age_ms: float) -> float:
    if age_ms < 0.0 or age_ms >= BANNER_TOTAL_MS:
        return 0.0
    if age_ms < BANNER_FADE_IN_MS:
        return age_ms / BANNER_FADE_IN_MS
    if age_ms < BANNER_FADE_IN_MS + BANNER_HOLD_MS:
        return 1.0
    return max(0.0, 1.0 - (age_ms - BANNER_FADE_IN_MS - BANNER_HOLD_MS) / BANNER_FADE_OUT_MS)


def skipped_line(skipped: Sequence[str]) -> str:
    return "skipped: " + ", ".join(skipped) if skipped else ""


class AutoPerkBanner:
    def __init__(self) -> None:
        self.entries: list[BannerEntry] = []

    def reset(self) -> None:
        self.entries.clear()

    def push(self, picked: str, skipped: Sequence[str]) -> None:
        self.entries.insert(0, BannerEntry(picked=picked, skipped=tuple(skipped)))
        del self.entries[BANNER_MAX_ENTRIES:]

    def tick(self, dt_ms: float) -> None:
        for entry in self.entries:
            entry.age_ms += float(dt_ms)
        self.entries = [entry for entry in self.entries if entry.age_ms < BANNER_TOTAL_MS]

    def draw(self, mono: GrimMonoFont | None, small: SmallFontData) -> None:
        if mono is None or not self.entries:
            return
        center_x = float(canvas.width()) * 0.5
        y = BANNER_TOP_Y
        for entry in self.entries:
            alpha = banner_alpha(entry.age_ms)
            if alpha > 0.0:
                width = len(entry.picked) * mono.advance * PICKED_SCALE
                shadow = rl_color(0, 0, 0, int(180 * alpha))
                color = rl_color(255, 230, 140, int(255 * alpha))
                pos = Vec2(center_x - width * 0.5, y)
                draw_grim_mono_text(mono, entry.picked, Vec2(pos.x + 2.0, pos.y + 2.0), PICKED_SCALE, shadow)
                draw_grim_mono_text(mono, entry.picked, pos, PICKED_SCALE, color)
            y += PICKED_LINE_HEIGHT + SKIPPED_GAP
            line = skipped_line(entry.skipped)
            if line:
                if alpha > 0.0:
                    width = measure_small_text_width(small, line)
                    pos = Vec2(center_x - width * 0.5, y)
                    draw_small_text(small, line, Vec2(pos.x + 1.0, pos.y + 1.0), rl_color(0, 0, 0, int(160 * alpha)))
                    draw_small_text(small, line, pos, rl_color(200, 200, 200, int(220 * alpha)))
                y += float(small.cell_size)
            y += ENTRY_GAP
