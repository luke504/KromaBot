"""Test per services/accessibility_checker.py"""
import pytest

from services.accessibility_checker import AccessibilityChecker


@pytest.fixture
def checker():
    return AccessibilityChecker()


def test_analyze_too_few_colors(checker):
    result = checker.analyze_palette_accessibility([(255, 0, 0)])
    assert 'error' in result
    assert result['best_pairs'] == []
    assert result['worst_pairs'] == []


def test_analyze_empty_palette(checker):
    result = checker.analyze_palette_accessibility([])
    assert 'error' in result


def test_analyze_black_white(checker):
    """Bianco su nero → coppia perfetta."""
    result = checker.analyze_palette_accessibility(
        [(0, 0, 0), (255, 255, 255)]
    )
    assert result['accessible_pairs'] == 2  # entrambe le direzioni
    assert result['total_combinations'] == 2
    best = result['best_pairs'][0]
    assert best['compliance']['aa_normal'] is True
    assert best['compliance']['aaa_normal'] is True


def test_analyze_low_contrast_pair(checker):
    """Due grigi simili → nessuna coppia accessibile."""
    result = checker.analyze_palette_accessibility(
        [(128, 128, 128), (130, 130, 130)]
    )
    assert result['accessible_pairs'] == 0


def test_analyze_total_combinations(checker):
    """N colori → N*(N-1) combinazioni direzionali."""
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
    result = checker.analyze_palette_accessibility(colors)
    # 3 colori → 3 coppie × 2 direzioni = 6
    assert result['total_combinations'] == 6


def test_analyze_best_pairs_sorted_by_ratio(checker):
    """best_pairs deve essere ordinato per ratio decrescente."""
    colors = [(0, 0, 0), (255, 255, 255), (128, 128, 128)]
    result = checker.analyze_palette_accessibility(colors)
    ratios = [p['compliance']['ratio'] for p in result['best_pairs']]
    assert ratios == sorted(ratios, reverse=True)


def test_analyze_recommendations_present(checker):
    result = checker.analyze_palette_accessibility(
        [(0, 0, 0), (255, 255, 255)]
    )
    assert len(result['recommendations']) > 0


def test_format_report_too_few_colors(checker):
    analysis = checker.analyze_palette_accessibility([(255, 0, 0)])
    report = checker.format_accessibility_report(analysis, 'it')
    assert '❌' in report


def test_format_report_contains_sections(checker):
    analysis = checker.analyze_palette_accessibility(
        [(0, 0, 0), (255, 255, 255)]
    )
    report = checker.format_accessibility_report(analysis, 'it')
    assert 'Accessibilità WCAG' in report
    assert 'Migliori Combinazioni' in report
    assert 'Raccomandazioni' in report


def test_format_report_translated_en(checker):
    analysis = checker.analyze_palette_accessibility(
        [(0, 0, 0), (255, 255, 255)]
    )
    report = checker.format_accessibility_report(analysis, 'en')
    assert 'WCAG Accessibility' in report
    assert 'Best Combinations' in report