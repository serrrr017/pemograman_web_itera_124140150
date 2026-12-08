import os

from setuptools import find_packages, setup

here = os.path.abspath(os.path.dirname(__file__))

requires = [
    'pyramid>=2.0.2',
    'waitress>=3.0.0',
    'pyramid_tm',
    'pyramid_retry',
    'transaction',
    'zope.sqlalchemy',
    'sqlalchemy>=2.0.31',
    'psycopg2-binary>=2.9.10',
    'alembic>=1.13.0',
    'marshmallow>=3.19.0,<4.0.0',
    'python-dotenv>=1.0.0',
    'plaster_pastedeploy',
]

tests_require = [
    'webtest>=3.0.0',
    'pytest>=7.4.0',
]

setup(
    name='bookstore_api',
    version='0.0',
    description='BookstoreAPI - REST API Kategori & Buku (Pyramid + SQLAlchemy)',
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Pyramid',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
    ],
    author='Sere Sri Rezeki Sinaga',
    keywords='web pyramid pylons sqlalchemy alembic',
    packages=find_packages(exclude=['tests']),
    include_package_data=True,
    zip_safe=False,
    extras_require={
        'testing': tests_require,
    },
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = bookstore_api:main',
        ],
        'console_scripts': [
            'initialize_bookstore_api_db = bookstore_api.scripts.initialize_db:main',
        ],
    },
)
