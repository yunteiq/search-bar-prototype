# search-bar-prototype

A command-line proof-of-concept for an instruction-manual search bar.

The CLI runs two searches **concurrently** against a bundled dummy
manual (the fictional *AeroBrew 3000* coffee maker):

| Mode           | What it does                                                                 | When it returns               |
| -------------- | ---------------------------------------------------------------------------- | ----------------------------- |
| **Ctrl-F**     | Case-insensitive substring match across every section title & body           | Immediately                   |
| **RAG**        | TF-IDF cosine similarity ranking + a synthesized worded answer (LLM stand-in) | After ranking (sorted by relevance) |

Every search hit is a `SearchHit` named-tuple with three fields, matching
the spec: `(link, context, title)`.

If neither search finds anything, the CLI prints a single
*"Sorry, that feature is not available…"* message.

## Requirements

- Python 3.8+
- No third-party dependencies (uses only the standard library)

## Usage

```bash
# Interactive REPL
python cli.py

# One-shot query
python cli.py "how do I descale the machine?"
```

In the REPL, type `:q` (or `exit` / Ctrl-D) to quit.

### Example session

```
> descale

[Ctrl-F results] (1 ms)
  1. Descaling the Boiler  manual://page-6#descaling
     ...accumulate in the boiler over time and reduce performance.
     Descale the AeroBrew 3000 every two months...
  2. Warranty and Customer Support  manual://page-10#warranty
     ...damage caused by failure to descale...

  ...running RAG search...

[RAG answer] (402 ms)
    Based on 'Descaling the Boiler' (page 6): Descale the AeroBrew 3000
    every two months, or whenever the orange descale indicator light
    turns on.

  Top relevant sections:
  1. Descaling the Boiler  manual://page-6#descaling
     Descale the AeroBrew 3000 every two months...
  2. Warranty and Customer Support  manual://page-10#warranty
     The warranty does not cover damage caused by failure to descale...
```

## Project layout

| File             | Purpose                                                          |
| ---------------- | ---------------------------------------------------------------- |
| `manual.py`      | Dummy instruction-manual data (10 sections, all dataclass-typed) |
| `search.py`      | `ctrl_f_search`, `rag_search`, `SearchHit`, `RagResponse`        |
| `cli.py`         | Interactive CLI, thread-pool orchestration, pretty printing      |
| `test_search.py` | Unit tests for the search backend                                |

## Running the tests

```bash
python -m unittest test_search.py -v
```

## Design notes

- **Concurrency** is handled by `concurrent.futures.ThreadPoolExecutor`
  with two workers. The Ctrl-F future is awaited and printed first; the
  RAG future is awaited and printed second, so the user sees instant
  keyword feedback while the slower semantic search continues.
- **The RAG step is simulated.** A real implementation would embed the
  query with a sentence-transformer (or call a hosted LLM) and look up
  nearest neighbors in a vector database. Here we use TF-IDF cosine
  similarity over the section corpus and pick the highest-overlap
  sentence as the "answer". The function accepts a `simulated_latency`
  argument so the demo visibly streams Ctrl-F first.
- **`SearchHit`** is a `NamedTuple`, so callers can treat results either
  as tuples (`link, context, title = hit`) or with attribute access.
