"""SublimeLinter plugin for OpenSCAD.

Tree-sitter based LSPs for OpenSCAD only parse the source; they cannot run
the evaluator, so they miss real problems like a variable being overwritten
(OpenSCAD assigns the last value in scope and warns at evaluation time).
To surface those warnings we shell out to the `openscad` binary itself.

Rendering geometry is expensive, so instead of a full render we ask OpenSCAD
to export the design as CSG (`--export-format csg`). CSG export still
evaluates the whole script -- triggering the same WARNING/ERROR diagnostics --
but skips the heavy mesh generation, making it cheap enough to run on save.
"""

from SublimeLinter.lint import Linter


class Openscad(Linter):
    # `openscad -o - --export-format csg ${file}` evaluates the script and
    # writes CSG to stdout (discarded). The evaluation pass is what emits the
    # WARNING/ERROR lines we care about. Begin the command with the bare
    # binary name so SublimeLinter resolves it via PATH plus the user's
    # `executable` / `paths` linter settings -- no absolute path baked in.
    #
    # Not on PATH? Set the `executable` linter setting to the binary's
    # location. On Windows point it at `openscad.com` (the console build)
    # rather than the GUI `openscad.exe`, so output is captured.
    cmd = 'openscad -o - --export-format csg ${file}'

    # OpenSCAD writes diagnostics to STDERR. By default SublimeLinter parses
    # STDOUT and treats any STDERR content as the linter itself failing.
    # Setting on_stderr to None disables that special handling, so stderr is
    # merged into the output the regex sees and warnings actually reach us.
    on_stderr = None

    # SublimeLinter compiles this pattern with re_flags = 0 (no flags) -- it
    # is NOT re.VERBOSE, so the literal spaces below are matched literally.
    # The \s+ usages are just defensive against minor spacing variations in
    # OpenSCAD's output across versions.
    #
    # Matches lines such as:
    #   WARNING: Ignoring unknown variable 'x' in file foo.scad, line 12
    #   ERROR: Parser error in file foo.scad, line 12
    regex = (
        r'^(?:(?P<error>ERROR)|(?P<warning>WARNING)):\s+'
        r'(?P<message>.+?)'
        r'(?:\s+in file .+?,\s+line\s+(?P<line>\d+)'
        r'(?:,\s+column\s+(?P<col>\d+))?)?'
        r'\s*$'
    )

    multiline = False
    defaults = {'selector': 'source.scad'}
