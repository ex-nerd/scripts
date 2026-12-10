from common.helpers import (
    CommandResult,
    Status,
    natural_sort,
    normalize_value,
    not_empty,
)


def test_status_and_command_result_truthiness() -> None:
    assert bool(Status.SUCCESS) is True
    assert bool(Status.SKIPPED) is True
    assert bool(Status.DRY_RUN) is True
    assert bool(Status.ERROR) is False

    ok_res = CommandResult(Status.SUCCESS, stdout="out")
    err_res = CommandResult(Status.ERROR, stderr="boom")
    assert ok_res.ok is True
    assert bool(ok_res) is True
    assert err_res.ok is False
    assert bool(err_res) is False


def test_natural_sort_orders_numeric_tokens() -> None:
    paths = [
        "img10.jpg",
        "img2.jpg",
        "img1.jpg",
        "img20.jpg",
    ]
    sorted_paths = sorted(paths, key=natural_sort)
    assert sorted_paths == ["img1.jpg", "img2.jpg", "img10.jpg", "img20.jpg"]


def test_not_empty() -> None:
    assert not_empty(None) is False
    assert not_empty("") is False
    assert not_empty("   \n\t  ") is False
    assert not_empty([]) is False
    assert not_empty({}) is False
    assert not_empty(set()) is False

    assert not_empty("value") is True
    assert not_empty(0) is True
    assert not_empty(False) is True
    assert not_empty(["a"]) is True
    assert not_empty({"k": "v"}) is True


def test_normalize_value() -> None:
    assert normalize_value(None) == ""
    assert normalize_value("  hello  ") == "hello"
    assert normalize_value(3.14159265) == round(3.14159265, 6)
    assert normalize_value(["b", " a ", "", "A"]) == "A, a, b"
    assert normalize_value({"b": 1, "a": 2}) == '{"a": 2, "b": 1}'
    # NFD vs NFC normalization
    nfd_str = "e\u0301"
    nfc_str = "\u00e9"
    assert normalize_value(nfd_str) == normalize_value(nfc_str)
