import importlib.util
import sys

from scripts import check_environment


def test_required_paths_exist():
    for relative_path in check_environment.REQUIRED_PATHS:
        assert (check_environment.ROOT / relative_path).exists(), relative_path


def test_required_packages_are_installed():
    for package in check_environment.REQUIRED_PACKAGES:
        assert importlib.util.find_spec(package) is not None, package


def test_python_version_gate():
    assert sys.version_info >= (3, 10)


def test_status_helper_prints_and_returns_flag(capsys):
    assert check_environment._status(True, "ready", "detail") is True
    assert check_environment._status(False, "broken") is False
    output = capsys.readouterr().out
    assert "[OK  ] ready - detail" in output
    assert "[FAIL] broken" in output
