from marshmallow import Schema, fields, validate


class BookSchema(Schema):
    """Schema untuk validasi & serialisasi data buku."""
    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    author = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=1000), allow_none=True)
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    stock = fields.Integer(validate=validate.Range(min=0))
    isbn = fields.String(required=True, validate=validate.Length(min=10, max=20))
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    is_active = fields.Boolean()
    # Relasi: ringkasan kategori ditampilkan pada respons (read-only)
    category = fields.Nested(
        'CategorySummarySchema', dump_only=True, allow_none=True
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CategorySummarySchema(Schema):
    """Ringkasan kategori yang disematkan pada respons buku."""
    id = fields.Integer()
    name = fields.String()


class BookCreateSchema(BookSchema):
    """Schema untuk pembuatan buku (POST)."""
    pass


class BookUpdateSchema(Schema):
    """Schema untuk pembaruan parsial buku (PUT); ISBN tidak dapat diubah."""
    title = fields.String(validate=validate.Length(min=2, max=150))
    author = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=1000), allow_none=True)
    price = fields.Float(validate=validate.Range(min=0.01))
    stock = fields.Integer(validate=validate.Range(min=0))
    category_id = fields.Integer(validate=validate.Range(min=1))
    is_active = fields.Boolean()
