from typing import Final, TypedDict

SUPPORTED_FORMATS: Final[tuple[str, ...]]

class CidianError(Exception): ...

class _Metadata(TypedDict):
    name: str | None
    category: str | None
    description: str | None
    extra: dict[str, str]

class _Dictionary(TypedDict):
    metadata: _Metadata
    entries: list[tuple[str, list[str], int | None]]
    format: str

def parse_file(path: str, format: str) -> _Dictionary: ...
def parse_bytes(data: bytes, format: str) -> _Dictionary: ...
