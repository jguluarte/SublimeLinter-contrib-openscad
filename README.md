# SublimeLinter-contrib-openscad

A [SublimeLinter](https://www.sublimelinter.com/) plugin that surfaces OpenSCAD's own evaluator warnings and errors as inline gutter marks in Sublime Text.

## What it does

It shells out to the `openscad` binary and reports the diagnostics OpenSCAD itself produces while evaluating your model:

- **Unknown variable** references
- **Overwritten variable** warnings (assigned more than once in the same scope)
- **Parse errors** and other hard failures

These show up as gutter marks and inline highlights, mapped to the line and column OpenSCAD reports.

The point is the warnings. OpenSCAD does **not** stop on a `WARNING` — it renders anyway, using whatever fallback value it picked. So a typo that triggers `WARNING: Ignoring unknown variable` still produces a model. It just produces the *wrong* model, silently. This plugin puts that warning in front of you in the editor, before you slice it and waste a print.

## Why it exists

No OpenSCAD language server reports these. The existing LSPs are tree-sitter / parse-only — they understand syntax, not evaluation. Unknown-variable and overwritten-variable diagnostics only exist once OpenSCAD actually evaluates the model, so the `openscad` binary is the only source of truth for them. This plugin treats it as that source.

## Requirements

- [SublimeLinter](https://packagecontrol.io/packages/SublimeLinter) (install via Package Control)
- OpenSCAD installed, with the `openscad` binary reachable

## Installation

1. Install **SublimeLinter** via Package Control if you have not already.
2. Install **SublimeLinter-contrib-openscad** via Package Control (once published).
3. Make sure `openscad` is on your `PATH`, or set the `executable` setting (see below) to its full path.

On **Windows**, point `executable` at `openscad.com` (the console build that writes to stdout/stderr), not the GUI `openscad.exe`.

## How it works

Two non-obvious tricks make this cheap and correct:

1. **CSG export to trigger evaluation.** Instead of doing a full render, the linter exports to CSG:

   ```
   openscad -o - --export-format csg ${file}
   ```

   CSG export forces OpenSCAD to fully evaluate the model — so the evaluator warnings fire — without paying for tessellation or STL generation. It comes back in roughly 25 ms on a typical file.

2. **`on_stderr = None` so stderr is parsed.** OpenSCAD writes its diagnostics to **stderr**, not stdout. By default SublimeLinter treats anything on stderr as a plugin failure. Setting `on_stderr = None` tells SublimeLinter to merge stderr into the linter output and run it through the regex like everything else.

## Settings

Example SublimeLinter user settings (`Preferences -> Package Settings -> SublimeLinter -> Settings`):

```json
{
    "linters": {
        "openscad": {
            "executable": "/path/to/openscad",
            "selector": "source.scad"
        }
    }
}
```

- `executable` — only needed if `openscad` is not on `PATH` (or to pin a specific build, e.g. the arm64 snapshot, or `openscad.com` on Windows).
- `selector` — defaults to `source.scad`; override if your `.scad` files use a different scope.
- `paths` — additional directories to search for the binary, per standard SublimeLinter behavior.
