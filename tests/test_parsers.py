from pathlib import Path

import pytest

from tadoku_exporter.book_data import BookData, Level
from tadoku_exporter.parsers import ParseError, parse_free_books


@pytest.fixture
def free_books_html() -> str:
    with open(
        Path(__file__).parent / "fixtures" / "free_books.html", encoding="utf-8"
    ) as f:
        return f.read()


class TestParseFreeBooks:
    def test_whole_page(self, free_books_html: str):
        parse_free_books(free_books_html)

    def test_duplicate_title(self):
        html = """
        <div class="freebooks-book-item" data-level="l-start">
            <div class="bl-thumb">
                <a href="https://tadoku.org/japanese/book/5159/">
                    <img src="https://tadoku.org/japanese/wp-content/uploads/f0024t-aichan1-1-211x300.jpg">
                </a>
            </div>
            <div class="bl-title">
                <a href="https://tadoku.org/japanese/book/5159/">にほんごえほん　あいちゃん１（１）</a>
            </div>
        </div>
        <div class="freebooks-book-item" data-level="l0">
            <div class="bl-thumb">
                <a href="https://tadoku.org/japanese/book/5174/">
                    <img src="https://tadoku.org/japanese/wp-content/uploads/f0024t-aichan1-1-211x300.jpg">
                </a>
            </div>
            <div class="bl-title">
                <a href="https://tadoku.org/japanese/book/5174/">にほんごえほん　あいちゃん１（２）</a>
            </div>
        </div>
        """
        books = parse_free_books(html)
        assert books[0].title == "aichan1"
        assert books[1].title == "nihongoehon_aichan1_2"

    def test_single_book(self):
        html = """
        <div class="freebooks-book-item" data-level="l0">
            <div class="bl-thumb">
                <a href="https://tadoku.org/japanese/book/40280/">
                    <img src="https://tadoku.org/japanese/wp-content/uploads/f0097t-nihikinokaeru-211x300.jpg">
                </a>
            </div>
            <div class="bl-title"><a>2匹のカエル</a></div>
        </div>
        """
        books = parse_free_books(html)
        assert len(books) == 1
        assert books[0] == BookData(40280, "nihikinokaeru", Level.ZERO)

    def test_no_books(self):
        html = """
        <div data-level="l0">
            <div class="bl-thumb">
                <a href="https://tadoku.org/japanese/book/40280/">
                    <img src="https://tadoku.org/japanese/wp-content/uploads/f0097t-nihikinokaeru-211x300.jpg">
                </a>
            </div>
            <div class="bl-title"><a>2匹のカエル</a></div>
        </div>
        """
        books = parse_free_books(html)
        assert len(books) == 0

    def test_missing_level(self):
        html = """
        <div class="freebooks-book-item">
            <div class="bl-thumb">
                <a href="https://tadoku.org/japanese/book/40280/">
                    <img src="https://tadoku.org/japanese/wp-content/uploads/f0097t-nihikinokaeru-211x300.jpg">
                </a>
            </div>
            <div class="bl-title"><a>2匹のカエル</a></div>
        </div>
        """
        with pytest.raises(ParseError) as excinfo:
            parse_free_books(html)

        assert (
            str(excinfo.value) == "Cannot find 'data-level' attribute in the book item."
        )
