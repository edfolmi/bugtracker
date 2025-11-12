from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas.bug import bugs_schema, bug_schema

from .. import db
from ..models.bug import Bug


bugs_bp = Blueprint('bugs', __name__, url_prefix='/api/v1/bugs')

@bugs_bp.route('', methods=['POST'])
@jwt_required()
def create_bug():
    user_id = get_jwt_identity()
    raw_data = request.get_json()

    raw_data['user_id'] = user_id

    try:
        validated_data = bug_schema.load(raw_data) 

    except ValidationError as err:
        return jsonify({
            'status': False,
            'message': 'Input validation failed',
            'errors': err.messages
        }), 400

    bug = Bug(**validated_data)

    db.session.add(bug)
    db.session.commit()

    bug_data = bug_schema.dump(bug)

    return jsonify({
        'status': True,
        'message': 'Bug created successfully!',
        'data': bug_data
    }), 201


@bugs_bp.route('', methods=['GET'])
@jwt_required()
def list_bugs():
    user_id = get_jwt_identity()
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int) 
    per_page = request.args.get('per_page', 10, type=int)

    query = Bug.query.filter_by(user_id=user_id)

    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    bug_list = bugs_schema.dump(pagination.items)

    return jsonify({
        'status': True,
        'message': 'Bugs retrieved successfully',
        'data': bug_list,
        'meta': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total_pages': pagination.pages,
            'total_items': pagination.total,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    }), 200


@bugs_bp.route('/<int:bug_id>', methods=['GET'])
@jwt_required()
def get_bug(bug_id):
    user_id = get_jwt_identity()

    bug = Bug.query.filter_by(id=bug_id, user_id=user_id).one_or_404(
        description=f"Bug with ID {bug_id} not found."
    )

    bug_data = bug_schema.dump(bug)

    return jsonify({
        'status': True,
        'message': 'Bug details',
        'data': bug_data
    }), 200


@bugs_bp.route('/<int:bug_id>', methods=['PUT'])
@jwt_required()
def update_bug(bug_id):
    user_id = get_jwt_identity()

    bug = Bug.query.filter_by(id=bug_id, user_id=user_id).one_or_404(
        description=f"Bug with ID {bug_id} not found."
    )

    raw_data = request.get_json()

    try:
        validated_data = bug_schema.load(raw_data, partial=True)
        
    except ValidationError as err:
        return jsonify({
            'status': False,
            'message': 'Validation failed',
            'errors': err.messages
        }), 400

    for key, value in validated_data.items():
        setattr(bug, key, value)
        
    db.session.commit()

    bug_data = bug_schema.dump(bug)

    return jsonify({
        'status': True,
        'message': 'Bug updated successfully!',
        'data': bug_data
    }), 200


@bugs_bp.route('/<int:bug_id>', methods=['DELETE'])
@jwt_required()
def delete_bug(bug_id):
    user_id = get_jwt_identity()
    bug = Bug.query.filter_by(id=bug_id, user_id=user_id).first_or_404()

    db.session.delete(bug)
    db.session.commit()
    return jsonify({
            'status': True,
            'message': 'Bug deleted successfully!'
        }), 204


@bugs_bp.errorhandler(404)
def not_found(error):
    return jsonify({
            'status': False,
            'message': 'Bug not found!'
        }), 404
