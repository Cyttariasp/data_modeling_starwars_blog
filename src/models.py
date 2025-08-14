from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    nickname: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False)

    address = db.relationship('Address')
    favorite_planet = db.relationship('Favorite_planet')
    favorite_character = db.relationship('Favorite_character')

class Address(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    street: Mapped[str] = mapped_column(nullable=False)
    street_numer: Mapped[int] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)

class Favorite_planet(db.Model):
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), primary_key=True)
    planet_id: Mapped[int] = mapped_column(ForeignKey('planet.id'), primary_key=True)

class Favorite_character(db.Model):
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), primary_key=True)
    character_id: Mapped[int] = mapped_column(ForeignKey('character.id'), primary_key=True)

class Planet(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    location: Mapped[str] = mapped_column(nullable=False)
    solar_sistem: Mapped[str] = mapped_column(nullable=False)
    republic_status: Mapped[bool] = mapped_column()
    poblation: Mapped[int] = mapped_column(nullable=False)
    orbital_period: Mapped[int] = mapped_column(nullable=False)
    
    favorite_planet = db.relationship('Favorite_planet')
    character = db.relationship('Character')
    

class Character(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(nullable=False)
    last_name: Mapped[str] = mapped_column(nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    eyes_color: Mapped[str] = mapped_column(nullable=False)
    hair_color: Mapped[str] = mapped_column()
    jedi: Mapped[bool] = mapped_column(nullable=False)
    planet_id: Mapped[int] = mapped_column(ForeignKey('planet.id'))
    
    favorite_character = db.relationship('Favorite_character')

class Post(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    tittle: Mapped[str] = mapped_column(nullable=False)
    body: Mapped[str] = mapped_column(nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)
    
    comment = db.relationship('Comment')

class Coment(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    tittle: Mapped[str] = mapped_column(nullable=False)
    boddy: Mapped[str] = mapped_column(nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), nullable=False)
    post_id: Mapped[int] = mapped_column(ForeignKey('post.id'), nullable=False)