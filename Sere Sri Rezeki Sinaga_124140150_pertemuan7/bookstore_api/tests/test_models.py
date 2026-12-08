from bookstore_api.models.book import Book
from bookstore_api.models.category import Category


def test_category_model(dbsession):
    category = Category(name='Fiksi')
    dbsession.add(category)
    dbsession.flush()

    assert category.id is not None
    assert category.created_at is not None
    assert category.is_active is True
    assert category.books == []


def test_book_category_relationship(dbsession, category):
    book = Book(
        title='Belajar Pyramid',
        author='Sere',
        price=50000,
        isbn='9786020000011',
        category_id=category.id,
    )
    dbsession.add(book)
    dbsession.flush()
    dbsession.refresh(category)

    assert book.id is not None
    assert book.is_active is True
    assert book.category.name == 'Teknologi'
    assert category.books == [book]
