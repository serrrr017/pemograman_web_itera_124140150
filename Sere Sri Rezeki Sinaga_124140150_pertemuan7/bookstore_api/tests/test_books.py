BASE = '/api/v1/books'


def make_payload(category_id, **overrides):
    payload = {
        'title': 'Belajar Pyramid',
        'author': 'Sere',
        'description': 'Panduan REST API',
        'price': 50000,
        'stock': 3,
        'isbn': '9786020000011',
        'category_id': category_id,
    }
    payload.update(overrides)
    return payload


def test_create_book_returns_nested_category(testapp, category):
    res = testapp.post_json(BASE, make_payload(category.id), status=201)
    assert res.json['id'] is not None
    assert res.json['category'] == {'id': category.id, 'name': 'Teknologi'}
    assert res.json['is_active'] is True


def test_list_books_and_filter_by_category(testapp, category):
    testapp.post_json(BASE, make_payload(category.id), status=201)

    assert len(testapp.get(BASE).json) == 1
    assert len(testapp.get(BASE, {'category_id': category.id}).json) == 1
    assert testapp.get(BASE, {'category_id': 9999}).json == []
    testapp.get(BASE, {'category_id': 'abc'}, status=400)


def test_create_book_validation_error(testapp, category):
    res = testapp.post_json(
        BASE, make_payload(category.id, price=0, isbn='123'), status=400
    )
    assert 'price' in res.json['errors']
    assert 'isbn' in res.json['errors']


def test_create_book_invalid_category(testapp):
    res = testapp.post_json(BASE, make_payload(9999), status=400)
    assert res.json['errors']['category_id'] == ['Category does not exist']


def test_create_book_duplicate_isbn(testapp, category):
    testapp.post_json(BASE, make_payload(category.id), status=201)
    res = testapp.post_json(BASE, make_payload(category.id), status=400)
    assert res.json['errors']['isbn'] == ['Book with this ISBN already exists']


def test_invalid_json_body(testapp):
    res = testapp.post(BASE, 'bukan json', content_type='application/json', status=400)
    assert 'body' in res.json['errors']


def test_get_book_detail(testapp, category):
    book_id = testapp.post_json(BASE, make_payload(category.id), status=201).json['id']
    res = testapp.get(f'{BASE}/{book_id}', status=200)
    assert res.json['title'] == 'Belajar Pyramid'
    testapp.get(f'{BASE}/9999', status=404)


def test_update_book_partial_and_change_category(testapp, category):
    other = testapp.post_json(
        '/api/v1/categories', {'name': 'Pertanian'}, status=201
    ).json
    book_id = testapp.post_json(BASE, make_payload(category.id), status=201).json['id']

    res = testapp.put_json(
        f'{BASE}/{book_id}', {'price': 65000, 'category_id': other['id']}, status=200
    )
    assert res.json['price'] == 65000
    assert res.json['title'] == 'Belajar Pyramid'
    assert res.json['category']['name'] == 'Pertanian'


def test_update_book_cannot_change_isbn(testapp, category):
    book_id = testapp.post_json(BASE, make_payload(category.id), status=201).json['id']
    res = testapp.put_json(f'{BASE}/{book_id}', {'isbn': '9786029999999'}, status=400)
    assert 'isbn' in res.json['errors']


def test_update_book_invalid_category(testapp, category):
    book_id = testapp.post_json(BASE, make_payload(category.id), status=201).json['id']
    res = testapp.put_json(f'{BASE}/{book_id}', {'category_id': 9999}, status=400)
    assert 'category_id' in res.json['errors']


def test_delete_book_soft_delete(testapp, category):
    book_id = testapp.post_json(BASE, make_payload(category.id), status=201).json['id']
    testapp.delete(f'{BASE}/{book_id}', status=204)
    testapp.get(f'{BASE}/{book_id}', status=404)
    assert testapp.get(BASE).json == []
    # Setelah buku dihapus, kategori boleh dihapus
    testapp.delete(f'/api/v1/categories/{category.id}', status=204)


def test_cors_preflight(testapp):
    res = testapp.options(BASE, status=200)
    assert res.headers['Access-Control-Allow-Origin'] == '*'
    assert 'DELETE' in res.headers['Access-Control-Allow-Methods']
