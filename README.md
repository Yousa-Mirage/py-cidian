# cidian

Python bindings for [`cidian-rs`](https://github.com/Yousa-Mirage/cidian-rs),
which parses Chinese input-method dictionaries into a small common data model.
Supported formats are Sogou SCEL, QQ Pinyin QCEL/QPYD, and Baidu BDICT/BCD.

```python
from cidian import read_cidian, write_words

dictionary = read_cidian("computer.qcel")
print(dictionary.metadata.name)
print(dictionary.entries[0])

write_words(dictionary, "words.txt")
```

The parser preserves source order and does not normalize, sort, or deduplicate
entries. Pass `format="qcel"` when a path has no useful file extension.

## Development

Install [uv](https://docs.astral.sh/uv/), Rust, and `just`, then run:

```sh
just sync
just test
just ci
```

The Python package is built with maturin and its native extension uses PyO3.

## License

MIT
