from flask import Blueprint, jsonify, request
from models import User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

engine = create_engine('sqlite:///mars_explorer.db')
Session = sessionmaker(bind=engine)
user_bp = Blueprint('user_api', __name__, url_prefix='/api/users')

@user_bp.route('/', methods=['GET'])
def get_users():
    s = Session()
    users = s.query(User).all()
    res = [{
        'id': u.id,
        'surname': u.surname,
        'name': u.name,
        'age': u.age,
        'position': u.position,
        'speciality': u.speciality,
        'address': u.address,
        'email': u.email,
        'city_from': u.city_from
    } for u in users]
    s.close()
    return jsonify(res)

@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    s = Session()
    u = s.query(User).filter(User.id == user_id).first()
    s.close()
    if not u:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({
        'id': u.id,
        'surname': u.surname,
        'name': u.name,
        'age': u.age,
        'position': u.position,
        'speciality': u.speciality,
        'address': u.address,
        'email': u.email,
        'city_from': u.city_from
    })

@user_bp.route('/', methods=['POST'])
def add_user():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Empty request'}), 400
    s = Session()
    try:
        u = User(
            surname=data['surname'],
            name=data['name'],
            age=data['age'],
            position=data['position'],
            speciality=data['speciality'],
            address=data['address'],
            email=data['email'],
            city_from=data.get('city_from', ''),
            hashed_password='dummy'
        )
        s.add(u)
        s.commit()
        s.close()
        return jsonify({'success': 'OK'}), 201
    except KeyError as e:
        s.close()
        return jsonify({'error': f'Missing field: {str(e)}'}), 400

@user_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    s = Session()
    u = s.query(User).filter(User.id == user_id).first()
    if not u:
        s.close()
        return jsonify({'error': 'Not found'}), 404
    s.delete(u)
    s.commit()
    s.close()
    return jsonify({'success': 'OK'})

@user_bp.route('/<int:user_id>', methods=['PUT'])
def edit_user(user_id):
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Empty request'}), 400
    s = Session()
    u = s.query(User).filter(User.id == user_id).first()
    if not u:
        s.close()
        return jsonify({'error': 'Not found'}), 404
    try:
        for field in ['surname', 'name', 'age', 'position', 'speciality', 'address', 'email', 'city_from']:
            if field in data:
                setattr(u, field, data[field])
        s.commit()
        s.close()
        return jsonify({'success': 'OK'})
    except Exception:
        s.rollback()
        s.close()
        return jsonify({'error': 'Invalid data'}), 400