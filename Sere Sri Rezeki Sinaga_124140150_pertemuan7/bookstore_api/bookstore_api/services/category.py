from typing import List, Optional

from ..models.book import Book
from ..models.category import Category
from .exceptions import BusinessRuleError


class CategoryService:
    """Service untuk operasi kategori."""

    @staticmethod
    def get_all_categories(dbsession) -> List[Category]:
        """Ambil semua kategori aktif."""
        return (
            dbsession.query(Category)
            .filter(Category.is_active == True)  # noqa: E712
            .order_by(Category.id)
            .all()
        )

    @staticmethod
    def get_category_by_id(dbsession, category_id: int) -> Optional[Category]:
        return dbsession.get(Category, category_id)

    @staticmethod
    def get_active_category_by_id(dbsession, category_id: int) -> Optional[Category]:
        category = dbsession.get(Category, category_id)
        if category is None or not category.is_active:
            return None
        return category

    @staticmethod
    def get_category_by_name(dbsession, name: str) -> Optional[Category]:
        return dbsession.query(Category).filter(Category.name == name).first()

    @staticmethod
    def get_books_in_category(dbsession, category: Category) -> List[Book]:
        """Ambil semua buku aktif pada suatu kategori."""
        return (
            dbsession.query(Book)
            .filter(Book.category_id == category.id, Book.is_active == True)  # noqa: E712
            .order_by(Book.id)
            .all()
        )

    @staticmethod
    def create_category(dbsession, data: dict) -> Category:
        if CategoryService.get_category_by_name(dbsession, data['name']):
            raise BusinessRuleError('name', 'Category with this name already exists')
        category = Category(**data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update_category(dbsession, category: Category, data: dict) -> Category:
        new_name = data.get('name')
        if new_name and new_name != category.name:
            if CategoryService.get_category_by_name(dbsession, new_name):
                raise BusinessRuleError('name', 'Category with this name already exists')
        for field, value in data.items():
            setattr(category, field, value)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def delete_category(dbsession, category: Category) -> None:
        """Soft delete; ditolak bila kategori masih memiliki buku aktif."""
        active_books = CategoryService.get_books_in_category(dbsession, category)
        if active_books:
            raise BusinessRuleError(
                'category', 'Category still has active books and cannot be deleted'
            )
        category.is_active = False
        dbsession.add(category)
        dbsession.flush()
