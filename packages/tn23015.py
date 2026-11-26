"""The TN23015 runtime, for notebooks: everything an exercise calls that is not numpy.

GENERATED -- do not edit. `scripts/checker.py` is the source, and `scripts/sync_checker.py`
writes this file and the eleven chapter headers from it. Editing here is lost on the next sync,
and `sync_checker.py --check` fails until it is.

Drop this file next to the notebooks and `import tn23015`; `answers/*.json` are found beside it,
or anywhere above it, which covers both the JupyterLite bundle and a checkout of the repository.
"""

import numpy as np

# Which of the three is asked *first* matters. "Is marimo importable" is not the same question as
# "am I running inside marimo": a student with marimo installed in their JupyterLab environment
# took the marimo branch and every verdict came back as a `<marimo-callout-output>` element that
# only that runtime can draw -- an empty box in a notebook. An *active IPython shell* is the
# unambiguous signal, and a marimo island never has one, so this order leaves the site untouched.
mo = _Markdown = _display = None
try:
    from IPython import get_ipython
    _shell = get_ipython()              # None unless a kernel is actually running
except ImportError:                     # pragma: no cover - no IPython at all
    _shell = None

if _shell is not None:                  # pragma: no cover - exercised in notebooks
    from IPython.display import Markdown as _Markdown, display as _display
else:
    try:
        import marimo as mo
    except ImportError:                 # pragma: no cover - exercised from scripts
        pass

# A callout has no IPython equivalent, so it becomes a blockquote. The body already opens with
# its own heading ("**Correct.**"), so nothing is added here -- an earlier version prefixed the
# kind and every verdict came out saying it twice.


def _md(text):
    if mo is not None:
        return mo.md(text)
    if _Markdown is not None:
        return _Markdown(text)
    return text


def _callout(body, kind):
    if mo is not None:
        return mo.callout(body, kind=kind)
    text = body.data if hasattr(body, "data") else str(body)
    return _md("\n".join("> " + ln if ln else ">" for ln in text.split("\n")))


def _stack(items):
    if mo is not None:
        return mo.vstack(items)
    if _display is not None:
        for item in items:
            _display(item)
        return None
    return items


def _fold(label, body):
    if mo is not None:
        return mo.accordion({label: body})
    return body                          # notebooks show it all; there is nothing to fold into


def _figure(item):
    """A plot as a Jupyter notebook should draw it: once, and as a picture.

    Jupyter's inline backend draws every figure still open when a cell ends. So a figure that was
    also the cell's result came out twice, and an axes came out as a `<Axes: ...>` line above the
    one picture. Here an axes (or a legend, or any other part of a plot) becomes its figure, and
    the figure is closed: that takes it off the backend's list, and it can still be displayed.
    marimo draws only what a cell returns, so there it passes through untouched.
    """
    import sys
    artist = sys.modules.get("matplotlib.artist")
    if mo is not None or _display is None or artist is None or not isinstance(item, artist.Artist):
        return item
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    figure = item
    while figure is not None and not isinstance(figure, Figure):
        figure = figure.figure               # axes -> (subfigure ->) figure
    if figure is None:                       # not on a figure: nothing to draw
        return item
    plt.close(figure)
    return figure


def md(text):
    """Markdown, for the few cells that write a line of prose next to their output."""
    return _md(text)


def row(*items):
    if mo is not None:
        return mo.hstack(list(items))
    return _stack(list(items))


class _Fixed:
    """What a slider degrades to where nothing re-runs when you drag it.

    marimo's reactivity is the whole point of `mo.ui.slider`: move it and every cell that reads
    `.value` recomputes. A Jupyter notebook has no such thing, and wiring up `ipywidgets.interact`
    would mean restructuring the exercise around a callback -- for a control that is a convenience,
    not the thing being taught. So outside marimo it becomes a number with a note saying to edit
    it, which is what the reader would otherwise have had to do anyway.
    """

    def __init__(self, value, label):
        self.value, self.label = value, label

    def __repr__(self):
        return f"{self.label or 'value'} = {self.value}"

    def _repr_markdown_(self):
        return (f"*`{self.label or 'value'}` is **{self.value}**. Change it in the cell above "
                f"and re-run to see another.*")


def slider(start, stop, step=1, value=None, label="", show_value=False):
    """A slider under marimo, a fixed number anywhere else."""
    if mo is not None:
        return mo.ui.slider(start, stop, step=step, value=value, label=label,
                            show_value=show_value)
    return _Fixed(start if value is None else value, label)


def reference_answer(key):
    """Return (expected, comparator) for a stored answer, handling downsampled entries."""
    raw = ANSWERS[key]
    if isinstance(raw, dict) and raw.get("__downsampled__"):
        stride = raw["stride"]
        shape = tuple(raw["shape"])
        vals = raw["values"]
        sol = to_array(vals)
        return sol, shape, stride
    sol = to_array(raw)
    return sol, sol.shape, 1


def to_array(v):
    if isinstance(v, dict) and "real" in v:
        return np.array(v["real"]) + 1j * np.array(v["imag"])
    return np.array(v)


def diff_report(sol, ans, atol):
    lines, n = [], 0
    sol, ans = np.atleast_1d(sol), np.atleast_1d(ans)
    for idx in np.ndindex(sol.shape):
        if not np.isclose(sol[idx], ans[idx], atol=atol):
            lines.append(f"  {idx}  expected {sol[idx]:.6g}   yours {ans[idx]:.6g}")
            n += 1
            if n >= 10:
                lines.append("  ... (only the first 10 shown)")
                break
    return "\n".join(lines)


def describe(value):
    """One-line description of a value the student has produced."""
    arr = np.asarray(value)
    if arr.dtype == object:
        return "set"
    if arr.ndim == 0:
        return f"= {arr.item():.6g}" if np.issubdtype(arr.dtype, np.number) else "set"
    return f"shape {arr.shape}"


# There is no filesystem in the browser, so the two data files the book uses are fetched over
# the network. They are served from this repository's own `data/` directory rather than from the
# original book's, so the port depends on nothing outside itself -- which is why the repository
# is public: raw.githubusercontent.com does not serve a private repo without a token.
DATA_URL = (
    "https://raw.githubusercontent.com/curiousbeams/"
    "lecture-tn23015-computational-science/main/data/"
)


def local_asset(kind, name):
    """`answers/x.json` or `data/x.dat` as a real file, if this environment has one.

    The repository has both; so does the JupyterLite bundle, which ships them beside the
    notebooks. Walking up from the module *and* from the working directory covers being imported
    from `packages/`, from beside the notebooks, and from a notebook opened several levels down.
    """
    from pathlib import Path

    here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    for base in (here, *here.parents, Path.cwd(), *Path.cwd().parents):
        path = base / kind / name
        if path.is_file():
            return path
    return None


def asset_urls(kind, name):
    """The URLs to try when there is no local file, best first.

    A WASM export has no filesystem, but everything under `public/` is served beside the notebook
    and `mo.notebook_location()` is the URL it came from -- `public/` being marimo's own
    convention for bundled files. The marimo pages on the website are WASM too and have no bundle,
    so they fall through to the repository over HTTPS -- which is why it has to stay public.
    """
    urls = []
    if mo is not None and hasattr(mo, "notebook_location"):
        here = mo.notebook_location()
        if here is not None and str(here).startswith(("http://", "https://")):
            urls.append(f"{here}/public/{kind}/{name}")
    if kind == "data":
        urls.append(DATA_URL + name)
    return urls


def fetch(url):
    """A file-like object for a URL, under Pyodide or anywhere else."""
    try:
        from pyodide.http import open_url  # only exists under Pyodide
    except ImportError:
        from urllib.request import urlopen
        return urlopen(url)
    return open_url(url)


def load_data(name, **kwargs):
    """np.loadtxt for one of the book's data files, wherever this is running."""
    local = local_asset("data", name)
    if local is not None:
        return np.loadtxt(local, **kwargs)
    last = None
    for url in asset_urls("data", name):
        try:
            return np.loadtxt(fetch(url), **kwargs)
        except Exception as exc:      # noqa: BLE001 - try the next candidate, report the last
            last = exc
    raise FileNotFoundError(f"{name} is not beside this notebook and could not be fetched: {last}")


PRINTED = []


def print(*args, **kwargs):
    """`print` that shows up in the cell, not the browser console.

    marimo's islands do not surface stdout: a top-level `print` in a student's cell went to the
    developer console, where no student will look. Rather than teach a different function, the
    builtin is shadowed to buffer its output; `preview()` and `show()` drain the buffer and
    render it with whatever else the cell displays.
    """
    import builtins
    import io

    kwargs.pop("file", None)
    buffer = io.StringIO()
    builtins.print(*args, file=buffer, **kwargs)
    PRINTED.append(buffer.getvalue())


def drain_printed():
    """Everything the cell printed, with carriage returns applied as a terminal would.

    `print("N_iter %d\r" % n, end="")` is a progress line: in a terminal each update overwrites
    the last, and the reader sees one line counting up. Concatenated into a buffer instead, PDE1's
    relaxation solution produced 65 KB of text in three newlines and 1909 carriage returns -- one
    unreadable line, and the single worst piece of output in the book. Keeping only what follows
    the last `\r` of each line is what the author wrote the `\r` to mean.
    """
    text = "".join(PRINTED)
    PRINTED.clear()
    return "\n".join(last_write(line) for line in text.split("\n"))


def last_write(line):
    # The final segment is usually empty -- the progress line ends with a carriage return and the
    # summary that follows begins with a newline -- so it is the last *non-empty* write that the
    # reader would have been left looking at.
    written = [seg for seg in line.split("\r") if seg]
    return written[-1] if written else ""


# Long output is folded away rather than dumped: a solution that prints a row per iteration
# should not push the next exercise off the screen.
PRINT_HEAD, PRINT_TAIL = 12, 4


def format_printed(text):
    text = text.rstrip()
    lines = text.split("\n")
    if len(lines) <= PRINT_HEAD + PRINT_TAIL + 1:
        return _md(f"```text\n{text}\n```")
    hidden = len(lines) - PRINT_HEAD - PRINT_TAIL
    shown = [*lines[:PRINT_HEAD], f"... {hidden} more lines ...", *lines[-PRINT_TAIL:]]
    return _stack([
        _md("```text\n" + "\n".join(shown) + "\n```"),
        _fold(f"Show all {len(lines)} lines", _md(f"```text\n{text}\n```")),
    ])


def unwritten_stub(_x):
    return None


def written(fn):
    """True once a placeholder function has been given a real body.

    Some exercises ask for a function rather than a value: the stub is `def f(x): return None`,
    so `f(x)` gives None and whatever is built from it -- a plot, an index, a mean -- fails.
    There is no variable to test here, because the blank *is* the return value and that only
    exists once the function is called. So the body is what gets tested, by comparing its
    bytecode against the placeholder above. Parameter names and count do not affect it; any
    real body does.
    """
    code = getattr(fn, "__code__", None)
    return code is None or code.co_code != unwritten_stub.__code__.co_code


def given(*values):
    """True once every blank a cell is waiting on has been filled in.

    This is the whole condition of the guard that fronts an unfinished exercise. Spelled out it
    was a wall -- `if a is not None and b is not None and c is not None and ...`, five deep and
    wrapped over six lines, burying the one thing the reader needs to see.

    A function argument is tested with `written`, so an exercise that asks for a function and one
    that asks for a value read the same way at the call site. Everything else goes through
    `is_unanswered`, the same test the checker uses -- "not None" is not enough, because an
    answer built from an unfilled blank is `np.copy(None)`, a 0-d object array that is perfectly
    not-None and would open a guard downstream of it.

    (A context manager would be the natural shape for "skip this block", but Python has no way to
    skip a `with` body without frame-tracing tricks, and those would be fragile inside marimo's
    own instrumented runtime. An `if` with a well-named condition costs one line and no magic.)
    """
    return all(written(v) if callable(v) else not is_unanswered(v) for v in values)


def show(*objects, **blanks):
    """The last line of every cell -- stub or solution, figure, print or UI element.

    One entry point rather than three (`preview`, `printed`, `show`), because a reader should not
    have to work out which applies. It renders, in order:

    * anything the cell printed (see `print` above);
    * any figure, axes or UI element passed positionally;
    * a summary of the values the cell defined, when there is nothing else to show.

    A marimo island with no output has no play button -- and with no play button the cell can
    never be run, so a cell that displays nothing is inert. That is why this is never optional.

    `blanks` are passed by keyword so the prompt can name them. While any is still None the cell
    is unfinished, and says which name it is waiting for -- it may well belong to an earlier
    exercise, in which case there is nothing to fill in *here* and a generic "fill this in"
    would send the reader looking in the wrong place. Anything already printed is shown
    regardless, since printing intermediate values is how a student works towards an answer.
    """
    displays = list(objects)
    missing = [k for k, v in blanks.items() if not given(v)]

    text = drain_printed()
    blocks = []
    if text.strip():
        blocks.append(format_printed(text))
    blocks.extend(_figure(d) for d in displays if d is not None)

    if missing:
        names = ", ".join(f"`{m}`" for m in missing)
        blocks.append(_md(f"*Waiting for {names}.*"))
    elif not blocks and blanks:
        blocks.append(
            _md(" · ".join(f"`{k}` {describe(v)}" for k, v in blanks.items()))
        )
    if not blocks:
        # Never None. A cell whose output is None has no play button, so it cannot be run --
        # not now, and not after the reader fills it in either.
        blocks.append(_md("*Nothing to display yet.*"))
    return blocks[0] if len(blocks) == 1 else _stack(blocks)


def is_unanswered(value):
    """True while an answer is still built out of unfilled placeholders.

    Identity alone is not enough: `answer_3_02_1 = (yd_forward, error_forward)` is a *tuple* of
    sentinels, and `answer_7_06_1 = np.copy(y)` on an unfilled `y` is a 0-d object array. Both
    have to read as unanswered, or the checker marks work wrong before it has been attempted.

    With `None` as the sentinel this is decidable. Under the old 2x2-NaN one it was not: the test
    had to be "entirely NaN", which cannot tell a sentinel from a real result that legitimately
    came out all-NaN.

    An object array only counts when it holds a `None`: a `solve_ivp` result is a dict, which
    numpy also wraps as a 0-d object array, and treating that as blank kept every guard on a
    `sol` closed for good.
    """
    if value is None:
        return True
    if isinstance(value, (tuple, list)):
        return any(is_unanswered(v) for v in value)
    arr = np.asarray(value)
    return arr.dtype == object and any(v is None for v in arr.flat)


def check_answers(*values, key, start=1, when=True, first=None, **named):
    """Compare the student's answers against the stored reference values.

    Answers are handed over under the names the student gave them:

        check_answers(x=x, y=y, y_prime=y_prime, key="answer_3_01")

    so a wrong answer can be reported as `y_prime` rather than as `answer_3_01_3` -- a name that,
    since the `answer_*` variables were folded into this call, exists nowhere in the exercise.
    `key` plus the position in the call still selects the stored value to compare against, and
    `start` is the index of the first one, for the few exercises that were split in two and whose
    second half owns `..._4` onwards rather than `..._1`.

    `when` gates the check. Some exercises hand out a pre-allocated `np.empty(N)` for the student
    to fill: perfectly not-None, and so graded as wrong before a line has been written. Those pass
    the condition that says the work has started -- `when=given(dVdt)`, `when=not unfinished` --
    and stay amber until it does.

    `first` grades only the first `first` rows (time steps). FTCS on the wave equation is
    unstable: after about half a second its output is round-off amplified exponentially, which
    no two implementations, or computers, reproduce. Even the reference solution fails a
    comparison of the full array, so only the part before the blow-up is graded.

    Returns an mo.callout so the result renders in the cell, green/red/amber, in the style of
    mograder's student-facing check().
    """
    entries = [(None, v) for v in values] + list(named.items())
    if not when or all(is_unanswered(v) for _, v in entries):
        return _callout(_md("Waiting for your code: replace the `None` placeholders above."),
            "warn")
    report, ok, blank = [], True, False
    for i, (label, value) in enumerate(entries, start=start):
        name = f"{key}_{i}"
        label = label or name
        if is_unanswered(value):
            blank = True
            report.append(f"`{label}` has not been filled in yet.")
            continue
        if name not in ANSWERS:
            report.append(f"`{label}` has no stored answer, skipping.")
            continue
        sol, shape, stride = reference_answer(name)
        ans = np.asarray(value)
        if ans.shape != shape:
            ok = False
            report.append(f"`{label}` has the wrong shape: expected `{shape}`, got `{ans.shape}`.")
            continue
        if stride > 1:
            ans = ans[tuple(slice(None, None, stride) for _ in range(ans.ndim))]
        if first is not None:
            rows = -(-first // stride)        # the stored rows that cover the first `first`
            ans, sol = ans[:rows], sol[:rows]
        finite = sol[np.isfinite(sol)] if sol.size else sol
        atol = 1e-3 * np.max(np.abs(finite)) if finite.size else 1e-8
        atol = float(atol) or 1e-8
        if np.allclose(ans, sol, atol=atol, equal_nan=True):
            report.append(f"`{label}` is correct.")
        else:
            ok = False
            report.append(
                f"`{label}` has the right shape but incorrect values:\n\n"
                f"```\n{diff_report(sol, ans, atol)}\n```"
            )
    body = "\n\n".join(f"- {line}" if "\n" not in line else line for line in report)
    if first is not None:
        body += (f"\n\n*Only the first {first} time steps are compared: after that the "
                 "instability is amplified round-off, which differs from computer to computer.*")
    if ok and blank:
        # Nothing is wrong, something is simply not there yet. Red would be a lie, and a
        # discouraging one: the reader has half an exercise right and is told it is a failure.
        return _callout(_md(f"**Still waiting.**\n\n{body}"), "warn")
    if ok:
        return _callout(_md(f"**Correct.**\n\n{body}"), "success")
    return _callout(_md(f"**Not quite yet.**\n\n{body}"), "danger")


CHAPTERS_JSON = [
    "fourier-transforms-1", "fourier-transforms-2", "linear-algebra",
    "numerical-differentiation", "numerical-integration",
    "ordinary-differential-equations-1", "ordinary-differential-equations-2",
    "partial-differential-equations-1", "partial-differential-equations-2",
    "random-numbers", "root-finding",
]


def _load_answers():
    """The answer bank, from `answers/*.json`.

    A notebook gets all eleven chapters at once, which is safe: the 128 keys do not collide. The
    marimo *pages* never call this -- their header carries their own chapter's bank as a literal,
    because an island has no filesystem to read from.

    Under a WASM export there is no filesystem either, but `public/answers/` is served beside the
    notebook, so the files are fetched. That is why the chapter list is hard-coded: a URL cannot
    be globbed.
    """
    import json
    from pathlib import Path

    local = local_asset("answers", CHAPTERS_JSON[0] + ".json")
    if local is not None:
        return {k: v for path in sorted(local.parent.glob("*.json"))
                for k, v in json.loads(path.read_text()).items()}
    bank = {}
    for name in CHAPTERS_JSON:
        for url in asset_urls("answers", name + ".json"):
            try:
                bank.update(json.loads(fetch(url).read()))
                break
            except Exception:             # noqa: BLE001 - a missing chapter is not fatal
                continue
    return bank


ANSWERS = _load_answers()


# The book's interactive figures are Observable notebooks, drawn by the anywidget module that the
# book's `{anywidget}` directive loads too. Only the notebooks need this: on the web page the
# directive draws them without any Python.
FIGURE_MODULE = "https://curiousbeams.github.io/em-widgets/observable-notebook.mjs"


async def interactive_figure(notebook, cells=None, module=FIGURE_MODULE, **options):
    """One of the book's interactive figures, live in the notebook.

        await interactive_figure("https://.../bisection-newton.html", cells=["controlsView"])

    The figure loads from the internet. In the browser (JupyterLite, and marimo's web version)
    the anywidget package is installed on first use, which is what the `await` is for; on your
    own computer it comes with `requirements.txt`.
    """
    import sys

    try:
        import anywidget
    except ModuleNotFoundError:
        if sys.platform != "emscripten":
            raise ModuleNotFoundError(
                "the interactive figures need the anywidget package: run `pip install anywidget` "
                "in the environment this notebook uses, then restart the notebook") from None
        try:
            import piplite as installer       # JupyterLite
        except ModuleNotFoundError:
            import micropip as installer      # marimo's web version
        await installer.install("anywidget")
        import anywidget
    import traitlets

    model = {"notebook": notebook, **({} if cells is None else {"cells": list(cells)}), **options}
    kinds = {str: traitlets.Unicode, list: traitlets.List, dict: traitlets.Dict,
             bool: traitlets.Bool, int: traitlets.Int, float: traitlets.Float}
    traits = {key: kinds[type(value)]().tag(sync=True) for key, value in model.items()}
    widget = type("Figure", (anywidget.AnyWidget,), {"_esm": module, **traits})(**model)
    return mo.ui.anywidget(widget) if mo is not None else widget
