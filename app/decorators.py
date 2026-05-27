#עמוד של דקורטורים- כלומר הרשאות גישה
#כשנרצה להגביל בפונקציה את הניגשים אליה נשים @ ושם הדקורטור
from flask import session, jsonify
from functools import wraps

# דקורטור 1: חוסם גישה אם המשתמש לא מחובר
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # בדיקה האם המפתח 'user_id' קיים בזיכרון השרת
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required (Login first!)'}), 401
        return f(*args, **kwargs)
    return decorated_function

# דקורטור 2: חוסם גישה אם המשתמש אינו מנהל
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        # בדיקת תפקיד מתוך הסשן
        if session.get('user_role') != 'Admin':
            return jsonify({'error': 'Admin access only!'}), 403
        return f(*args, **kwargs)
    return decorated_function