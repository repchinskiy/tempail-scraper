from flask import jsonify


def success_response(data=None, message="OK", status_code=200):
    payload = {
        "success": True,
        "message": message,
        "data": data if data is not None else {},
    }
    return jsonify(payload), status_code


def error_response(message="Error", status_code=500, details=None):
    payload = {
        "success": False,
        "message": message,
        "error": details if details is not None else {},
    }
    return jsonify(payload), status_code