"""Search backend for the instruction-manual CLI proof-of-concept.

Two search modes are exposed:

* ``ctrl_f_search``  - exact / substring keyword match, returned immediately.
* ``rag_search``     - simulated Retrieval-Augmented-Generation. It scores
                       each section by lexical overlap with the question
                       (a stand-in for vector similarity), then synthesizes
                       a short worded answer from the top section.

Both return a list of :class:`SearchHit` tuples. ``SearchHit`` is a
``NamedTuple`` with three fields, matching the spec:

    (link, context, title)

The functions are intentionally dependency-free so the POC runs on a
stock Python 3.8+ install.
"""

from __future__ import annotations

import math
import re
import time
from collections import Counter
from typing import Iterable, List, NamedTuple, Optional, Sequence, Tuple

from manual import SECTIONS, Section


class SearchHit(NamedTuple):
    """One search result.

    Fields are ordered to match the spec: page/section link, the text
    context the match was found in, and the title of that page/section.
    """

    link: str
    context: str
    title: str


class RagResponse(NamedTuple):
    """Result of a RAG search: a worded answer plus the sorted hits."""

    answer: str
    hits: List[SearchHit]


# A tiny English stop-word list. Good enough for a POC; production code
# would use a proper tokenizer + embedding model.
_STOP_WORDS = frozenset(
    """
    a an the and or but if then else of for to in on at by with from as is
    are was were be been being do does did have has had i you he she it we
    they them this that these those my your his her its our their what
    which who whom how when where why can could should would will just
    about into over under not no yes than so up down out off
    """.split()
)

_TOKEN_RE = re.compile(r"[A-Za-z0-9']+")


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def _content_tokens(text: str) -> List[str]:
    return [t for t in _tokenize(text) if t not in _STOP_WORDS and len(t) > 1]


# ---------------------------------------------------------------------------
# Ctrl-F (substring) search
# ---------------------------------------------------------------------------


def _extract_context(body: str, match_start: int, match_end: int,
                     window: int = 60) -> str:
    """Return a short ``...keyword...`` excerpt centered on the match."""
    start = max(0, match_start - window)
    end = min(len(body), match_end + window)
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(body) else ""
    excerpt = body[start:end].replace("\n", " ").strip()
    return f"{prefix}{excerpt}{suffix}"


def ctrl_f_search(query: str,
                  sections: Sequence[Section] = SECTIONS) -> List[SearchHit]:
    """Case-insensitive substring search across every section body & title.

    Returns one :class:`SearchHit` per match. If the same section matches
    multiple times we keep the first hit (mirrors how a browser's Ctrl-F
    jumps between occurrences, while still surfacing each section once).
    """
    query = query.strip()
    if not query:
        return []

    pattern = re.compile(re.escape(query), re.IGNORECASE)
    hits: List[SearchHit] = []
    seen_links = set()

    for section in sections:
        haystack = section.body
        match = pattern.search(haystack)
        if match is None and pattern.search(section.title):
            # Match only in the title -- show the opening of the body as context.
            if section.link in seen_links:
                continue
            seen_links.add(section.link)
            hits.append(SearchHit(
                link=section.link,
                context=_extract_context(haystack, 0, min(80, len(haystack))),
                title=section.title,
            ))
            continue

        if match is None:
            continue

        if section.link in seen_links:
            continue
        seen_links.add(section.link)
        hits.append(SearchHit(
            link=section.link,
            context=_extract_context(haystack, match.start(), match.end()),
            title=section.title,
        ))

    return hits


# ---------------------------------------------------------------------------
# RAG (semantic) search -- simulated with TF-IDF cosine similarity
# ---------------------------------------------------------------------------


def _build_idf(sections: Sequence[Section]) -> Tuple[dict, int]:
    df: Counter = Counter()
    for section in sections:
        for token in set(_content_tokens(section.title + " " + section.body)):
            df[token] += 1
    n_docs = len(sections)
    idf = {tok: math.log((n_docs + 1) / (count + 1)) + 1.0
           for tok, count in df.items()}
    return idf, n_docs


def _vectorize(tokens: Iterable[str], idf: dict) -> Counter:
    tf: Counter = Counter(tokens)
    return Counter({tok: count * idf.get(tok, 1.0)
                    for tok, count in tf.items()})


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    if not common:
        return 0.0
    dot = sum(a[t] * b[t] for t in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _best_sentence(body: str, query_tokens: Iterable[str]) -> str:
    """Pick the sentence from ``body`` with the most query-token overlap."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    if not sentences:
        return body.strip()
    q = set(query_tokens)
    scored = []
    for sent in sentences:
        toks = set(_content_tokens(sent))
        overlap = len(toks & q)
        scored.append((overlap, sent))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]


def _synthesize_answer(query: str, top_hits: List[Tuple[Section, float]],
                       query_tokens: List[str]) -> str:
    """Produce a short worded answer from the highest-scoring section.

    This is the POC stand-in for an LLM generation step. It selects the
    sentence with the most query-keyword overlap and wraps it in a
    natural-sounding answer template.
    """
    if not top_hits:
        return ("Sorry, that feature is not available in this manual. "
                "Try rephrasing your question or using different keywords.")

    top_section, top_score = top_hits[0]
    if top_score < 0.05:
        return ("Sorry, that feature is not available in this manual. "
                "Try rephrasing your question or using different keywords.")

    sentence = _best_sentence(top_section.body, query_tokens)
    return (f"Based on '{top_section.title}' (page {top_section.page}): "
            f"{sentence}")


def rag_search(query: str,
               sections: Sequence[Section] = SECTIONS,
               top_k: int = 3,
               simulated_latency: float = 0.0) -> RagResponse:
    """Score every section by TF-IDF cosine similarity to ``query``.

    Parameters
    ----------
    query : str
        Natural-language question from the user.
    sections : Sequence[Section]
        Corpus to search; defaults to the bundled dummy manual.
    top_k : int
        Maximum number of hits to return.
    simulated_latency : float
        Extra seconds to sleep before returning -- lets the CLI demo show
        that the Ctrl-F results genuinely come back first.
    """
    query = query.strip()
    if not query:
        return RagResponse(answer="Please enter a question.", hits=[])

    if simulated_latency > 0:
        time.sleep(simulated_latency)

    idf, _ = _build_idf(sections)
    q_tokens = _content_tokens(query)
    q_vec = _vectorize(q_tokens, idf)

    scored: List[Tuple[Section, float]] = []
    for section in sections:
        d_tokens = _content_tokens(section.title + " " + section.body)
        d_vec = _vectorize(d_tokens, idf)
        score = _cosine(q_vec, d_vec)
        if score > 0:
            scored.append((section, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    top = scored[:top_k]

    hits = [
        SearchHit(
            link=section.link,
            context=_best_sentence(section.body, q_tokens),
            title=section.title,
        )
        for section, _ in top
    ]

    answer = _synthesize_answer(query, top, q_tokens)
    return RagResponse(answer=answer, hits=hits)


# ---------------------------------------------------------------------------
# Convenience: a single "no results" sentinel string used by the CLI.
# ---------------------------------------------------------------------------

NO_RESULTS_MESSAGE = (
    "Sorry, that feature is not available in this manual. "
    "Please check the table of contents or contact support."
)


def has_any_results(ctrl_f: List[SearchHit],
                    rag: Optional[RagResponse]) -> bool:
    if ctrl_f:
        return True
    if rag is not None and rag.hits:
        return True
    return False
