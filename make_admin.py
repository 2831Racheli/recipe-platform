#התלבטתי מה עדיף, אם להגדיר מראש מנהל וסיסמא
#והחלטתי שאם יש קובץ שמגדיר את המנהל יהיה יותר קל אם יתחלף המנהל לשנות אותו
#לכן יש את העמוד הזה שמגדיר מי המנהל
from app import create_app
from app.extensions import db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    email = 'admin@test.com'
    admin_user = User.query.filter_by(email=email).first()

    if not admin_user:
        # יצירת משתמש חדש אם לא קיים
        admin_user = User(
            email=email,
            name='Big Boss Admin'
        )
        db.session.add(admin_user)
        print("Created new admin user.")

    # עדכון סיסמה בכל מקרה (כדי להיות בטוחים)
    admin_user.password = generate_password_hash('123')

    # עדכון תפקיד והרשאות
    admin_user.role = 'Admin'
    admin_user.is_approved_uploader = True

    admin_user.save()
    print(f"Success: {email} updated with password '123' and Admin role!")