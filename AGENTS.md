# AGENTS.md

`rere` is a CLI batch file renamer: a flat Python 3 script set with no package, no automated tests, and no lint/typecheck config. `rere.py` is the entrypoint; `mode.py`/`option.py` hold the base classes, and each `mode_*.py` is one renaming mode. The live option reference is `python rere.py :help` — trust it over prose.

## Run and verify

- Run from the repo root: `python rere.py [global options] :mode [mode options] [more modes...]`
- Install the only runtime dependency (used by `:repairext`): `python -m pip install -r requirements.txt`
- Build the standalone exe with the commands in `nuitka_command.txt` (`python -m nuitka --onefile --output-filename=rere.exe rere.py`). Build output (`rere.build/`, `rere.dist/`, `rere.onefile-build/`, `rere.exe`) is gitignored.
- There is no test suite. Verify changes with a dry run, then a real run against a scratch directory (`test/` is gitignored for this purpose); prefer absolute paths.

## CLI parsing rules that bite

- Global options (`-p -r -d -m -i -s`) must appear **before** the first `:mode`. Everything after a mode belongs to that mode; unsupported mode options are silently reported as `IGNORED ARGS`. For example, `-d n` placed after `:title` is ignored and the run stays a dry run.
- Dry run is the **default** (`-d` defaults to `y`). To actually rename, pass `-d n` before the mode.
- Every token starting with `-` is parsed as an option name, so negative option values cannot be passed (`-sn -5` parses `-5` as an option).
- Repeatable options accumulate values (`-p`, `-t`); for most others the last value wins.
- Both interactive prompts require the exact uppercase `YES`: the recursive-directory warning and the apply confirmation. Pipe it for non-interactive runs, otherwise `input()` raises `EOFError`.
- `-r n` renames the directory itself; `-r all` (default) expands a directory to its files only; `-r once` is currently buggy (it resolves children against the parent directory) — use `-r all` or pass files explicitly.
- `:repairext` defines its own `-d` (fallback extension), separate from the global `-d` (dry run); placement decides which is meant.
- Multiple modes chain left to right; path discovery happens once before all modes run.
- There is no collision detection. Modes may produce duplicate destinations, and `os.rename` runs only at the end, so dry runs cannot reveal collisions or rename failures.

## Mode contract (when adding or changing one)

- A mode is a `mode` subclass in `mode_<name>.py`. Its constructor calls `super().__init__(':name', description, option_container([...]))`; the work goes in `run_mode_internal(src_paths, processed_paths, args)`.
- Register new modes manually in `rere.py`: import the class and add an instance to `modes = mode_container([...])`. `:help` is generated from that container and each option's description, so keep descriptions accurate.
- Inputs and outputs are `list[list[str]]` path groups (one group per directory unless `-m y` merges them). Return the same shape or the final `zip` in `rere()` misaligns renames.
- Use `src_paths` when reading file contents (`:md5`, `:repairext`) and `processed_paths` for current names: earlier modes may have changed names, and destination paths may not exist yet.
- Follow the local `option_value(name, default)` helper pattern (last supplied value, else the declared default). Do not print mode banners yourself; `run_mode` wraps `run_mode_internal` with them.

## Repo hygiene

- Edit tracked sources (`rere.py`, `mode_*.py`, `option.py`), never the local Emacs backups (`*~`, `#modeimpl.py#`); they are gitignored and stale.
- `.vscode/`, `.VSCodeCounter/`, `test/`, and build artifacts are gitignored; do not add them.
- Commit messages are short and lowercase, typically `add ...`, `update ...`, or `bugfix: ...`.
- `rere.py` calls `rere()` at import time (no `__main__` guard), so do not import it from scripts; invoke it as a subprocess.
