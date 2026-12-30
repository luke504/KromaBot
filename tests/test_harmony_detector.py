"""Test per services/harmony_detector.py"""
import pytest

from services.harmony_detector import HarmonyDetector


@pytest.fixture
def detector():
    return HarmonyDetector()


def test_detect_harmony_too_few_colors(detector):
    result = detector.detect_harmony([(255, 0, 0)])
    assert result['primary_harmony'] is None
    assert result['confidence'] == 0
    assert result['all_harmonies'] == []


def test_detect_harmony_complementary(detector):
    """Rosso (0°) + Ciano (180°) → complementare."""
    result = detector.detect_harmony([(255, 0, 0), (0, 255, 255)], 'it')
    primary = result['primary_harmony']
    assert primary is not None
    assert primary['type'] == 'complementary'
    assert primary['confidence'] > 0


def test_detect_harmony_analogous(detector):
    """Rosso (0°) + Rosso-arancio (~30°) → analoga."""
    result = detector.detect_harmony([(255, 0, 0), (255, 128, 0)], 'it')
    primary = result['primary_harmony']
    assert primary is not None
    assert primary['type'] in ('analogous', 'complementary')


def test_detect_harmony_monochromatic(detector):
    """Stessa tonalità, luminosità diverse → monocromatica."""
    result = detector.detect_harmony(
        [(255, 0, 0), (200, 0, 0), (128, 0, 0)], 'it'
    )
    primary = result['primary_harmony']
    assert primary is not None
    assert primary['type'] == 'monochromatic'


def test_detect_harmony_all_harmonies_present(detector):
    """all_harmonies deve contenere tutte le definizioni."""
    result = detector.detect_harmony(
        [(255, 0, 0), (0, 255, 0), (0, 0, 255)], 'it'
    )
    assert len(result['all_harmonies']) == len(
        HarmonyDetector.HARMONY_DEFINITIONS
    )


def test_detect_harmony_confidence_range(detector):
    """Confidence deve essere tra 0 e 100."""
    result = detector.detect_harmony(
        [(255, 0, 0), (0, 255, 0), (0, 0, 255)], 'it'
    )
    for h in result['all_harmonies']:
        assert 0 <= h['confidence'] <= 100


def test_detect_harmony_translated_names_en(detector):
    """Con lang='en' i nomi devono essere in inglese."""
    result = detector.detect_harmony([(255, 0, 0), (0, 255, 255)], 'en')
    names = [h['name'] for h in result['all_harmonies']]
    assert 'Complementary' in names


def test_detect_harmony_translated_names_es(detector):
    result = detector.detect_harmony([(255, 0, 0), (0, 255, 255)], 'es')
    names = [h['name'] for h in result['all_harmonies']]
    assert 'Complementaria' in names


def test_format_harmony_report_too_few_colors(detector):
    analysis = detector.detect_harmony([(255, 0, 0)])
    report = detector.format_harmony_report(analysis, 'it')
    assert '❌' in report


def test_format_harmony_report_contains_sections(detector):
    analysis = detector.detect_harmony(
        [(255, 0, 0), (0, 255, 255)], 'it'
    )
    report = detector.format_harmony_report(analysis, 'it')
    assert 'Armonia Principale' in report
    assert 'Confidenza' in report
    assert 'Come usare' in report


def test_format_harmony_report_translated_en(detector):
    analysis = detector.detect_harmony(
        [(255, 0, 0), (0, 255, 255)], 'en'
    )
    report = detector.format_harmony_report(analysis, 'en')
    assert 'Primary Harmony' in report
    assert 'Confidence' in report