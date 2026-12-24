"""Step 2 — full-text chunking.

Each creation is partitioned into consecutive, non-overlapping chunks of ``P`` words with **full
coverage**: every word appears in exactly one chunk, in order. There is no sampling, and the last
chunk of a creation may be shorter than ``P``.

Full coverage is a specification decision, not an implementation convenience (``docs/DECISIONS.md``
S4): it removes sampling as a source of run-to-run variance and as a reviewer objection.

With ``min_chunks`` above 1, a text too short to give that many chunks is chunked as if it were
written out several times in a row, the fewest times that reach the minimum (#86). A text that is long
enough is chunked once. Full coverage then holds for the text as written out: every copy of every word,
in order.

See ``docs/SPEC.md`` section 3, Step 2.
"""

from __future__ import annotations

from dataclasses import dataclass

from mmlsa.utils.hashing import hash_text


class ChunkingError(Exception):
    """Raised when a text cannot be chunked at all, rather than yielding zero chunks silently."""


@dataclass(frozen=True)
class Chunk:
    """One chunk of one creation, with the provenance needed to trace a score back to it (R7)."""

    creation_id: str
    index: int
    text: str
    n_words: int
    word_start: int
    word_end: int

    @property
    def sha256(self) -> str:
        """Content hash of the chunk text, recorded in the run artifacts."""
        return hash_text(self.text)


def split_words(text: str) -> list[str]:
    """Split normalized text into words.

    A word is a maximal run of non-whitespace characters, which is the definition used consistently
    for chunking, for length statistics and for the corpus manifest. See ``docs/DATA.md`` section 4.
    """
    return text.split()


def chunk_text(
    text: str, chunk_size: int, *, creation_id: str = "", min_chunks: int = 1
) -> list[Chunk]:
    """Partition ``text`` into consecutive chunks of ``chunk_size`` words.

    The chunk boundaries fall between words and never inside one. Chunk ``j`` covers word indices
    ``[j * P, min((j + 1) * P, L))``, so ``n_chunks == ceil(L / P)`` exactly.

    A text that gives fewer than ``min_chunks`` chunks is first written out ``copies_needed`` times
    in a row, and ``L`` is then the length written out. A chunk may run from the end of the text into
    its beginning, and ``word_start`` and ``word_end`` index the words as written out. When the
    text's length is a multiple of ``chunk_size``, every copy yields the same chunks.

    A trailing chunk shorter than ``chunk_size`` is kept as is and never merged into its predecessor
    (``docs/DECISIONS.md`` I6): merging would change the specified quantity. Its ``n_words`` is
    recorded so that a length-weighted aggregation can be reported as a sensitivity check.

    Raises ``ChunkingError`` for an empty text: a creation with no words is a data error, and
    returning an empty list would let it pass through the pipeline scoring nothing.
    """
    if chunk_size < 1:
        raise ChunkingError(f"chunk size must be at least 1 word, got {chunk_size}")

    words = split_words(text)
    if not words:
        label = creation_id or "<unnamed>"
        raise ChunkingError(f"creation '{label}' contains no words")
    words = words * copies_needed(len(words), chunk_size, min_chunks)

    chunks: list[Chunk] = []
    for index, start in enumerate(range(0, len(words), chunk_size)):
        end = min(start + chunk_size, len(words))
        piece = words[start:end]
        chunks.append(
            Chunk(
                creation_id=creation_id,
                index=index,
                text=" ".join(piece),
                n_words=len(piece),
                word_start=start,
                word_end=end,
            )
        )

    return chunks


def copies_needed(n_words: int, chunk_size: int, min_chunks: int) -> int:
    """The fewest times a text is written out in a row to give at least ``min_chunks`` chunks.

    1 for every text that is long enough by itself, which is the point: only a short text is repeated.
    The smallest ``k`` with ``ceil(k * n_words / chunk_size) >= min_chunks``.
    """
    if chunk_size < 1:
        raise ChunkingError(f"chunk size must be at least 1 word, got {chunk_size}")
    if min_chunks < 1:
        raise ChunkingError(f"min_chunks must be at least 1, got {min_chunks}")
    if n_words < 1:
        return 1
    return (min_chunks - 1) * chunk_size // n_words + 1


def expected_chunk_count(n_words: int, chunk_size: int, *, min_chunks: int = 1) -> int:
    """The chunks a text of ``n_words`` words yields: ``ceil(n_words / chunk_size)``, or for a text
    short of ``min_chunks``, the same count for the text written out ``copies_needed`` times."""
    copies = copies_needed(n_words, chunk_size, min_chunks)
    return -(-(n_words * copies) // chunk_size)
