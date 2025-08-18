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
from models import db, User, People, Planet, Favorite_planet, Favorite_people
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
MIGRATE = Migrate(app, db)
CORS(app)
setup_admin(app)

with app.app_context():
    db.create_all()

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

#voy a definir el usuario para las pruebas
def get_current_user():
    return User.query.get(3)

@app.route('/user', methods=['GET', 'POST'])
def handle_hello():
    if request.method == 'POST':
        user = User()
        email = request.json.get('email')
        if email is not None:
            existing_user = User.query.filter_by(email=email).first()
            if existing_user is not None:
                return "El correo ya existe", 400
        else:
            return  jsonify({"Alerta": "el email es requerido"})
        user.email = email
        user.password = request.json.get('password')
        user.nickname = request.json.get('nickname')
        user.is_active = True

        db.session.add(user)
        db.session.commit()

        return jsonify(user.serialize()), 200
    else:
        response_body = {
            "msg": "Hello, this is your GET /user response "
        }

        return jsonify(response_body), 200
    
@app.route('/user/<int:user_id>', methods=['PUT', 'DELETE', 'GET'])
def update_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({"mensaje": "el usuario no existe"}), 404
    if request.method == 'PUT':
        nickname = request.json.get('nickname')
        if not nickname:
            return jsonify({"mensaje": "el nick es requerido"}), 400

        user.nickname = nickname
        db.session.commit()

        return jsonify(user.serialize()), 200
    elif request.method == 'DELETE':
        db.session.delete(user)
        db.session.commit()

        return jsonify({"mensaje": "usuario eliminado con exito"}), 200
    
    else:
        return jsonify(user.serialize()), 200
    
@app.route('/users')
def get_all_users():
    users = User.query.all()
    users = list(map(lambda user: user.serialize(), users))

    return jsonify(users), 200

@app.route('/people', methods=['GET'])
def get_all_people():
    people = People.query.all()
    people = list(map(lambda people: people.serialize(), people))

    return jsonify(people), 200

@app.route('/people/<int:people_id>', methods=['GET'])
def get_people(people_id):
    people = People.query.get(people_id)
    if people is None:
        return jsonify({"mensaje": "el personaje no existe"}), 404
    else:
        return jsonify(people.serialize()), 200

@app.route('/planets', methods=['GET'])
def get_all_planets():
    planets = Planet.query.all()
    planets = list(map(lambda planets: planets.serialize(), planets))

    return jsonify(planets), 200

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planets(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({"mensaje": "el planeta no existe"}), 404
    else:
        return jsonify(planet.serialize()), 200
    
@app.route('/users/favorites', methods=['GET'])
def get_favorites():
    current_user = get_current_user()
    if not current_user:
        return jsonify({"mensaje": "no se encontro el usuario"}), 404
    fav_planets = [planet.serialize() for planet in current_user.favorite_planets]
    fav_peoples = [people.serialize() for people in current_user.favorite_peoples]
    return jsonify({
        "favorite_planets": fav_planets,
        "favorite_people": fav_peoples
    }), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({"mensaje": "usario no encontrado"}), 404
    
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"mensaje": "no se encontro el planeta"}), 404
    
    if planet in current_user.favorite_planets:
        return jsonify({"mensaje": "el planeta ya esta en favoritos"}), 400
    
    current_user.favorite_planets.append(planet)
    db.session.commit()
    return jsonify({"mensaje": "el planeta fue agregado con exito"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({"mensaje": "el usuario no se encontro"}), 404
    
    caracter = People.query.get(people_id)
    if not caracter:
        return jsonify({"mensaje": "el personaje no se encontro"}), 404
    
    if caracter in current_user.favorite_peoples:
        return jsonify({"mensaje": "el personaje ya esta en favoritos"}), 400
    
    current_user.favorite_peoples.append(caracter)
    db.session.commit()
    return jsonify({"mensaje": "personaje agregado a favoritos"}), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({"mensaje": "usuario no encontrado"}), 404
    
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"mensaje": "planeta no encontrado"}), 404
    
    if planet not in current_user.favorite_planets:
        return jsonify({"mensaje": "el planeta no esta en favoritos"}), 400
    
    current_user.favorite_planets.remove(planet)
    db.session.commit()
    return jsonify({"mensaje": "el planeta fue eliminado de favoritos"}), 200

@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(people_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({"mensaje": "usuario no encontrado"}), 404
    
    people = People.query.get(people_id)
    if not people:
        return jsonify({"mensaje": "personaje no encontrado"}), 404
    
    if people not in current_user.favorite_peoples:
        return jsonify({"mensaje": "el personaje no esta en favoritos"}), 400
    
    current_user.favorite_peoples.remove(people)
    db.session.commit()
    return jsonify({"mensaje": "el personaje fue elminado de favoritos"}), 200
    


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
