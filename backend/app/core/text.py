import re
import unicodedata

_PUNCT = re.compile(r"[^\w\s-]")


def normalize_text(text: str) -> str:
    """casefold + strip Romanian diacritics (ă/â/î/ș/ț, incl. legacy ş/ţ/ã) + collapse whitespace."""
    text = unicodedata.normalize("NFD", (text or "").casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.split())


def normalize_loose(text: str) -> str:
    """normalize_text + drop punctuation (for short free-text answers)."""
    return " ".join(_PUNCT.sub(" ", normalize_text(text)).split())


def words(text: str) -> list[str]:
    return re.findall(r"\w+", normalize_text(text))


def edit_distance(a: str, b: str) -> int:
    """Damerau-Levenshtein (optimal string alignment): a swap of two neighbouring letters counts as 1."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]
