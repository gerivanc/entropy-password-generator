"""In-process tests for the command-line interface (`main()`)."""

import sys

import pytest

from entropy_password_generator import __version__
from entropy_password_generator.password_generator import MODES, main


def run_main(monkeypatch, capsys, *args):
    """Run main() with the given arguments; return (exit code, out, err)."""
    monkeypatch.setattr(sys, "argv", ["entropy-password-generator", *args])
    try:
        main()
        code = 0
    except SystemExit as exc:
        code = 0 if exc.code is None else exc.code
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def printed_password(out):
    lines = [ln for ln in out.splitlines() if ln.startswith("Password: ")]
    assert len(lines) == 1
    return lines[0][len("Password: "):]


@pytest.mark.parametrize("mode", sorted(MODES))
def test_every_mode_succeeds(monkeypatch, capsys, mode):
    code, out, _ = run_main(monkeypatch, capsys, "--mode", str(mode))
    assert code == 0
    assert len(printed_password(out)) == MODES[mode]["length"]
    assert ("Block I (" if mode <= 10 else "Block II (") in out


@pytest.mark.parametrize("length", [15, 72, 128])
def test_valid_custom_lengths_succeed(monkeypatch, capsys, length):
    code, out, _ = run_main(monkeypatch, capsys, "--length", str(length))
    assert code == 0
    assert len(printed_password(out)) == length


def test_default_length_is_72(monkeypatch, capsys):
    code, out, _ = run_main(monkeypatch, capsys)
    assert code == 0
    assert len(printed_password(out)) == 72


@pytest.mark.parametrize("length", [-1, 0, 5, 14, 129])
def test_out_of_range_length_exits_1(monkeypatch, capsys, length):
    code, out, _ = run_main(monkeypatch, capsys, f"--length={length}")
    assert code == 1
    assert "Error: Password length must be" in out
    assert "Password: " not in out


def test_no_character_types_exits_1(monkeypatch, capsys):
    code, out, _ = run_main(
        monkeypatch, capsys,
        "--no-uppercase", "--no-lowercase", "--no-digits", "--no-special",
    )
    assert code == 1
    assert "Error: At least one character type must be selected." in out


@pytest.mark.parametrize("args", [
    ("--mode", "0"),
    ("--mode", "21"),
    ("--length", "abc"),
    ("--unknown-option",),
])
def test_malformed_arguments_exit_2(monkeypatch, capsys, args):
    # Rejected by argparse itself, before any password is generated.
    code, _, err = run_main(monkeypatch, capsys, *args)
    assert code == 2
    assert "error:" in err


def test_low_entropy_warns_but_succeeds(monkeypatch, capsys):
    code, out, _ = run_main(
        monkeypatch, capsys,
        "--length", "15", "--no-uppercase", "--no-special",
    )
    assert code == 0
    assert "Warning: Password entropy (74.31 bits)" in out


def test_version_option(monkeypatch, capsys):
    code, out, _ = run_main(monkeypatch, capsys, "--version")
    assert code == 0
    assert out.strip().endswith(__version__)


def test_header_shows_version(monkeypatch, capsys):
    _, out, _ = run_main(monkeypatch, capsys)
    assert f"Version: {__version__}\n" in out
