from pyramid.httpexceptions import HTTPBadRequest


def get_json_payload(request):
    """Baca body JSON; kembalikan 400 jika tidak valid atau bukan objek."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})
    if not isinstance(payload, dict):
        raise HTTPBadRequest(json={'errors': {'body': ['JSON object expected']}})
    return payload
