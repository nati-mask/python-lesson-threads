# CLAUDE.md

## Part 1: Environment and learner

### Infrastructure
- **Dev environment:** VS Code devcontainer (`.devcontainer/devcontainer.json`), image `mcr.microsoft.com/devcontainers/python:3.14`, user `vscode`, workspace `/workspaces/<folder-name>`.
- **Container runtime:** Colima on macOS, not Docker Desktop. Never change the Colima config. Say so before running anything that uses Docker.
- **Python:** 3.14, the image's system Python. Pinned in `.python-version` and `requires-python = ">=3.14"`.
- **Package and project manager:** uv, installed with pipx in `postCreateCommand`.
  - `uv sync` ≈ `npm ci`, `uv add` / `uv add --dev` ≈ `npm i` / `npm i -D`, `uv run <cmd>` ≈ `npx`.
  - `UV_PYTHON_PREFERENCE=only-system`: uv never downloads its own Python.
- **Layout:** `src/` layout, `uv_build` build backend, entry point in `[project.scripts]`.
- **`.venv`:** a named Docker volume mounted at `.venv`, so the container's Linux packages stay apart from the host (like a volume-mounted `node_modules`).
  - The uv cache is a second volume, with `UV_LINK_MODE=copy`, because hardlinks can't cross volumes.
  - `postCreateCommand` runs `chown` on the volumes, then `uv sync`.
- **Claude Code:** the VS Code extension `anthropic.claude-code`, with no Node in the container. Config lives in a volume at `/home/vscode/.claude` (`CLAUDE_CONFIG_DIR`).
- **Linter and formatter:** Ruff, both as a dev dependency and as the VS Code extension.
  - On save: format, `source.fixAll.ruff`, `source.organizeImports.ruff`.
  - Extra rules: `[tool.ruff.lint] extend-select = ["A"]` (shadowing builtins).
- **Live type checking:** Pylance, `python.analysis.typeCheckingMode = "standard"`. No mypy VS Code extension.
- **mypy:** CLI only, as a dev dependency: `uv run mypy src`, plus `uv run mypy --strict src` for learning.
- **Type annotations:** annotate every function signature. mypy skips unannotated function bodies, and pyright infers more than mypy does.
- **Tests:** pytest is enabled in the VS Code settings. It is not a project dependency.
- **Not used:** Jupyter, secrets, `.env` files.

### The user
- A beginner in Python, experienced in JavaScript, Node.js and TypeScript.
- Goal: Python backend web services (APIs, async services), for a job on a Python-based team.
- **The user picks what to learn next.**
- **Teaching style is "walk me":**
  - The user writes the code. Claude explains, checks the user's code, points at specific lines, and gives hints and small snippets, not full solutions.
  - Claude writes or edits code only when the user explicitly asks for it.
- **Answers:** short and example-driven. Compare with the JS, Node or TS equivalent. Use tables for side-by-side comparisons.
- **"Check my code":** read the current files with the Read tool.
- **Git:** the user makes all changes to the repository themselves.
  - Allowed: local, read-only commands such as `git status`, `git diff`, `git log`, `git show`, `git blame`.
  - Not allowed: anything that changes the repository or the working tree, such as `commit`, `add`, `checkout`/`switch`, `reset`, `restore`, `stash`, `merge`, `rebase`.
  - Not allowed: anything that talks to a remote, such as `fetch`, `pull`, `push`, `clone`.
- **mypy:** suggest a CLI run now and then, for learning purposes.
- **Scope:** backend focus. No data-science or notebook detours.

### What the user has learned so far
**Concurrency, async and threads:**
- Coroutines are lazy: calling an `async def` only creates the coroutine, which is why the "never awaited" warning appears. Start one with `asyncio.run(main())`.
- Python I/O blocks by default, so a blocking call inside `async def` freezes the event loop and delays every timer on it.
- `threading.Thread`: shared memory, flat (no parent/child tree), daemon vs. non-daemon threads.
  - `join(timeout)` only stops the waiting, so check `is_alive()` afterwards.
  - Stopping is cooperative, through an `Event`. Threads can't be killed from outside.
- GIL basics: one thread runs Python bytecode at a time, and the GIL is released during I/O and sleep.
- `Lock`:
  - `with lock:` acquires, and releases in a `finally`. A lock protects data, so every read and write goes through it.
  - Public methods lock and private helpers don't, which avoids deadlocks.
- `queue.Queue`: thread-safe, poison-pill sentinel. It passes references, not copies.
- Ctrl+C raises `KeyboardInterrupt` on the main thread. Exceptions don't cross threads.
- `ThreadPoolExecutor` and `submit`: `Future.result()` ≈ a blocking `await`. Errors stay silent until `result()` is called.
- Task vs. coroutine: a Task ≈ a Promise, driven by the event loop.
- `gather` ≈ `Promise.all`, and `return_exceptions=True` ≈ `allSettled`.
- `TaskGroup`:
  - Raises an `ExceptionGroup`, caught with `except*`. One failure cancels the tasks still running.
  - Read each task's state with `cancelled()`, then `exception()`, then `result()`.
- `CancelledError`: catch, log, re-raise. `asyncio.run` cancels pending tasks when the main coroutine returns.
- `asyncio.to_thread` runs blocking calls. Cancelling the `await` doesn't stop the thread.
- Event loops: one per thread. `asyncio.Runner` reuses a loop. `run_coroutine_threadsafe` lets sync code call async code.

**Language basics covered along the way:**
- Context managers: the `with` protocol, `__enter__`/`__exit__`.
- `@dataclass` and `field()`.
- `TypedDict` ≈ a TS interface. JSON vs. dict, `json.dumps`/`json.loads`.
- Exceptions subclass `Exception` and are named with an `Error` suffix.
- Packages: `__init__.py` as a facade, `__all__`, `__main__.py`, `python -m`.
- Scope:
  - No block scope. Module globals; modules are singletons.
  - `from x import y` copies the binding.
- Operators: `not`/`and`/`or`, ternary, the walrus `:=`.
- f-strings, with braces escaped as `{{ }}`.
- `enumerate`, `isinstance`.
- Variance: `list` is invariant and `Task` is covariant; `object` vs. a precise type.
- A raw terminal with `termios`/`tty`.

## Part 2: This project (lesson-threads)

A sandbox for learning Python concurrency (threads, `concurrent.futures`, asyncio).

### Run
- `uv run lesson-threads` runs `lesson_threads:main`, the bank-account demo, in three steps:
  1. Concurrent withdrawals through `ThreadPoolExecutor`. A `Lock` prevents a negative balance.
  2. Async loading in a `TaskGroup`, with one failure, one success and one cancellation.
  3. A heartbeat running next to a blocking doc generation, which goes through `asyncio.to_thread`.
- `uv run python -m lesson_threads.ticker_input` is a terminal app:
  - A ticker thread updates the elapsed time while a raw-mode input loop echoes keys.
  - Both draw through a lock-protected `CliScreen`.
  - Enter quits, Ctrl+C is handled, and the typed characters are printed at exit.

### Files
- `src/lesson_threads/__init__.py`: `main()`, `async_main()`, `withdraw_concurrently()`, `heartbeat()`, `fetch_doc()`.
- `src/lesson_threads/bank_account/`:
  - `account_logic.py`: the `BankAccount` dataclass with a `Lock`.
  - `account_classes.py`: `AccountError` and `AccountJobResult` (a `TypedDict`).
  - `__init__.py`: the facade that re-exports them.
- `src/lesson_threads/ticker_input/`:
  - `__main__.py`: the entry point.
  - `ticker.py`: the ticker thread.
  - `char_input.py`: raw-mode input.
  - `cli_screen.py`: the shared screen.
- `types_demo.py`, `vscode-suggested.py`, `src/lesson_threads/math_helpers.py`: early warm-ups.

### Deliberate quirks
- `time.sleep(0.2)` in `BankAccount.withdraw` is on purpose: it makes the race visible.
- `generate_doc` holds the lock for 3 s on purpose.
