BASE = '/api/v1/categories'


def test_create_and_list_categories(testapp):
    res = testapp.post_json(BASE, {'name': 'Fiksi', 'description': 'Novel'}, status=201)
    assert res.json['id'] is not None
    assert res.json['name'] == 'Fiksi'
    assert res.json['is_active'] is True

    res = testapp.get(BASE, status=200)
    assert [c['name'] for c in res.json] == ['Fiksi']


def test_create_category_validation_error(testapp):
    res = testapp.post_json(BASE, {'name': 'x'}, status=400)
    assert 'name' in res.json['errors']


def test_create_category_rejects_unknown_and_readonly_fields(testapp):
    res = testapp.post_json(BASE, {'name': 'Fiksi', 'id': 99}, status=400)
    assert 'id' in res.json['errors']


def test_create_category_duplicate_name(testapp, category):
    res = testapp.post_json(BASE, {'name': category.name}, status=400)
    assert res.json['errors']['name'] == ['Category with this name already exists']


def test_get_update_category(testapp, category):
    url = f'{BASE}/{category.id}'
    assert testapp.get(url, status=200).json['name'] == 'Teknologi'

    res = testapp.put_json(url, {'description': 'Diperbarui'}, status=200)
    assert res.json['description'] == 'Diperbarui'
    assert res.json['name'] == 'Teknologi'  # field lain tidak berubah


def test_category_not_found(testapp):
    testapp.get(f'{BASE}/9999', status=404)
    testapp.put_json(f'{BASE}/9999', {'name': 'Abc'}, status=404)
    testapp.delete(f'{BASE}/9999', status=404)


def test_delete_category_soft_delete(testapp, category):
    url = f'{BASE}/{category.id}'
    testapp.delete(url, status=204)
    testapp.get(url, status=404)
    assert testapp.get(BASE).json == []


def test_delete_category_with_active_books_rejected(testapp, category):
    testapp.post_json('/api/v1/books', {
        'title': 'Belajar Pyramid', 'author': 'Sere', 'price': 50000,
        'isbn': '9786020000011', 'category_id': category.id,
    }, status=201)

    res = testapp.delete(f'{BASE}/{category.id}', status=400)
    assert 'category' in res.json['errors']


def test_category_books_endpoint(testapp, category):
    testapp.post_json('/api/v1/books', {
        'title': 'Belajar Pyramid', 'author': 'Sere', 'price': 50000,
        'isbn': '9786020000011', 'category_id': category.id,
    }, status=201)

    res = testapp.get(f'{BASE}/{category.id}/books', status=200)
    assert len(res.json) == 1
    assert res.json[0]['title'] == 'Belajar Pyramid'
