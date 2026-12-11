"""Text helpers with no dependencies — shared by `app.db`, `app.validation` and anything else."""


def fold(text: str) -> str:
    """Case-fold and drop combining marks: 'İÇLİ' -> 'icli', 'à' -> 'a'.

    Lives here, not in `db`: `propose` needs it and must not import sqlite3 (RVW-110). Turkish 'ı' has no
    decomposition, so it stays distinct from 'i' (DEC-002).
    """
    import unicodedata
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", text.casefold())
        if not unicodedata.combining(ch)
    )


def lines(text: str) -> list[str]:
    """The non-empty, stripped lines of a textarea, in order."""
    return [line.strip() for line in text.splitlines() if line.strip()]
