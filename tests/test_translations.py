"""Test per utils/translations.py"""
import pytest

from utils.translations import (
    DEFAULT_LANG,
    LANGUAGE_NAMES,
    TRANSLATIONS,
    t,
)


def test_all_languages_have_same_keys():
    """Ogni lingua deve avere esattamente lo stesso set di chiavi."""
    base_keys = set(TRANSLATIONS['it'].keys())
    for lang, strings in TRANSLATIONS.items():
        assert set(strings.keys()) == base_keys, (
            f"Chiavi mancanti/extra per '{lang}': "
            f"mancanti={base_keys - set(strings.keys())}, "
            f"extra={set(strings.keys()) - base_keys}"
        )


def test_default_lang_is_valid():
    assert DEFAULT_LANG in TRANSLATIONS
    assert DEFAULT_LANG in LANGUAGE_NAMES


@pytest.mark.parametrize("lang", list(TRANSLATIONS.keys()))
def test_t_returns_non_empty_for_all_keys(lang):
    """t() non deve mai restituire stringa vuota per chiavi esistenti
    (tranne photo_type_empty che è volutamente vuota)."""
    for key in TRANSLATIONS[lang]:
        value = t(key, lang)
        if key == 'photo_type_empty':
            assert value == ''
        else:
            assert value, f"t('{key}', '{lang}') è vuoto"


def test_t_unknown_key_fallback():
    """Chiave sconosciuta → restituisce la chiave stessa."""
    assert t('chiave_inesistente', 'it') == 'chiave_inesistente'
    assert t('chiave_inesistente', 'en') == 'chiave_inesistente'


def test_t_unknown_lang_fallback_to_default():
    """Lingua sconosciuta → fallback a DEFAULT_LANG."""
    value = t('welcome_title', 'xx')
    assert value == TRANSLATIONS[DEFAULT_LANG]['welcome_title']


def test_t_format_kwargs():
    """t() deve formattare i placeholder."""
    result = t('language_changed', 'it', lang_name='Italiano 🇮🇹')
    assert 'Italiano 🇮🇹' in result


def test_t_format_missing_kwarg_does_not_crash():
    """Placeholder mancante → nessuna eccezione, stringa invariata."""
    # 'language_changed' ha {lang_name}; non lo passiamo
    result = t('language_changed', 'it')
    assert '{lang_name}' in result


def test_t_format_extra_kwarg_ignored():
    """Kwarg extra → nessuna eccezione."""
    result = t('welcome_title', 'it', unused='x')
    assert result == TRANSLATIONS['it']['welcome_title']


def test_language_names_complete():
    """LANGUAGE_NAMES deve coprire tutte le lingue di TRANSLATIONS."""
    assert set(LANGUAGE_NAMES.keys()) == set(TRANSLATIONS.keys())