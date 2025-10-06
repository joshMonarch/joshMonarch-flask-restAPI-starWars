"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Planet, Character, Favorite, Item, users_favs, items_favs
from sqlalchemy import text

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)


def execute_sql_file(filename):
    with open(filename, "r") as f:
        sql = f.read()

    with db.engine.connect() as connection:
        for statement in sql.split(";"):
            stmt = statement.strip()
            if stmt:
                connection.execute(text(stmt))
                connection.commit()


# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)


@app.route('/users', methods=['GET'])
def get_all_users():
    try:
        users = db.session.execute(db.select(User)).scalars().all()
        print("Users: ", users)
        result = [
            {
                "id": u.id,
                "firstname": u.firstname,
                "lastname": u.lastname,
                "email": u.email,
                "is_active": u.is_active} for u in users]
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/users/<id>', methods=['GET'])
def get_user_by_id(id):
    try:
        user = db.session.execute(
            db.select(User).where(User.id == id)).scalar_one()
        print("Users: ", user)
        result = {
            "id": user.id,
            "firstname": user.firstname,
            "lastname": user.lastname,
            "email": user.email,
            "is_active": user.is_active
        }
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/users/favorites', methods=['GET'])
def get_favs_by_user():
    try:
        active_user = db.select(User.id).where(
            User.is_active == True).subquery()
        favs_IDs = db.select(users_favs.c.fav_id).where(
            users_favs.c.user_id.in_(active_user)).subquery()
        favs = db.session.execute(
            db.select(Favorite).where(Favorite.id.in_(favs_IDs))).scalars().all()
        print("favs: ", favs)
        result = [{"name": fav.name} for fav in favs]
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/users', methods=['POST'])
def add_new_user():
    try:
        request_body = request.get_json(force=True)
        print("Incoming request with the following body", request_body)
        new_user = User(
            firstname=request_body['firstname'],
            lastname=request_body['lastname'],
            email=request_body['email'],
            password=request_body['password'],
            is_active=request_body['is_active']
        )

        db.session.add(new_user)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "User created successfully"}), 201


@app.route('/people', methods=['GET'])
def get_all_people():
    try:
        people = db.session.execute(db.select(Character)).scalars().all()
        result = [
            {
                "id": p.id,
                "name": p.name,
                "height": p.height,
                "weight": p.weight} for p in people]
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/people/<id>', methods=['GET'])
def get_character_by_id(id):
    try:
        character = db.session.execute(
            db.select(Character).where(Character.id == id)).scalar_one()
        result = {
            "id": character.id,
            "name": character.name,
            "height": character.height,
            "weight": character.weight,
        }
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/people', methods=['POST'])
def add_new_character():
    try:
        request_body = request.get_json(force=True)
        print("Incoming request with the following body", request_body)

        new_item = Item(category='character')
        db.session.add(new_item)
        db.session.flush()

        new_character = Character(
            name=request_body['name'],
            item_id=new_item.id,
            height=request_body['height'],
            weight=request_body['weight'],
        )

        db.session.add(new_character)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Character created successfully"}), 201


@app.route('/people/<id>', methods=['PUT'])
def update_character_by_ID(id):
    try:
        request_body = request.get_json(force=True)
        print("Incoming request with the following body", request_body)

        character = db.session.scalars(db.select(Character).where(
            Character.id == id)
        ).one()

        db.session.execute(db.update(Favorite).where(
            Favorite.name == character.name).values(name=request_body['name']))

        character.name = request_body['name']
        character.height = request_body['height']
        character.weight = request_body['weight']

        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Character updated successfully"}), 200

@app.route('/people/<id>', methods=['DELETE'])
def delete_character_by_ID(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        character = db.session.scalars(db.select(Character).where(
            Character.id == id)
        ).one()
        delete_fav = db.session.scalars(db.select(Favorite).where(
            Favorite.name == character.name)
        ).one()

        active_user.favorites.remove(delete_fav)

        db.session.delete(delete_fav)
        db.session.delete(character)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Character deleted successfully"}), 200


@app.route("/favorite/character/<id>", methods=["POST"])
def add_favorite_character(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        character = db.session.scalars(db.select(Character).where(
            Character.id == id)
        ).one()
        item = db.session.scalars(
            db.select(Item).where(Item.id == character.item_id)
        ).one()

        new_fav_character = Favorite(name=character.name)
        active_user.favorites.append(new_fav_character)
        item.favorites.append(new_fav_character)

        db.session.add(new_fav_character)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Favorite character added successfully"}), 201


@app.route("/favorite/character/<id>", methods=["DELETE"])
def delete_fav_character_by_ID(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        character = db.session.scalars(db.select(Character).where(
            Character.id == id)
        ).one()
        delete_fav = db.session.scalars(db.select(Favorite).where(
            Favorite.name == character.name)
        ).one()

        active_user.favorites.remove(delete_fav)

        db.session.delete(delete_fav)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Favorite character deleted successfully"}), 200


@app.route('/planets', methods=['GET'])
def get_all_planets():
    try:
        planets = db.session.execute(db.select(Planet)).scalars().all()
        result = [
            {
                "id": pl.id,
                "item_id": pl.item_id,
                "name": pl.name,
                "size": pl.size,
                "gravity": pl.gravity} for pl in planets]
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/planets/<id>', methods=['GET'])
def get_planet_by_id(id):
    try:
        planet = db.session.execute(
            db.select(Planet).where(Planet.id == id)).scalar_one()
        result = {
            "id": planet.id,
            "item_id": planet.item_id,
            "name": planet.name,
            "size": planet.size,
            "gravity": planet.gravity,
        }
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify(result), 200


@app.route('/planets', methods=['POST'])
def add_new_planet():
    try:
        request_body = request.get_json(force=True)
        print("Incoming request with the following body", request_body)

        new_item = Item(category='planet')
        db.session.add(new_item)
        db.session.flush()

        new_planet = Planet(
            name=request_body['name'],
            item_id=new_item.id,
            size=request_body['size'],
            gravity=request_body['gravity'],
        )

        db.session.add(new_planet)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Planet created successfully"}), 201


@app.route('/planets/<id>', methods=['PUT'])
def update_planet_by_ID(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()

        request_body = request.get_json(force=True)
        print("Incoming request with the following body", request_body)

        planet = db.session.scalars(db.select(Planet).where(
            Planet.id == id)
        ).one()

        db.session.execute(db.update(Favorite).where(
            Favorite.name == planet.name).values(name=request_body['name']))

        planet.name = request_body['name']
        planet.height = request_body['size']
        planet.weight = request_body['gravity']

        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Planet updated successfully"}), 200

@app.route('/planet/<id>', methods=['DELETE'])
def delete_planet_by_ID(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        planet = db.session.scalars(db.select(Planet).where(
            Planet.id == id)
        ).one()
        delete_fav = db.session.scalars(db.select(Favorite).where(
            Favorite.name == planet.name)
        ).one()

        active_user.favorites.remove(delete_fav)
        
        db.session.delete(delete_fav)
        db.session.delete(planet)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Planet deleted successfully"}), 200


@app.route("/favorite/planet/<id>", methods=["POST"])
def add_favorite_planet(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        planet = db.session.scalars(db.select(Planet).where(
            Planet.id == id)
        ).one()
        item = db.session.scalars(
            db.select(Item).where(Item.id == planet.item_id)
        ).one()

        new_fav_planet = Favorite(name=planet.name)
        active_user.favorites.append(new_fav_planet)
        item.favorites.append(new_fav_planet)

        db.session.add(new_fav_planet)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Favorite planet added successfully"}), 201


@app.route("/favorite/planet/<id>", methods=["DELETE"])
def delete_fav_planet_by_ID(id):
    try:
        active_user = db.session.scalars(
            db.select(User).where(User.is_active == True)).one()
        planet = db.session.scalars(db.select(Planet).where(
            Planet.id == id)
        ).one()
        delete_fav = db.session.scalars(db.select(Favorite).where(
            Favorite.name == planet.name)
        ).one()

        active_user.favorites.remove(delete_fav)

        db.session.delete(delete_fav)
        db.session.commit()
    except Exception as e:
        raise APIException(str(e), status_code=500)

    return jsonify({"msg": "Favorite planet deleted successfully"}), 200


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    with app.app_context():
        execute_sql_file("src/sql/sample_data.sql")
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
