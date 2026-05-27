# מגדיר את כל טבלאות המערכת (משתמשים, מתכונים, רכיבים ודירוגים) בעזרת גישת ה-ORM.
# מכיל את ה- המוריש לכולם את מזהה ה-ID ואת מתודת השמירה המהירה .BaseModelsave()
# קובע את הקשרים הלוגיים בין הישויות (כמו קשר בין מתכון לרשימת הרכיבים שלו).
from .extensions import db # ייבוא אובייקט ה-db לצורך הגדרת המודלים

# מחלקה זו משמשת כבסיס לכל שאר המודלים ומכילה פונקציית שמירה גנרית
class BaseModel(db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)

    def save(self): # מתודה לשמירה מהירה של האובייקט ב-db
        db.session.add(self) # הוספת האובייקט הנוכחי לסשן של מסד הנתונים
        db.session.commit() # ביצוע שמירה פיזית (Commit) במסד הנתונים

# ייצוג של משתמש במערכת (מנהל, מעלה מתכונים או קורא)
class User(BaseModel):
    __tablename__ = 'users'
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='Reader') # תפקיד המשתמש במערכת
    is_approved_uploader = db.Column(db.Boolean, default=False) # האם המנהל אישר לו להעלות
    requested_uploader_status = db.Column(db.Boolean, default=False) # האם המשתמש ביקש להיות מעלה כך אני אוכל לעשות למנהל תור של כאלה שרוצים להעלות...
    ratings_given = db.relationship('Rating', backref='user', lazy=True) # קשר לדירוגים שהמשתמש ביצע

# ייצוג של מתכון במערכת כולל פרטי ההכנה שלו
class Recipe(BaseModel):
    __tablename__ = 'recipes'
    title = db.Column(db.String(100), nullable=False)
    instructions = db.Column(db.Text, nullable=False)
    recipe_type = db.Column(db.String(20)) # סוג המתכון (בשרי, חלבי וכו')
    prep_time = db.Column(db.Integer)
    difficulty = db.Column(db.String(20))
    image_path = db.Column(db.String(200)) # נתיב הקובץ של התמונה הראשית
    variation_paths = db.Column(db.Text) #  נתיבי התמונות המעובדות בפורמט JSON כך יותר קל לצד לקוח להתנהל איתם
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False) # מזהה המשתמש שהעלה
    ingredients = db.relationship('IngredientEntry', backref='recipe', lazy=True, cascade="all, delete-orphan")
    ratings = db.relationship('Rating', backref='recipe', lazy=True, cascade="all, delete-orphan") # רשימת דירוגים

# ייצוג של דירוג כוכבים שניתן למתכון
class Rating(BaseModel):
    __tablename__ = 'ratings'
    score = db.Column(db.Integer, nullable=False) # הציון שניתן (1-5)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False) # המתכון המדורג

# ייצוג של מוצר בודד בתוך רשימת הרכיבים של מתכון
class IngredientEntry(BaseModel): # ירושה מה-BaseModel
    __tablename__ = 'ingredients' # שם הטבלה ב-db
    product = db.Column(db.String(100), nullable=False) # שם המוצר
    amount = db.Column(db.Float, nullable=False) # כמות המוצר
    unit = db.Column(db.String(20), nullable=False) # יחידת מידה
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False) # שיוך למתכון