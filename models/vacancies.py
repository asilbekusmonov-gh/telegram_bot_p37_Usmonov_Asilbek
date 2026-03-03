from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column

from .base import Model


class Vacancy(Model):
    name: Mapped[str] = mapped_column(String)

    def __str__(self):
        return f'{self.id} {self.name}'
