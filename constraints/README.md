# Per-Python-version constraints

These files are generated from `pyproject.toml` and pin the dependency set that
is tested for each supported Python minor version (3.10 through 3.14). They
include every optional extra (`stanza`, `transformers`, and `pyarrow`), so the
same file can be used with `elfen`, `elfen[all]`, or any individual extra.

## Usage

Download the file for your Python version and pass it to pip with `-c`:

```bash
curl -O https://raw.githubusercontent.com/mmmaurer/elfen/main/constraints/py311.txt
python -m pip install "elfen[all]" -c py311.txt
```

Replace `py311.txt` with the file matching your Python version:

| Python | File |
| --- | --- |
| 3.10 | `py310.txt` |
| 3.11 | `py311.txt` |
| 3.12 | `py312.txt` |
| 3.13 | `py313.txt` |
| 3.14 | `py314.txt` |

The files contain exact transitive versions, so they are designed for
reproducible environments and CI. If you need to coexist with other packages
that pin different versions, prefer installing the appropriate extras without
a constraint file and let the resolver choose compatible versions.

## Regenerating

Do not edit these files by hand. Regenerate them from the repository root:

```bash
bash scripts/update_constraints.sh
```

CI regenerates the files and fails if the checked-in versions differ.
