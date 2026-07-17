from functools import lru_cache
from re import compile
from typing import TYPE_CHECKING

from bs4 import BeautifulSoup, Tag

from tadoku_exporter.book_data import BookData, Level

if TYPE_CHECKING:
    from pykakasi import Kakasi


IMAGE_TITLE_PATTERN = compile(
    r"https:\/\/tadoku.org\/japanese\/wp-content\/uploads\/\w+-(\w+).*\.\w+"
)


class ParseError(Exception):
    """Unparseable page content."""

    def __init__(self, message: str, problem: object) -> None:
        super().__init__(message)
        self.problem = problem


@lru_cache(maxsize=1)
def _get_kakasi() -> Kakasi:
    from pykakasi import Kakasi

    return Kakasi()


def _jp_to_rm(text: str) -> str:
    """
    Convert from Japanese characters to path-appropriate romaji.

    :param text: Japanese text to convert.
    :return: Romaji that can be used in a path.
    """
    result = _get_kakasi().convert(text)
    out = "".join(item["hepburn"] for item in result)
    return "".join(char if char.isalnum() else "_" for char in out).strip("_")


def _parse_book(book_item: Tag, seen_titles: set[str]) -> BookData:
    """
    Parse a single book from a freebooks-book-item div.

    :param book_item: The book's freebooks-book-item div.
    :param seen_titles: A set of previously seen book titles for deduplication. Mutated during execution.
    :return: The book's structured data.
    :raises ParseError: If the book item is not parseable.
    """

    raw_level = book_item.get("data-level")
    if not raw_level:
        raise ParseError(
            "Cannot find 'data-level' attribute in the book item.",
            book_item,
        )

    try:
        level = Level.from_tadoku(str(raw_level))
    except ValueError as e:
        raise ParseError(
            f"Cannot parse level from {raw_level}.",
            raw_level,
        ) from e

    subdiv = book_item.div
    if not subdiv:
        raise ParseError("Cannot find <div> tag in the book item.", book_item)

    a_tag = subdiv.a
    if not a_tag:
        raise ParseError(
            "Cannot find <a> tag in the book's subdiv.",
            subdiv,
        )

    link = a_tag.get("href")
    if not link:
        raise ParseError(
            "Cannot find 'href' attribute in the book's <a> tag.",
            a_tag,
        )
    link = str(link)

    parts = link.split("/")
    if len(parts) <= 5:
        raise ParseError(f"Cannot parse an id from {link}.", link)

    try:
        book_id = int(parts[5])
    except ValueError as e:
        raise ParseError(f"Cannot parse an id from {link}.", link) from e

    img_tag = a_tag.img
    if not img_tag:
        raise ParseError("Cannot find the book's image.", a_tag)

    img_link = img_tag.get("src")
    if not img_link:
        raise ParseError("No 'src' attribute in the book's <img> tag.", img_tag)
    img_link = str(img_link)

    match = IMAGE_TITLE_PATTERN.match(img_link)
    if not match:
        raise ParseError(
            f"{img_link} does not follow expected pattern.",
            img_link,
        )
    title = str(match.group(1))

    # Check for duplicate titles (ex. aichan)
    if title in seen_titles:
        title_div = book_item.find("div", class_="bl-title")
        if not title_div:
            raise ParseError(
                "Cannot find 'div.bl-title' in the book item.",
                book_item,
            )

        title_a_tag = title_div.a
        if not title_a_tag:
            raise ParseError(
                "Cannot find an <a> tag in the book's bl-title <div>.",
                title_div,
            )

        title = _jp_to_rm(title_a_tag.text)

    return BookData(book_id, title, level)


def parse_free_books(page_content: str) -> list[BookData]:
    """
    Parse tadoku.org's /japanese/en/free-books-en/ page into individual books.

    :param page_content: The HTML of the free books page.
    :return: A list of each free book.
    :raises ParseError: If the page content is not parseable.
    """

    soup = BeautifulSoup(page_content, "lxml")

    seen_titles: set[str] = set()

    books: list[BookData] = []

    for book_item in soup.find_all("div", attrs={"class": "freebooks-book-item"}):
        book = _parse_book(book_item, seen_titles)
        seen_titles.add(book.title)
        books.append(book)

    return books
