from ..models.user import User
from ..extensions import db

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token


auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not data or not username or not email or not password:
        return jsonify({
            'status': False,
            'message': 'username and password are required!'
        }), 400

    if User.query.filter_by(username=username).first():
        return jsonify({
            'status': False,
            'message': 'user with this username already exist.'
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            'status': False,
            'message': 'user with this email already exist.'
        }), 400

    user = User(
        username=username,
        email = email
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({
        'status': True,
        'message': 'Account created successfully'
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    
    if not username:
        return jsonify({
            'status': False,
            'message': 'username is required!'
        }), 400

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        token = create_access_token(str(user.id))
        
        return jsonify({
            'status': True,
            'message': 'Account logged in successfully!',
            'data': {
                'token': token
            }
        }), 200

    return jsonify({
        'status': False,
        'message': 'Invalid credentials!'
    }), 401
