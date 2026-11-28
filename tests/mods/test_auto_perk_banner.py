from __future__ import annotations

from crimson.mods.auto_perk_banner import (
    BANNER_FADE_IN_MS,
    BANNER_HOLD_MS,
    BANNER_MAX_ENTRIES,
    BANNER_TOTAL_MS,
    AutoPerkBanner,
    banner_alpha,
    skipped_line,
)


def test_banner_alpha_fades_in_holds_and_fades_out() -> None:
    assert banner_alpha(0.0) == 0.0
    assert banner_alpha(BANNER_FADE_IN_MS / 2) == 0.5
    assert banner_alpha(BANNER_FADE_IN_MS + BANNER_HOLD_MS / 2) == 1.0
    fading = banner_alpha(BANNER_FADE_IN_MS + BANNER_HOLD_MS + 1.0)
    assert 0.0 < fading < 1.0
    assert banner_alpha(BANNER_TOTAL_MS) == 0.0


def test_banner_keeps_newest_first_and_expires() -> None:
    banner = AutoPerkBanner()
    for index in range(BANNER_MAX_ENTRIES + 1):
        banner.push(f"perk {index}", ["other"])
    assert [entry.picked for entry in banner.entries] == [f"perk {i}" for i in range(BANNER_MAX_ENTRIES, 0, -1)]
    banner.tick(BANNER_TOTAL_MS)
    assert banner.entries == []


def test_skipped_line() -> None:
    assert skipped_line([]) == ""
    assert skipped_line(["Dodger", "Ninja"]) == "skipped: Dodger, Ninja"
