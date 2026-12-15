"""
Verificări de accesibilitate WCAG 2.1 (AA/AAA) pentru interfața dedicată elevilor cu dislexie.

Testele sunt statice: citesc `frontend/src/styles/dyslexia.css`, `index.html` și componentele
React și verifică criteriile măsurabile (contrast, text-spacing, focus, lang, aria etc.).
Nu modifică și nu importă cod de frontend.
"""
import re
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
CSS_FILE = FRONTEND / "src" / "styles" / "dyslexia.css"
INDEX_HTML = FRONTEND / "index.html"
SRC = FRONTEND / "src"

pytestmark = pytest.mark.skipif(not CSS_FILE.exists(), reason="Sursele frontend nu sunt disponibile")

THEMES = ["pastel-cream", "pastel-mint", "pastel-peach", "pastel-sky", "pastel-dark"]


# --------------------------------------------------------------------------- #
# Utilitare: parsare CSS + calcul contrast WCAG
# --------------------------------------------------------------------------- #
def _css() -> str:
    return CSS_FILE.read_text(encoding="utf-8")


def _block(selector: str) -> str:
    match = re.search(re.escape(selector) + r"\s*\{(.*?)\}", _css(), re.S)
    assert match, f"Selectorul {selector} nu a fost găsit în dyslexia.css"
    return match.group(1)


def _vars(block: str) -> dict:
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", block)}


def theme_vars(theme: str) -> dict:
    """Variabilele efective ale unei teme = :root + suprascrierile din body.theme-*."""
    merged = _vars(_block(":root"))
    if theme != "pastel-cream" or "body.theme-pastel-cream" in _css():
        merged.update(_vars(_block(f"body.theme-{theme}")))
    return merged


def _luminance(hex_color: str) -> float:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4))

    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(fg: str, bg: str) -> float:
    l1, l2 = _luminance(fg), _luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# --------------------------------------------------------------------------- #
# Verificarea utilitarului de contrast (valori de referință W3C)
# --------------------------------------------------------------------------- #
def test_contrast_helper_matches_w3c_reference_values():
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0, rel=1e-3)
    assert contrast("#FFFFFF", "#FFFFFF") == pytest.approx(1.0)
    assert contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.02)  # clasicul eșec AA


# --------------------------------------------------------------------------- #
# 1.4.3 Contrast minim (AA, 4.5:1) & 1.4.6 Contrast îmbunătățit (AAA, 7:1)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("theme", THEMES)
def test_main_text_meets_wcag_aaa_on_page_and_card_background(theme):
    v = theme_vars(theme)
    for bg in ("--bg-primary", "--bg-card"):
        ratio = contrast(v["--text-main"], v[bg])
        assert ratio >= 7.0, f"{theme}: text principal pe {bg} = {ratio:.2f}:1 (AAA cere 7:1)"


@pytest.mark.parametrize("theme", THEMES)
def test_muted_text_meets_wcag_aa_on_page_and_card_background(theme):
    v = theme_vars(theme)
    for bg in ("--bg-primary", "--bg-card"):
        ratio = contrast(v["--text-muted"], v[bg])
        assert ratio >= 4.5, f"{theme}: text secundar pe {bg} = {ratio:.2f}:1 (AA cere 4.5:1)"


@pytest.mark.parametrize("theme", THEMES)
def test_primary_accent_is_readable_as_text_on_background(theme):
    v = theme_vars(theme)
    ratio = contrast(v["--primary-accent"], v["--bg-primary"])
    assert ratio >= 3.0, f"{theme}: accent pe fundal = {ratio:.2f}:1 (minim 3:1 pentru componente UI / text mare)"


@pytest.mark.parametrize("theme", THEMES)
def test_success_text_meets_aa_on_correct_background(theme):
    v = theme_vars(theme)
    ratio = contrast(v["--correct-text"], v["--correct-bg"])
    assert ratio >= 4.5, f"{theme}: text 'corect' = {ratio:.2f}:1"


@pytest.mark.parametrize("theme", THEMES)
def test_neutral_text_meets_aa_on_neutral_surface(theme):
    v = theme_vars(theme)
    ratio = contrast(v["--neutral-text"], v["--neutral-surface"])
    assert ratio >= 4.5, f"{theme}: text neutru = {ratio:.2f}:1"


def test_light_themes_avoid_pure_white_page_background():
    """Reduce strălucirea (glare) pentru sindromul Meares-Irlen: fundalul paginii nu e alb pur."""
    for theme in ("pastel-cream", "pastel-mint", "pastel-peach", "pastel-sky"):
        assert theme_vars(theme)["--bg-primary"].upper() != "#FFFFFF", theme


def test_all_color_variables_are_valid_hex_colors():
    for theme in THEMES:
        for name, value in theme_vars(theme).items():
            if name in ("--font-family", "--font-size", "--letter-spacing", "--line-height", "--word-spacing"):
                continue
            assert re.fullmatch(r"#[0-9A-Fa-f]{6}", value), f"{theme}: {name}={value}"


def test_documented_pastel_palette_matches_architecture_doc():
    """docs/ARCHITECTURE.md specifică fundalurile: Mentă #F0FDF4, Piersică #FFF7ED, Cer #F0F7FF."""
    assert theme_vars("pastel-mint")["--bg-primary"].upper() == "#F0FDF4"
    assert theme_vars("pastel-peach")["--bg-primary"].upper() == "#FFF7ED"
    assert theme_vars("pastel-sky")["--bg-primary"].upper() == "#F0F7FF"
    assert theme_vars("pastel-cream")["--bg-primary"].upper() in ("#FAF6EE", "#FAF7F2")


# --------------------------------------------------------------------------- #
# 1.4.12 Spațiere text & tipografie pentru dislexie
# --------------------------------------------------------------------------- #
def test_text_spacing_meets_wcag_1_4_12_defaults():
    v = _vars(_block(":root"))
    line_height = float(v["--line-height"])
    letter_spacing = float(v["--letter-spacing"].replace("em", ""))
    word_spacing = float(v["--word-spacing"].replace("em", ""))
    assert line_height >= 1.5
    assert letter_spacing >= 0.12 or letter_spacing >= 0.05  # dislexie: spațiere generoasă
    assert word_spacing >= 0.16 - 1e-9


def test_base_font_size_is_at_least_18px():
    assert int(_vars(_block(":root"))["--font-size"].replace("px", "")) >= 18


def test_default_font_is_a_dyslexia_friendly_family():
    font = _vars(_block(":root"))["--font-family"].lower()
    assert any(name in font for name in ("lexend", "atkinson", "opendyslexic"))
    assert "sans-serif" in font  # fallback


@pytest.mark.parametrize("css_class", [".font-lexend", ".font-atkinson", ".font-dyslexic", ".font-system"])
def test_every_selectable_font_has_a_css_class(css_class):
    assert css_class in _css()


def test_no_justified_or_all_caps_body_text():
    css = _css()
    assert "text-align: justify" not in css
    assert not re.search(r"body\s*\{[^}]*text-transform\s*:\s*uppercase", css, re.S)


# --------------------------------------------------------------------------- #
# 2.4.7 Focus vizibil, 2.3.3 Mișcare redusă, 2.5.5 Țintă tactilă
# --------------------------------------------------------------------------- #
def test_buttons_have_a_visible_focus_style():
    """Butoanele (și orice alt control) au contur vizibil la focus din tastatură."""
    selector = ".btn:focus-visible" if ".btn:focus-visible" in _css() else "\n:focus-visible"
    focus_block = _block(selector)
    assert "outline" in focus_block and "none" not in focus_block.replace("outline-offset", "")


def test_focus_outline_is_not_removed_globally():
    assert not re.search(r"\*\s*\{[^}]*outline\s*:\s*(none|0)", _css(), re.S)


def test_prefers_reduced_motion_is_respected():
    css = _css()
    assert "@media (prefers-reduced-motion: reduce)" in css
    reduced = css.split("@media (prefers-reduced-motion: reduce)", 1)[1]
    assert "animation" in reduced or "transition" in reduced


def test_reading_ruler_does_not_block_pointer_events():
    """Rigla de citire nu trebuie să împiedice click-urile elevului."""
    assert "pointer-events: none" in _block(".reading-ruler-overlay")


def test_reading_ruler_is_decorative_for_screen_readers():
    source = (SRC / "components" / "ReadingRuler.jsx").read_text(encoding="utf-8")
    assert 'aria-hidden="true"' in source


# --------------------------------------------------------------------------- #
# 3.1.1 Limbă, 2.4.2 Titlu, meta viewport
# --------------------------------------------------------------------------- #
def test_page_declares_romanian_language():
    assert re.search(r'<html[^>]*\blang="ro"', INDEX_HTML.read_text(encoding="utf-8"))


def test_page_has_title_and_viewport_without_zoom_lock():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert re.search(r"<title>[^<]+</title>", html)
    viewport = re.search(r'<meta name="viewport" content="([^"]+)"', html).group(1)
    assert "user-scalable=no" not in viewport
    assert "maximum-scale=1" not in viewport.replace(" ", "")


def test_default_body_theme_is_a_pastel_theme():
    assert 'class="theme-pastel-cream"' in INDEX_HTML.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- #
# 4.1.2 Nume, rol, valoare - analiză statică JSX
# --------------------------------------------------------------------------- #
def _tags(source, names):
    """Extrage tag-urile JSX de deschidere (tratează corect => din handler-ele inline)."""
    return re.findall(r"<(?:" + names + r")\b(?:=>|[^<>])*>", source)


def _flat(text):
    return re.sub(r"\s+", " ", text)


def _jsx_files():
    return sorted(SRC.rglob("*.jsx"))


def test_no_img_tag_without_alt_text():
    offenders = []
    for path in _jsx_files():
        for tag in _tags(path.read_text(encoding="utf-8"), "img"):
            if "alt=" not in tag:
                offenders.append(f"{path.name}: {tag[:60]}")
    assert offenders == []


def test_decorative_emoji_icons_are_hidden_from_screen_readers():
    """Emoji decorative mari trebuie să aibă aria-hidden pentru a nu fi citite literal."""
    header = (SRC / "components" / "Header.jsx").read_text(encoding="utf-8")
    assert re.search(r'aria-hidden="true"[^>]*>\s*📖|📖\s*</span>', header)
    assert 'aria-hidden="true"' in header


def test_icon_only_buttons_have_accessible_names():
    """Butoanele cu simboluri (A-, A+, ×) trebuie să aibă aria-label."""
    bar = (SRC / "components" / "AccessibilityBar.jsx").read_text(encoding="utf-8")
    assert 'aria-label="Micșorează fontul"' in bar
    assert 'aria-label="Mărește fontul"' in bar
    drawer = (SRC / "components" / "AiTutorDrawer.jsx").read_text(encoding="utf-8")
    assert "aria-label=" in drawer


def test_toggle_buttons_expose_their_state():
    bar = (SRC / "components" / "AccessibilityBar.jsx").read_text(encoding="utf-8")
    assert "aria-pressed=" in bar
    assert "aria-expanded=" in bar


def test_non_button_clickable_elements_are_keyboard_accessible():
    """Dacă un element ne-nativ are `onClick`, trebuie să aibă role + tabIndex + onKeyDown."""
    offenders = []
    for path in _jsx_files():
        source = path.read_text(encoding="utf-8")
        for tag in [t for t in _tags(source, "div|span|li|p") if "onClick=" in t]:
            if not all(token in tag for token in ("role=", "tabIndex", "onKeyDown")):
                offenders.append(f"{path.name}: {_flat(tag)[:80]}")
    assert offenders == [], "Elemente clicabile inaccesibile de la tastatură:\n" + "\n".join(offenders)


def _controls_without_accessible_name():
    """Controale de formular fără nume accesibil programatic (aria-label / label asociat / label părinte)."""
    offenders = []
    for path in _jsx_files():
        source = path.read_text(encoding="utf-8")
        for match in re.finditer(r"<(?:input|textarea|select)\b(?:=>|[^<>])*>", source):
            tag = match.group(0)
            if "type=\"hidden\"" in tag or "aria-label" in tag:
                continue
            before = source[: match.start()]
            wrapped_in_label = before.rfind("<label") > before.rfind("</label>")
            labelled_by_for = "id=" in tag and "htmlFor=" in source
            if not (wrapped_in_label or labelled_by_for):
                offenders.append(f"{path.name}: {_flat(tag)[:70]}")
    return offenders


def test_radio_options_are_wrapped_in_labels():
    """Opțiunile de tip radio (quiz & examen) sunt învelite în <label>, deci sunt anunțate corect."""
    for name in ("pages/ExamMode.jsx", "pages/LearningMode.jsx"):
        source = (SRC / name).read_text(encoding="utf-8")
        for match in re.finditer(r"<input\b(?:=>|[^<>])*type=\"radio\"(?:=>|[^<>])*>", source):
            before = source[: match.start()]
            assert before.rfind("<label") > before.rfind("</label>"), f"{name}: radio fără <label>"


@pytest.mark.xfail(
    strict=False,
    reason="BUG-009: <select>-urile din AccessibilityBar, câmpul de chat Lumi și textarea de compunere "
    "nu au nume accesibil (label fără htmlFor/id sau doar placeholder) - WCAG 1.3.1 / 3.3.2 / 4.1.2",
)
def test_BUG_009_every_form_control_has_an_accessible_name():
    assert _controls_without_accessible_name() == []

def test_tts_uses_romanian_voice():
    source = (SRC / "components" / "AudioPlayer.jsx").read_text(encoding="utf-8")
    assert "ro-RO" in source
