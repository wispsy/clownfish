"""Tests for theme management and color palettes."""

from __future__ import annotations

from clownfish.config import TerminalConfig
from clownfish.themes import THEMES, apply_theme_to_config, get_theme, list_themes


def test_list_themes() -> None:
    theme_pairs = list_themes()
    theme_ids = [t[0] for t in theme_pairs]
    assert "clownfish_dark" in theme_ids
    assert "nord" in theme_ids
    assert "dracula" in theme_ids
    assert "solarized_dark" in theme_ids
    assert "solarized_light" in theme_ids
    assert "catppuccin_mocha" in theme_ids
    assert "monokai" in theme_ids
    assert "one_dark" in theme_ids
    assert "wispsy" in theme_ids
    assert len(theme_pairs) == 9


def test_get_theme_lookup() -> None:
    dracula = get_theme("dracula")
    assert dracula.name == "dracula"
    assert dracula.display_name == "Dracula"
    assert dracula.default_bg == (40, 42, 54)
    assert dracula.cursor_color == "#f8f8f2"


def test_get_theme_fallback() -> None:
    unknown = get_theme("nonexistent_theme")
    assert unknown.name == "clownfish_dark"


def test_apply_theme_to_config() -> None:
    cfg = TerminalConfig()
    apply_theme_to_config(cfg, "nord")

    assert cfg.theme == "nord"
    assert cfg.cursor_color == "#eceff4"
    assert cfg.selection_color == "#434c5e"
    assert cfg.tab_bar_bg == "#242933"


def test_theme_properties_complete() -> None:
    for theme_id, _ in list_themes():
        theme = THEMES[theme_id]
        assert theme.name == theme_id
        assert theme.display_name
        assert isinstance(theme.default_bg, tuple) and len(theme.default_bg) == 3
        assert isinstance(theme.default_fg, tuple) and len(theme.default_fg) == 3
        assert theme.cursor_color.startswith("#")
        assert theme.selection_color.startswith("#")
        assert theme.tab_bar_bg.startswith("#")


def test_wispsy_palette_preserves_truecolor_and_resets():
    from clownfish.core.parser import VT100Parser
    from clownfish.core.screen import ScreenBuffer
    from clownfish.frontends.tkinter.renderer import TkCanvasRenderer

    config = TerminalConfig()
    assert apply_theme_to_config(config, "wispsy")
    assert config.default_bg == (37, 37, 37)
    assert config.cursor_color == "#a98bde"
    assert len(get_theme("wispsy").ansi_palette) == 16
    renderer = object.__new__(TkCanvasRenderer)
    renderer.config = config
    screen = ScreenBuffer(cols=20, rows=2)
    screen.default_fg, screen.default_bg = config.default_fg, config.default_bg
    responses = []
    parser = VT100Parser(screen, write_response=responses.append)
    parser.feed("A\x1b[31mB\x1b[38;2;205;49;49mC\x1b[38:5:4mD\x1b[39mE\x1b[7mF")
    colors = [renderer._resolve_colors(cell.style, screen) for cell in screen.grid[0][:6]]
    assert colors[0] == (config.default_fg, config.default_bg)
    assert colors[1][0] == get_theme("wispsy").ansi_palette[1]
    assert colors[2][0] == (205, 49, 49)  # truecolor equal to original ANSI red
    assert colors[3][0] == get_theme("wispsy").ansi_palette[4]
    assert colors[4][0] == config.default_fg
    assert colors[5] == (config.default_bg, config.default_fg)
    parser.feed("\x1b]10;?\x07\x1b]11;?\x07")
    assert responses == [b"\x1b]10;rgb:e1e1/e1e1/e1e1\x1b\\", b"\x1b]11;rgb:2525/2525/2525\x1b\\"]
    apply_theme_to_config(config, "nord")
    assert renderer._resolve_colors(screen.grid[0][1].style, screen)[0] == screen.ANSI_16[1]
    assert renderer._resolve_colors(screen.grid[0][2].style, screen)[0] == (205, 49, 49)
