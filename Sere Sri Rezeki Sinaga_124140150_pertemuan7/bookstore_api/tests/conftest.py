import pytest
import transaction
import webtest
from pyramid.paster import get_appsettings
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from bookstore_api import main
from bookstore_api.models import get_tm_session
from bookstore_api.models.category import Category
from bookstore_api.models.meta import Base


def pytest_addoption(parser):
    parser.addoption('--ini', action='store', metavar='INI_FILE', default='testing.ini')


@pytest.fixture(scope='session')
def ini_file(request):
    return request.config.getoption('--ini')


@pytest.fixture(scope='session')
def app_settings(ini_file):
    return get_appsettings(ini_file)


@pytest.fixture(scope='session')
def dbengine():
    """Engine SQLite in-memory yang terisolasi dari PostgreSQL development."""
    engine = create_engine(
        'sqlite://',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)


@pytest.fixture
def app(app_settings, dbengine):
    return main({'__file__': 'testing.ini'}, dbengine=dbengine, **app_settings)


@pytest.fixture
def tm():
    tm = transaction.TransactionManager(explicit=True)
    tm.begin()
    tm.doom()
    yield tm
    tm.abort()


@pytest.fixture
def dbsession(app, tm):
    session_factory = app.registry['dbsession_factory']
    return get_tm_session(session_factory, tm)


@pytest.fixture
def testapp(app, tm, dbsession):
    """TestApp dengan transaksi yang di-rollback setelah tiap tes."""
    testapp = webtest.TestApp(app, extra_environ={
        'HTTP_HOST': 'example.com',
        'tm.active': True,
        'tm.manager': tm,
        'app.dbsession': dbsession,
    })
    return testapp


@pytest.fixture
def category(dbsession):
    cat = Category(name='Teknologi', description='Buku teknologi')
    dbsession.add(cat)
    dbsession.flush()
    return cat
