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

FIXTURES = Path(__file__).parent / "fixtures"


def test_supported_formats_are_stable() -> None:
    assert cidian_formats() == ("scel", "qcel", "qpyd", "bdict", "bcd")


@pytest.mark.parametrize(
    ("filename", "dictionary_format", "entry_count"),
    [
        ("xiangqi.scel", "scel", 1772),
        ("computer.qcel", "qcel", 9646),
        ("sample.qpyd", "qpyd", 2357),
        ("game.bdict", "bdict", 6246),
        ("slang.bdict", "bcd", 5977),
    ],
    ids=("scel", "qcel", "qpyd", "bdict", "bcd"),
)
def test_real_dictionaries_can_be_read_from_path_and_bytes(
    filename: str,
    dictionary_format: str,
    entry_count: int,
) -> None:
    source = FIXTURES / filename

    from_path = read_cidian(source, format=dictionary_format)
    from_bytes = load_cidian(source.read_bytes(), format=dictionary_format)

    assert from_bytes == from_path
    assert from_path.format == dictionary_format
    assert len(from_path) == entry_count


def test_real_scel_dictionary_can_be_read_from_path_and_bytes() -> None:
    source = FIXTURES / "xiangqi.scel"

    from_path = read_cidian(source)
    from_bytes = load_cidian(source.read_bytes(), format="scel")

    assert from_bytes == from_path
    assert from_path.format == "scel"
    assert from_path.metadata == Metadata(
        name="象棋【官方推荐】",
        category="象棋",
        description="官方推荐，词库来源于网友上传！",
        extra={"example": "羊角士 车八平二 弃子入局 兵四 鸳鸯炮 车三进四 "},
    )
    assert len(from_path) == 1772
    assert from_path.entries[0] == Entry("暗根子", ("an", "gen", "zi"), 672)
    assert from_path.entries[-1] == Entry("左中炮", ("zuo", "zhong", "pao"), 1679)


def test_dictionaries_are_hashable() -> None:
    source = FIXTURES / "xiangqi.scel"

    from_path = read_cidian(source)
    from_bytes = load_cidian(source.read_bytes(), format="scel")

    assert hash(from_path) == hash(from_bytes)
    assert len({from_path, from_bytes}) == 1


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


def test_read_cidian_raises_os_errors_for_missing_files(tmp_path: Path) -> None:
    source = tmp_path / "missing.scel"

    with pytest.raises(FileNotFoundError) as error:
        read_cidian(source)

    assert error.value.filename == str(source)


def test_load_cidian_normalizes_an_explicit_format() -> None:
    with pytest.raises(CidianError, match="SCEL"):
        load_cidian(b"", format=".SCEL")


def test_load_cidian_accepts_bytes_like_buffers() -> None:
    data = (FIXTURES / "computer.qcel").read_bytes()
    expected = load_cidian(data, format="qcel")

    assert load_cidian(bytearray(data), format="qcel") == expected
    assert load_cidian(memoryview(data), format="qcel") == expected


def test_load_cidian_rejects_non_buffer_data() -> None:
    with pytest.raises(TypeError, match="bytes, bytearray, or memoryview"):
        load_cidian("data", format="qcel")  # ty: ignore[invalid-argument-type]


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
    assert destination.read_bytes() == "词典\n输入法\n".encode()

    destination.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError, match="overwrite=True"):
        write_words(dictionary, destination)
    assert destination.read_text(encoding="utf-8") == "keep"

    write_words(dictionary, destination, overwrite=True)
    assert destination.read_bytes() == "词典\n输入法\n".encode()
