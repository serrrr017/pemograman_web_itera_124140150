from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.book import BookSchema
from ..schemas.category import (
    CategoryCreateSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services.category import CategoryService
from ..services.exceptions import BusinessRuleError
from .helpers import get_json_payload


def _get_active_category_or_404(request):
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_active_category_by_id(request.dbsession, category_id)
    if category is None:
        raise HTTPNotFound(json={'error': 'Category not found'})
    return category


@view_config(route_name='api_v1.categories', request_method='GET', renderer='json')
def get_categories(request):
    """Ambil semua kategori aktif."""
    categories = CategoryService.get_all_categories(request.dbsession)
    return CategorySchema(many=True).dump(categories)


@view_config(route_name='api_v1.categories', request_method='POST', renderer='json')
def create_category(request):
    """Buat kategori baru."""
    payload = get_json_payload(request)
    try:
        data = CategoryCreateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    try:
        category = CategoryService.create_category(request.dbsession, data)
    except BusinessRuleError as err:
        raise HTTPBadRequest(json={'errors': err.errors})

    request.response.status = 201
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='GET', renderer='json')
def get_category(request):
    """Ambil detail satu kategori."""
    category = _get_active_category_or_404(request)
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='PUT', renderer='json')
def update_category(request):
    """Perbarui kategori (parsial)."""
    category = _get_active_category_or_404(request)
    payload = get_json_payload(request)
    try:
        data = CategoryUpdateSchema().load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    try:
        category = CategoryService.update_category(request.dbsession, category, data)
    except BusinessRuleError as err:
        raise HTTPBadRequest(json={'errors': err.errors})
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='DELETE')
def delete_category(request):
    """Soft delete kategori (ditolak bila masih punya buku aktif)."""
    category = _get_active_category_or_404(request)
    try:
        CategoryService.delete_category(request.dbsession, category)
    except BusinessRuleError as err:
        raise HTTPBadRequest(json={'errors': err.errors})
    return HTTPNoContent()


@view_config(route_name='api_v1.category_books', request_method='GET', renderer='json')
def get_category_books(request):
    """Ambil semua buku aktif milik suatu kategori (memanfaatkan relasi)."""
    category = _get_active_category_or_404(request)
    books = CategoryService.get_books_in_category(request.dbsession, category)
    return BookSchema(many=True).dump(books)
