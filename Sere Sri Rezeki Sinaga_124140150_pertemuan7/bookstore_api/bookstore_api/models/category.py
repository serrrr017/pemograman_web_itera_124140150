from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    """Model kategori buku (sisi 'one' pada relasi one-to-many)."""
    __tablename__ = 'categories'

    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)

    # Satu kategori memiliki banyak buku
    books = relationship('Book', back_populates='category')

    def __repr__(self):
        return f"<Category(name='{self.name}')>"
