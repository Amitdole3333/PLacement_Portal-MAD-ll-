from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask import jsonify

def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            current_user = get_jwt_identity()
            if current_user.get('role') not in allowed_roles:
                return jsonify({"error": "Unauthorized access."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
