from pathlib import Path

import pytest

from cidian import (
    CidianError,
    Dictionary,
    Entry,
    Metadata,
    cidian_formats,
    load_cidian,
    read_cidian,
    write_words,
)


def test_supported_formats_are_stable() -> None:
    assert cidian_formats() == ("scel", "qcel", "qpyd", "bdict", "bcd")


def test_read_cidian_normalizes_an_explicit_format(tmp_path: Path) -> None:
    source = tmp_path / "dictionary.bin"
    source.write_bytes(b"")

    with pytest.raises(CidianError, match="SCEL"):
        read_cidian(source, format=".SCEL")


def test_read_cidian_rejects_an_unknown_extension(tmp_path: Path) -> None:
    source = tmp_path / "dictionary.unknown"
    source.write_bytes(b"")

    with pytest.raises(ValueError, match="unsupported dictionary format"):
        read_cidian(source)


def test_load_cidian_normalizes_an_explicit_format() -> None:
    with pytest.raises(CidianError, match="SCEL"):
        load_cidian(b"", format=".SCEL")


def test_load_cidian_rejects_an_unknown_format() -> None:
    with pytest.raises(ValueError, match="unsupported dictionary format"):
        load_cidian(b"", format="unknown")


def test_write_words_preserves_order_and_refuses_overwrite(tmp_path: Path) -> None:
    dictionary = Dictionary(
        metadata=Metadata(None, None, None, {}),
        entries=(
            Entry("词典", ("ci", "dian"), 10),
            Entry("输入法", ("shu", "ru", "fa"), None),
        ),
        format="scel",
    )
    destination = tmp_path / "words.txt"

    assert write_words(dictionary, destination) == destination
    assert destination.read_text(encoding="utf-8") == "词典\n输入法\n"

    with pytest.raises(FileExistsError):
        write_words(dictionary, destination)

    write_words(dictionary, destination, overwrite=True)
