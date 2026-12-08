from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.book import BookCreateSchema, BookSchema, BookUpdateSchema
from ..services.book import BookService
from ..services.exceptions import BusinessRuleError
from .helpers import get_json_payload


def _get_active_book_or_404(request):
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if book is None or not book.is_active:
        raise HTTPNotFound(json={'error': 'Book not found'})
    return book


@view_config(route_name='api_v1.books', request_method='GET', renderer='json')
def get_books(request):
    """Ambil semua buku aktif; filter opsional ?category_id=."""
    category_id = request.params.get('category_id')
    if category_id is not None:
        try:
            category_id = int(category_id)
        except ValueError:
            raise HTTPBadRequest(
                json={'errors': {'category_id': ['Must be an integer']}}
            )
    books = BookService.get_all_books(request.dbsession, category_id)
    return BookSchema(many=True).dump(books)


@view_config(route_name='api_v1.books', request_method='POST', renderer='json')
def create_book(request):
    """Buat buku baru (validasi ISBN unik dan kategori valid)."""
    payload = get_json_payload(request)
    try:
        data = BookCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    try:
        book = BookService.create_book(request.dbsession, data)
    except BusinessRuleError as err:
        raise HTTPBadRequest(json={'errors': err.errors})

    request.response.status = 201
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='GET', renderer='json')
def get_book(request):
    """Ambil detail satu buku beserta ringkasan kategorinya."""
    book = _get_active_book_or_404(request)
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='PUT', renderer='json')
def update_book(request):
    """Perbarui buku (parsial)."""
    book = _get_active_book_or_404(request)
    payload = get_json_payload(request)
    try:
        data = BookUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    try:
        book = BookService.update_book(request.dbsession, book, data)
    except BusinessRuleError as err:
        raise HTTPBadRequest(json={'errors': err.errors})
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='DELETE')
def delete_book(request):
    """Soft delete buku."""
    book = _get_active_book_or_404(request)
    BookService.delete_book(request.dbsession, book)
    return HTTPNoContent()
