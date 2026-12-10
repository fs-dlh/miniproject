"""Text helpers with no dependencies — shared by `app.db`, `app.validation` and anything else."""


def lines(text: str) -> list[str]:
    """The non-empty, stripped lines of a textarea, in order."""
    return [line.strip() for line in text.splitlines() if line.strip()]
