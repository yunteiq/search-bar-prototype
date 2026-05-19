"""Interactive CLI proof-of-concept for the manual search bar.

Usage
-----
    python cli.py                 # interactive REPL
    python cli.py "how do I descale the machine?"   # one-shot query

The CLI fires the Ctrl-F and RAG searches **concurrently** using a
thread pool. The Ctrl-F result is printed as soon as it is ready, then
the RAG result is printed when it finishes. A small artificial latency
is added to the RAG call so the demo visibly shows the streaming
behavior.
"""

from __future__ import annotations

import sys
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional

from manual import MANUAL_TITLE, SECTIONS
from search import (
    NO_RESULTS_MESSAGE,
    RagResponse,
    SearchHit,
    ctrl_f_search,
    has_any_results,
    rag_search,
)


# ---------------------------------------------------------------------------
# Pretty printing helpers
# ---------------------------------------------------------------------------


class _Style:
    """ANSI escape codes; disabled automatically when stdout is not a TTY."""

    _enabled = sys.stdout.isatty()

    BOLD = "\033[1m" if _enabled else ""
    DIM = "\033[2m" if _enabled else ""
    CYAN = "\033[36m" if _enabled else ""
    GREEN = "\033[32m" if _enabled else ""
    YELLOW = "\033[33m" if _enabled else ""
    MAGENTA = "\033[35m" if _enabled else ""
    RESET = "\033[0m" if _enabled else ""


def _hr(char: str = "-", width: int = 72) -> str:
    return _Style.DIM + (char * width) + _Style.RESET


def _wrap(text: str, indent: str = "    ") -> str:
    return textwrap.fill(
        text,
        width=80,
        initial_indent=indent,
        subsequent_indent=indent,
    )


def _print_header() -> None:
    print(_hr("="))
    print(f"{_Style.BOLD}{MANUAL_TITLE} — Search{_Style.RESET}")
    print(f"{_Style.DIM}Loaded {len(SECTIONS)} sections. "
          f"Type ':q' or Ctrl-D to quit.{_Style.RESET}")
    print(_hr("="))


def _print_ctrl_f(hits: List[SearchHit], elapsed_ms: float) -> None:
    print()
    print(f"{_Style.CYAN}{_Style.BOLD}[Ctrl-F results]{_Style.RESET} "
          f"{_Style.DIM}({elapsed_ms:.0f} ms){_Style.RESET}")
    if not hits:
        print(_wrap("No exact keyword matches."))
        return
    for i, hit in enumerate(hits, 1):
        print(f"  {_Style.BOLD}{i}. {hit.title}{_Style.RESET}  "
              f"{_Style.DIM}{hit.link}{_Style.RESET}")
        print(_wrap(hit.context, indent="     "))


def _print_rag(response: RagResponse, elapsed_ms: float) -> None:
    print()
    print(f"{_Style.GREEN}{_Style.BOLD}[RAG answer]{_Style.RESET} "
          f"{_Style.DIM}({elapsed_ms:.0f} ms){_Style.RESET}")
    print(_wrap(response.answer))
    if response.hits:
        print()
        print(f"  {_Style.DIM}Top relevant sections:{_Style.RESET}")
        for i, hit in enumerate(response.hits, 1):
            print(f"  {_Style.BOLD}{i}. {hit.title}{_Style.RESET}  "
                  f"{_Style.DIM}{hit.link}{_Style.RESET}")
            print(_wrap(hit.context, indent="     "))


# ---------------------------------------------------------------------------
# Query orchestration
# ---------------------------------------------------------------------------


def run_query(query: str, rag_latency: float = 0.4) -> None:
    """Run both searches in parallel and stream their results."""
    query = query.strip()
    if not query:
        return

    print()
    print(_hr())
    print(f"{_Style.MAGENTA}{_Style.BOLD}> {query}{_Style.RESET}")

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        ctrl_future = pool.submit(ctrl_f_search, query)
        rag_future = pool.submit(rag_search, query, SECTIONS, 3, rag_latency)

        ctrl_hits = ctrl_future.result()
        ctrl_elapsed = (time.perf_counter() - start) * 1000.0
        _print_ctrl_f(ctrl_hits, ctrl_elapsed)

        print(f"\n{_Style.DIM}  ...running RAG search...{_Style.RESET}")
        rag_response = rag_future.result()
        rag_elapsed = (time.perf_counter() - start) * 1000.0

        if has_any_results(ctrl_hits, rag_response):
            _print_rag(rag_response, rag_elapsed)
        else:
            print()
            print(f"{_Style.YELLOW}{_Style.BOLD}[No results]{_Style.RESET} "
                  f"{_Style.DIM}({rag_elapsed:.0f} ms){_Style.RESET}")
            print(_wrap(NO_RESULTS_MESSAGE))

    print(_hr())


# ---------------------------------------------------------------------------
# Entry points
# ---------------------------------------------------------------------------


def _interactive_loop() -> None:
    _print_header()
    while True:
        try:
            query = input(f"\n{_Style.BOLD}search>{_Style.RESET} ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if query.strip() in {":q", ":quit", "exit", "quit"}:
            print("Goodbye.")
            return
        run_query(query)


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv:
        run_query(" ".join(argv))
    else:
        _interactive_loop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
