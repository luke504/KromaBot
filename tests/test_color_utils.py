"""Test per utils/color_utils.py"""
import pytest

from utils.color_utils import (
    check_wcag_compliance,
    format_hsl,
    format_hsv,
    get_color_name,
    get_contrast_ratio,
    get_luminance,
    hsl_to_rgb,
    hsv_to_rgb,
    rgb_to_hex,
    rgb_to_hsl,
    rgb_to_hsv,
    sort_colors_by_hsv,
)


def test_rgb_to_hex_black():
    assert rgb_to_hex((0, 0, 0)) == '#000000'


def test_rgb_to_hex_white():
    assert rgb_to_hex((255, 255, 255)) == '#ffffff'


def test_rgb_to_hex_red():
    assert rgb_to_hex((255, 0, 0)) == '#ff0000'


def test_rgb_to_hex_padding():
    """Valori < 16 vanno zero-padded."""
    assert rgb_to_hex((1, 2, 3)) == '#010203'


@pytest.mark.parametrize("rgb,expected_it", [
    ((0, 0, 0), 'Nero'),
    ((255, 255, 255), 'Bianco'),
    ((128, 128, 128), 'Grigio'),
    ((255, 0, 0), 'Rosso'),
    ((0, 0, 255), 'Blu'),
])
def test_get_color_name_it(rgb, expected_it):
    assert get_color_name(rgb, 'it') == expected_it


@pytest.mark.parametrize("rgb,expected_en", [
    ((0, 0, 0), 'Black'),
    ((255, 255, 255), 'White'),
    ((128, 128, 128), 'Gray'),
    ((255, 0, 0), 'Red'),
    ((0, 0, 255), 'Blue'),
])
def test_get_color_name_en(rgb, expected_en):
    assert get_color_name(rgb, 'en') == expected_en


def test_get_color_name_default_lang_it():
    """Senza lang → italiano (DEFAULT_LANG)."""
    assert get_color_name((0, 0, 0)) == 'Nero'


def test_rgb_to_hsl_red():
    h, s, l = rgb_to_hsl((255, 0, 0))
    assert abs(h - 0.0) < 1
    assert abs(s - 100.0) < 1
    assert abs(l - 50.0) < 1


def test_rgb_to_hsl_white():
    h, s, l = rgb_to_hsl((255, 255, 255))
    assert abs(l - 100.0) < 1
    assert abs(s - 0.0) < 1


def test_rgb_to_hsv_red():
    h, s, v = rgb_to_hsv((255, 0, 0))
    assert abs(h - 0.0) < 1
    assert abs(s - 100.0) < 1
    assert abs(v - 100.0) < 1


def test_hsl_to_rgb_roundtrip():
    """rgb_to_hsl → hsl_to_rgb deve tornare al colore originale."""
    original = (128, 64, 192)
    h, s, l = rgb_to_hsl(original)
    r, g, b = hsl_to_rgb((h, s, l))
    assert (r, g, b) == original


def test_hsv_to_rgb_roundtrip():
    original = (128, 64, 192)
    h, s, v = rgb_to_hsv(original)
    r, g, b = hsv_to_rgb((h, s, v))
    assert (r, g, b) == original


def test_format_hsl():
    assert format_hsl((120.0, 50.0, 75.0)) == "H120° S50% L75%"


def test_format_hsv():
    assert format_hsv((120.0, 50.0, 75.0)) == "H120° S50% V75%"


def test_luminance_black():
    assert get_luminance((0, 0, 0)) == 0.0


def test_luminance_white():
    assert abs(get_luminance((255, 255, 255)) - 1.0) < 0.01


def test_contrast_ratio_black_white():
    """Bianco su nero → 21:1 (massimo)."""
    ratio = get_contrast_ratio((0, 0, 0), (255, 255, 255))
    assert abs(ratio - 21.0) < 0.1


def test_contrast_ratio_same_color():
    """Stesso colore → 1:1."""
    ratio = get_contrast_ratio((128, 128, 128), (128, 128, 128))
    assert abs(ratio - 1.0) < 0.01


def test_contrast_ratio_symmetric():
    """get_contrast_ratio(a, b) == get_contrast_ratio(b, a)."""
    a, b = (255, 0, 0), (0, 255, 0)
    assert abs(get_contrast_ratio(a, b) - get_contrast_ratio(b, a)) < 0.001


def test_check_wcag_compliance_black_white():
    """Bianco su nero → tutti i criteri superati."""
    result = check_wcag_compliance((255, 255, 255), (0, 0, 0))
    assert result['aa_normal'] is True
    assert result['aa_large'] is True
    assert result['aaa_normal'] is True
    assert result['aaa_large'] is True
    assert result['pass_rate'] == 1.0


def test_check_wcag_compliance_low_contrast():
    """Grigio su grigio → nessun criterio superato."""
    result = check_wcag_compliance((128, 128, 128), (130, 130, 130))
    assert result['aa_normal'] is False
    assert result['aa_large'] is False
    assert result['aaa_normal'] is False
    assert result['aaa_large'] is False
    assert result['pass_rate'] == 0.0


def test_sort_colors_by_hsv_orders_by_hue():
    colors = [(0, 0, 255), (255, 0, 0), (0, 255, 0)]
    sorted_colors = sort_colors_by_hsv(colors)
    # Rosso (h≈0) < Verde (h≈120) < Blu (h≈240)
    assert sorted_colors == [(255, 0, 0), (0, 255, 0), (0, 0, 255)]