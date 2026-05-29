# Package Control Submission Checklist

Repo: `jguluarte/SublimeLinter-contrib-openscad`

## Automated review status

| Check | Result |
| -- | -- |
| `linter.py` at repo root with `Openscad(Linter)` class | PASS |
| No hardcoded absolute path (`/Applications` absent) | PASS |
| `cmd` uses CSG export (`openscad -o - --export-format csg ${file}`) | PASS |
| `on_stderr = None` retained | PASS |
| README.md present | PASS |
| LICENSE present | MISSING |
| messages.json present | MISSING |
| messages/install.txt present | MISSING |
| .python-version present | MISSING |
| .gitignore present | MISSING |
| messages.json references an existing file | N/A (messages.json absent) |

The linter logic itself is submission-ready. The supporting package
scaffolding is incomplete -- the files above must be added before
publishing.

## Remaining MANUAL steps

These steps require credentials/decisions and are NOT done automatically.

### 1. Create the GitHub repository

    gh repo create jguluarte/SublimeLinter-contrib-openscad \
        --public \
        --description "SublimeLinter plugin surfacing OpenSCAD evaluator warnings/errors"

The repository name MUST be `SublimeLinter-contrib-openscad`. Package
Control requires the `SublimeLinter-contrib-` prefix for third-party
SublimeLinter plugins.

### 2. Push main

From the package directory:

    git init                       # if this dir is not already its own repo
    git branch -M main
    git add linter.py README.md LICENSE messages.json \
        messages/install.txt .python-version .gitignore
    git commit -m "Initial release"
    git remote add origin git@github.com:jguluarte/SublimeLinter-contrib-openscad.git
    git push -u origin main

Note: this package currently lives inside the `dos2-board-game-insert`
working tree, so `git rev-parse` reports it as a repo. It needs to become
its own standalone repository before pushing. Stage files by name -- do
not use `git add -A`/`git add .`.

### 3. Tag a semver release

Package Control resolves versions from semver git tags.

    git tag v1.0.0
    git push origin v1.0.0

Optionally cut a GitHub Release from the tag:

    gh release create v1.0.0 --title "v1.0.0" \
        --notes "First public release."

### 4. Open a PR to the Package Control channel

Fork and add the repository entry to
`wbond/package_control_channel`, in `repository/s.json`
(the `s` file -- packages are bucketed alphabetically by first letter;
`SublimeLinter-contrib-openscad` starts with `s` after case-folding the
sort key used by that channel). Add the entry to the `"packages"` array,
keeping the list sorted, then open a PR against `wbond/package_control_channel`.

    gh repo fork wbond/package_control_channel --clone
    # edit repository/s.json, add the entry below
    git checkout -b add-openscad-linter
    git commit -m "Add SublimeLinter-contrib-openscad"
    git push
    gh pr create --repo wbond/package_control_channel \
        --title "Add SublimeLinter-contrib-openscad" \
        --body "Adds a SublimeLinter plugin that surfaces OpenSCAD evaluator warnings and errors."

#### Repository entry to paste

Minimal form (Package Control derives name, releases, and metadata from
the repo tags and README):

```json
{
    "name": "SublimeLinter-contrib-openscad",
    "details": "https://github.com/jguluarte/SublimeLinter-contrib-openscad",
    "releases": [
        {
            "sublime_text": ">=4000",
            "tags": true
        }
    ]
}
```

`"tags": true` tells Package Control to publish every semver git tag as a
release, so the `v1.0.0` tag from step 3 becomes the first published
version. `sublime_text` should match the SublimeLinter 4 baseline
(SublimeLinter requires ST 4); adjust if you intend to support older
builds.

### 5. Pass the channel CI

The channel PR runs an automated linter. It will flag a missing LICENSE
or malformed `releases`. Resolve any failures it reports, then wait for a
maintainer to merge.

## Scaffolding files still to author

Before step 2, add these to the package:

- **LICENSE** -- pick a license (MIT is conventional for SublimeLinter
  contribs); Package Control CI expects one.
- **messages.json** -- maps versions to message files, e.g.
  `{ "install": "messages/install.txt" }`. Every path it lists MUST exist.
- **messages/install.txt** -- shown on first install (point users at the
  `executable` setting / PATH requirement).
- **.python-version** -- SublimeLinter plugins target the ST 4 plugin
  host; set this to `3.8`.
- **.gitignore** -- ignore `*.pyc`, `__pycache__/`, editor cruft.
