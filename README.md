# rere

[简体中文](README.zh-CN.md)

**rere** is a command-line batch file renamer written in Python. Choose one or more renaming modes, preview the proposed changes, and apply them when ready.

## Requirements

- Python 3
- The `filetype` package is only needed for the `:repairext` mode.

Install the optional dependency with:

```sh
python -m pip install -r requirements.txt
```

## Usage

Run commands from the directory containing `rere.py`:

```sh
python rere.py [global options] :mode [mode options] [more modes...]
```

For example, preview adding a prefix to files in a directory:

```sh
python rere.py -p "test" :prefix -pre "holiday_"
```

The default is a **dry run**: the proposed names are shown, but files are not changed. To apply the changes, put `-d n` before the first mode:

```sh
python rere.py -p "test" -d n :prefix -pre "holiday_"
```

The program asks for the exact confirmation `YES` before processing directories recursively and before applying changes. Any other response cancels that step.

### Global options

Global options must appear **before the first mode**.

| Option | Default | Description |
| --- | --- | --- |
| `-p` | — | Paths to process. Repeat it or provide multiple paths after it. Nonexistent paths are ignored. |
| `-r` | `all` | Directory handling: `all` recursively processes files; `n` processes the directory itself without its contents; `once` processes immediate children. |
| `-d` | `y` | `y` previews without changing files; `n` applies changes. |
| `-i` | — | Regular expression for paths to ignore. |
| `-s` | `asc` | Sort order: `asc` or `desc`. |
| `-m` | `n` | `y` merges paths from different directories into one group; `n` keeps them grouped by directory. This affects modes that number or align names. |

> **Note:** `-r once` currently has a path-resolution issue. Use `-r all` or pass individual files instead.

### Available modes

Modes run from left to right. A mode's options belong to that mode; put global options before the first mode.

| Mode | Description |
| --- | --- |
| `:help` | Show global options, modes, and their current option descriptions. |
| `:title` | Convert the basename to title case. |
| `:digital` | Insert an automatically incrementing number in the basename. |
| `:prefix` | Add a prefix to the basename (`-pre`). |
| `:suffix` | Add a suffix to the basename (`-suf`). |
| `:replace` | Replace text in the basename using a regular expression (`-old`, `-new`). |
| `:align` | Pad basenames to align their lengths. |
| `:md5` | Insert the file's MD5 hash into the basename. |
| `:repairext` | Detect and repair the extension from file contents. Requires `filetype`. |
| `:tag` | Add tags to basenames. |
| `:untag` | Remove tags from basenames. |
| `:check` | Check whether planned paths can be renamed and report possible errors. |

Most modes operate on the basename and leave the extension unchanged by default; use `python rere.py :help` for the exact options and defaults of each mode.

### Chaining modes

You can apply multiple transformations in one run:

```sh
python rere.py -p "test" :prefix -pre "holiday_" :suffix -suf "_edited"
```

Each mode receives the names produced by the previous mode. Path discovery happens once, before the modes run.

### Build a standalone executable

Install Nuitka and the optional runtime dependency, then build from the directory containing `rere.py`:

```sh
python -m pip install nuitka
python -m pip install -r requirements.txt
python -m nuitka --onefile --output-filename=rere.exe rere.py
```

## Safety notes

- Preview changes first. A dry run does not perform filesystem operations, so it cannot guarantee that an actual rename will succeed.
- The program does not automatically detect every destination-name collision. Use `:check` to check planned paths before applying changes.
- When using `:repairext`, the mode also has its own `-d` option for a fallback extension. Its position matters: global options go before the mode; mode options go after it.
