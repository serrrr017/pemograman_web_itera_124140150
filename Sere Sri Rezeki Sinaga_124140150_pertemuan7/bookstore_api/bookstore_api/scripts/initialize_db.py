import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.book import Book
from ..models.category import Category


def main():
    config_uri = 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)

        seed_categories = [
            ('Teknologi', 'Buku seputar pemrograman dan teknologi informasi'),
            ('Pertanian', 'Buku seputar agronomi dan pertanian'),
        ]
        categories = {}
        for name, description in seed_categories:
            category = dbsession.query(Category).filter_by(name=name).first()
            if category is None:
                category = Category(name=name, description=description, is_active=True)
                dbsession.add(category)
                dbsession.flush()
            categories[name] = category

        seed_books = [
            dict(title='Belajar Python Pyramid', author='Budi Santoso',
                 description='Panduan membangun REST API dengan Pyramid',
                 price=95000.0, stock=10, isbn='9786020000011',
                 category='Teknologi'),
            dict(title='Dasar-Dasar Agronomi', author='Siti Rahma',
                 description='Pengantar budidaya tanaman',
                 price=78000.0, stock=5, isbn='9786020000028',
                 category='Pertanian'),
        ]
        for item in seed_books:
            if not dbsession.query(Book).filter_by(isbn=item['isbn']).first():
                category = categories[item.pop('category')]
                dbsession.add(Book(category_id=category.id, is_active=True, **item))


if __name__ == '__main__':
    main()
