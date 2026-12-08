from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Book(BaseModel):
    """Model buku (sisi 'many' pada relasi one-to-many)."""
    __tablename__ = 'books'

    title = Column(String(150), nullable=False, index=True)
    author = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    isbn = Column(String(20), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)

    # Foreign key ke tabel categories
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    category = relationship('Category', back_populates='books')

    def __repr__(self):
        return f"<Book(title='{self.title}', isbn='{self.isbn}')>"
