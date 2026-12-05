"""Read Chinese input-method dictionaries through :mod:`cidian-rs`."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from itertools import starmap
from os import PathLike
from pathlib import Path
from typing import TYPE_CHECKING

from ._core import SUPPORTED_FORMATS, CidianError, parse_bytes

if TYPE_CHECKING:
    from ._core import _Dictionary


@dataclass(frozen=True, slots=True)
class Metadata:
    """Metadata supplied by a source dictionary."""

    name: str | None
    category: str | None
    description: str | None
    extra: Mapping[str, str] = field(hash=False)


@dataclass(frozen=True, slots=True)
class Entry:
    """A dictionary entry in its original source order."""

    word: str
    code: tuple[str, ...]
    weight: int | None


@dataclass(frozen=True, slots=True)
class Dictionary:
    """A parsed dictionary with a common data model."""

    metadata: Metadata
    entries: tuple[Entry, ...]
    format: str

    def __iter__(self) -> Iterator[Entry]:
        return iter(self.entries)

    def __len__(self) -> int:
        return len(self.entries)


def cidian_formats() -> tuple[str, ...]:
    """Return the dictionary format identifiers accepted by :func:`read_cidian`."""

    return SUPPORTED_FORMATS


def read_cidian(path: str | PathLike[str], *, format: str | None = None) -> Dictionary:
    """Parse a supported Chinese input-method dictionary.

    The source order is preserved. Entries are not normalized, sorted, or
    deduplicated.
    """

    source = Path(path).expanduser()
    selected_format = _normalize_format(format, source)
    return _dictionary_from_raw(parse_bytes(source.read_bytes(), selected_format))


def load_cidian(data: bytes | bytearray | memoryview, *, format: str) -> Dictionary:
    """Parse a supported dictionary directly from bytes, a bytearray, or a memoryview.

    The source order is preserved. Entries are not normalized, sorted, or
    deduplicated.
    """

    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data must be bytes, bytearray, or memoryview")

    selected_format = _normalize_format_name(format)
    # Copy mutable buffers so they cannot change while the GIL is released.
    return _dictionary_from_raw(parse_bytes(bytes(data), selected_format))


def _dictionary_from_raw(raw: _Dictionary) -> Dictionary:
    raw_metadata = raw["metadata"]

    return Dictionary(
        metadata=Metadata(
            name=raw_metadata["name"],
            category=raw_metadata["category"],
            description=raw_metadata["description"],
            extra=dict(raw_metadata["extra"]),
        ),
        entries=tuple(starmap(Entry, raw["entries"])),
        format=raw["format"],
    )


def write_words(
    dictionary: Dictionary,
    path: str | PathLike[str],
    *,
    overwrite: bool = False,
) -> Path:
    """Write one entry word per UTF-8 line, preserving source order."""

    if not isinstance(dictionary, Dictionary):
        raise TypeError("dictionary must be a cidian.Dictionary")

    destination = Path(path).expanduser()

    try:
        with destination.open("w" if overwrite else "x", encoding="utf-8", newline="\n") as file:
            file.writelines(f"{entry.word}\n" for entry in dictionary.entries)
    except FileExistsError:
        raise FileExistsError(
            f"{destination} already exists; pass overwrite=True to replace it"
        ) from None
    return destination


def _normalize_format(format: str | None, path: Path) -> str:
    if format is None:
        selected = path.suffix.removeprefix(".").lower()
        if not selected:
            raise ValueError("cannot infer dictionary format from a path without a suffix")
        return _normalize_format_name(selected)

    return _normalize_format_name(format)


def _normalize_format_name(format: str) -> str:
    if not isinstance(format, str):
        raise TypeError("format must be a string or None")

    selected = format.removeprefix(".").lower()

    if selected not in SUPPORTED_FORMATS:
        supported = ", ".join(SUPPORTED_FORMATS)
        raise ValueError(f"unsupported dictionary format {selected!r}; expected {supported}")
    return selected


__all__ = [
    "SUPPORTED_FORMATS",
    "CidianError",
    "Dictionary",
    "Entry",
    "Metadata",
    "cidian_formats",
    "load_cidian",
    "read_cidian",
    "write_words",
]
