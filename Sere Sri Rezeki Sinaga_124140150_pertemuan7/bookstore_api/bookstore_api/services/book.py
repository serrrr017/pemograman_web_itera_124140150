from typing import List, Optional

from sqlalchemy.orm import joinedload

from ..models.book import Book
from .category import CategoryService
from .exceptions import BusinessRuleError


class BookService:
    """Service untuk operasi buku."""

    @staticmethod
    def get_all_books(dbsession, category_id: Optional[int] = None) -> List[Book]:
        """Ambil semua buku aktif, opsional difilter berdasarkan kategori."""
        query = (
            dbsession.query(Book)
            .options(joinedload(Book.category))
            .filter(Book.is_active == True)  # noqa: E712
        )
        if category_id is not None:
            query = query.filter(Book.category_id == category_id)
        return query.order_by(Book.id).all()

    @staticmethod
    def get_book_by_id(dbsession, book_id: int) -> Optional[Book]:
        return dbsession.get(Book, book_id)

    @staticmethod
    def get_book_by_isbn(dbsession, isbn: str) -> Optional[Book]:
        return dbsession.query(Book).filter(Book.isbn == isbn).first()

    @staticmethod
    def _ensure_category_valid(dbsession, category_id: int) -> None:
        if CategoryService.get_active_category_by_id(dbsession, category_id) is None:
            raise BusinessRuleError('category_id', 'Category does not exist')

    @staticmethod
    def create_book(dbsession, data: dict) -> Book:
        if BookService.get_book_by_isbn(dbsession, data['isbn']):
            raise BusinessRuleError('isbn', 'Book with this ISBN already exists')
        BookService._ensure_category_valid(dbsession, data['category_id'])
        book = Book(**data)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)  # muat relasi category
        return book

    @staticmethod
    def update_book(dbsession, book: Book, data: dict) -> Book:
        if 'category_id' in data and data['category_id'] != book.category_id:
            BookService._ensure_category_valid(dbsession, data['category_id'])
        for field, value in data.items():
            setattr(book, field, value)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete_book(dbsession, book: Book) -> None:
        """Soft delete buku."""
        book.is_active = False
        dbsession.add(book)
        dbsession.flush()
