# Contributing to Stintwise

Thanks for helping. Race engineers, data people and developers are all welcome.

## Set up

```bash
git clone https://github.com/ar-karkon/Stintwise.git stintwise && cd stintwise
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests && pytest -q       # Node.js runs the JavaScript parity tests if installed
```

## Ground rules

- **Never commit timing data.** Timing files belong to the championships and their timing
  provider. `data/races/` is ignored by git; keep it that way.
- **Python and JavaScript stay identical.** The pit wall runs `src/stintwise/static/engine.js`.
  A change to the engine in Python needs the same change in JavaScript, and
  `tests/test_js_parity.py` must pass on real races.
- **Accuracy claims come from the benchmark.** If a change can move a number, run
  `stintwise benchmark data/races` before and after and put both in the pull request. Do not
  tune anything on the races it is scored on, and do not change a target to make it pass.
- **Say what timing cannot know.** When the data cannot answer, the pit wall says so rather
  than guessing.

## Pull requests

Keep them small and focused, with a clear description and tests. CI runs ruff and pytest on
Python 3.10 and 3.12.

## README art

The images in `docs/img` are rendered from `docs/art` (see the comments in
`docs/art/render.js`).
