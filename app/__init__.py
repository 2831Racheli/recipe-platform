# מגדיר את פונקציית ה-Application Factory שבונה את האפליקציה מכל חלקיה.
# קובע את הגדרות הבסיס כמו נתיבי מסד הנתונים, מפתחות אבטחה ותיקיית העלאת הקבצים.
# אחראי על רישום הנתיבים (Blueprints) ויצירת טבלאות ה-DB באופן אוטומטי בהפעלה הראשונה.
import os
from flask import Flask
from .extensions import db
from .routes import main_bp


def create_app():
    app = Flask(__name__)
    basedir = os.path.abspath(os.path.dirname(__file__))

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, '..', 'recipes.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'my_secret_key_1234'
    app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'static', 'uploads')

    # חיבור ה-DB לאפליקציה (הפעלת הפונקציה המובנית בספרייה)
    db.init_app(app)
    app.register_blueprint(main_bp)

    with app.app_context():
        from .models import User, Recipe, IngredientEntry, Rating
        db.create_all()  # יצירת טבלאות

    return app