from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
import enum

db = SQLAlchemy()


users_favs = db.Table(
    "users_favs",
    db.metadata,
    db.Column("user_id", ForeignKey("user.id"), primary_key=True),
    db.Column("fav_id", ForeignKey("favorite.id"), primary_key=True),
)

items_favs = db.Table(
    "items_favs",
    db.metadata,
    db.Column("item_id", ForeignKey("item.id"), primary_key=True),
    db.Column("fav_id", ForeignKey("favorite.id"), primary_key=True),
)


class User(db.Model):
    id: Mapped[int] = mapped_column(
        db.Integer, primary_key=True, autoincrement=True)
    firstname: Mapped[str] = mapped_column(db.String(120), nullable=False)
    lastname: Mapped[str] = mapped_column(db.String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        db.String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(db.String(30), nullable=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, nullable=False)

    favorites: Mapped[List["Favorite"]] = relationship(
        secondary=users_favs, back_populates="users")

    def serialize(self):
        return {
            "id": self.id,
            "firstname": self.firstname,
            "lastname": self.lastname,
            "email": self.email,
            "is_active": self.is_active,
        }


class ItemCategory(enum.Enum):
    CHARACTER = "character"
    PLANET = "planet"


class Item(db.Model):
    id: Mapped[int] = mapped_column(
        db.Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(
        Enum(
            ItemCategory,
            values_callable=lambda cats: [cat.value for cat in cats],
        ),  nullable=False)

    favorites: Mapped[List["Favorite"]] = relationship(
        secondary=items_favs, back_populates="items")
    characters: Mapped[List["Character"]] = relationship(
        back_populates="char_item")
    planets: Mapped[List["Planet"]] = relationship(
        back_populates="planet_item")

    def serialize(self):
        return {
            "id": self.id,
            "category": self.category,
        }


class Favorite(db.Model):
    id: Mapped[int] = mapped_column(
        db.Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        db.String(120), unique=True, nullable=False)

    users: Mapped[List["User"]] = relationship(
        secondary=users_favs, back_populates="favorites"
    )
    items: Mapped[List["Item"]] = relationship(
        secondary=items_favs, back_populates="favorites"
    )

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name
        }


class Character(db.Model):
    id: Mapped[int] = mapped_column(
        db.Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(
        db.Integer, ForeignKey("item.id"), nullable=False)
    name: Mapped[str] = mapped_column(
        db.String(120), unique=True, nullable=False)
    height: Mapped[int] = mapped_column(db.Integer, nullable=False)
    weight: Mapped[int] = mapped_column(db.Integer, nullable=False)

    char_item: Mapped["Item"] = relationship(back_populates="characters")

    def serialize(self):
        return {
            "id": self.id,
            "item_id": self.item_id,
            "name": self.name,
            "height": self.height,
            "weight": self.weight,
        }


class Planet(db.Model):
    id: Mapped[int] = mapped_column(
        db.Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(
        db.Integer, ForeignKey("item.id"), nullable=False)
    name: Mapped[str] = mapped_column(
        db.String(120), unique=True, nullable=False)
    gravity: Mapped[int] = mapped_column(db.Integer, nullable=False)
    size: Mapped[int] = mapped_column(db.Integer, nullable=False)

    planet_item: Mapped["Item"] = relationship(back_populates="planets")

    def serialize(self):
        return {
            "id": self.id,
            "item_id": self.item_id,
            "name": self.name,
            "gravity": self.gravity,
            "size": self.size,
        }
