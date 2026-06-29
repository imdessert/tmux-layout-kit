# tmux-layout-kit

Versioned tmux layouts. Each layout is a small YAML file that describes a
session and its windows, so a fresh checkout can rebuild the same workspace
without dragging panes around by hand.

## Why this exists

I kept losing my window arrangement every time I switched machines, so the
layout now lives in the repo next to the code it belongs to.

## Layout format

Each file under `layouts/` is small on purpose:

- `session` names the tmux session and must be unique.
- `windows` is a list; every entry needs `name` and `panes`.
- `command` is optional and gets typed into the window after it opens.
- `panes` defaults to 1, so a window with one pane needs no splitting.
- A missing or empty `session` makes the parser exit with status 1.

## Usage

```sh
git clone https://github.com/imdessert/tmux-layout-kit.git
cd tmux-layout-kit
bin/tmux-up --list
bin/tmux-up --dry-run dev
bin/tmux-up dev
```

`--dry-run` prints the tmux commands instead of running them, which helps
when you are still learning what `new-session` and `split-window` do.
Set `TMUX_UP_LAYOUTS` to point at a different layout directory.

## Caveats

- The script does not attach; run `tmux attach -t dev` yourself.
- An existing session is left alone and the script exits with status 4.
- A missing layout file exits with status 3 and prints the directory it
  searched, which is the usual fix when a layout name is mistyped.
- Layouts use a tiny YAML subset reader in `lib/yaml_lite.py`, so anchors,
  flow maps, and multi-line strings are not supported.
- Commands are typed into panes, not executed in a subshell, so quoting
  stays predictable.

## Tests

```sh
bash tests/run-tests.sh
```

The checks run without tmux installed: they cover syntax, the parser, and
the dry-run output.
