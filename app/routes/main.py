from flask import Blueprint, request, jsonify


main_bp = Blueprint('main', __name__)

@main_bp.route('/', methods=['GET'])
def home():
    return jsonify({
        'status': True,
        'message': 'Welcome to BugTracker!'
    })
