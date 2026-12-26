"""Tests for the public `generate_password()` function."""

import pytest

from entropy_password_generator import generate_password
from entropy_password_generator.password_generator import (
    AMBIG_DIGITS, AMBIG_LOWERCASE, AMBIG_SPECIAL, AMBIG_UPPERCASE, DIGITS,
    LOWERCASE_LETTERS, MODES, SPECIAL_CHARS, UPPERCASE_LETTERS,
)

CHARSETS = {
    "use_uppercase": UPPERCASE_LETTERS,
    "use_lowercase": LOWERCASE_LETTERS,
    "use_digits": DIGITS,
    "use_special": SPECIAL_CHARS,
}
AMBIGUOUS = set(
    AMBIG_UPPERCASE + AMBIG_LOWERCASE + AMBIG_DIGITS + AMBIG_SPECIAL
)

# Entropy (bits) published for each mode in README.md and
# PASSWORDENTROPYCALCULATION.md.
DOCUMENTED_ENTROPY = {
    1: 138.75, 2: 138.75, 3: 136.81, 4: 124.08, 5: 124.08,
    6: 126.85, 7: 142.90, 8: 152.16, 9: 144.54, 10: 144.54,
    11: 95.10, 12: 117.14, 13: 99.08, 14: 99.08, 15: 152.16,
    16: 202.88, 17: 266.27, 18: 380.39, 19: 475.49, 20: 811.50,
}

# Output is random, so character rules are checked over several passwords.
SAMPLES = 50


def test_all_20_modes_are_defined():
    assert sorted(MODES) == list(range(1, 21))


@pytest.mark.parametrize("mode", sorted(MODES))
def test_mode_length_and_entropy(mode):
    password, entropy = generate_password(**MODES[mode])
    assert len(password) == MODES[mode]["length"]
    assert entropy == pytest.approx(DOCUMENTED_ENTROPY[mode], abs=0.01)


@pytest.mark.parametrize("mode", sorted(MODES))
def test_mode_uses_only_and_all_selected_types(mode):
    config = MODES[mode]
    for _ in range(SAMPLES):
        password, _ = generate_password(**config)
        for option, charset in CHARSETS.items():
            assert bool(set(password) & set(charset)) == config[option]
        if config["avoid_ambiguous"]:
            assert not set(password) & AMBIGUOUS


@pytest.mark.parametrize("length, expected", [(15, 97.62), (128, 833.00)])
def test_custom_entropy_with_ambiguous(length, expected):
    password, entropy = generate_password(
        length=length, avoid_ambiguous=False
    )
    assert len(password) == length
    assert entropy == pytest.approx(expected, abs=0.01)


@pytest.mark.parametrize("length", [-1, 0, 14, 129, 20.0, "20", None])
def test_invalid_length_raises(length):
    with pytest.raises(ValueError, match="between 15 and 128"):
        generate_password(length=length)


def test_no_character_types_raises():
    with pytest.raises(ValueError, match="At least one character type"):
        generate_password(
            use_uppercase=False, use_lowercase=False,
            use_digits=False, use_special=False,
        )


def test_passwords_are_not_repeated():
    passwords = {generate_password()[0] for _ in range(SAMPLES)}
    assert len(passwords) == SAMPLES


def test_low_entropy_prints_warning(capsys):
    generate_password(length=15, use_uppercase=False, use_special=False)
    assert "Warning: Password entropy (74.31 bits)" in capsys.readouterr().out


def test_strong_password_prints_nothing(capsys):
    generate_password(length=24)
    assert capsys.readouterr().out == ""
