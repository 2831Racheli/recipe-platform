# מכיל את כל נקודות הקצה (API) שאליהן הלקוח (Angular/Postman) פונה כדי לבצע פעולות.
# מטפל בלוגיקה של הרשמה, חיפוש חכם לפי רכיבים, ניהול בקשות מנהל ודירוגים.
# נחוץ כדי לקשר בין הקוד ה"מופשט" של השרת לבין הפעולות הממשיות שהמשתמש רוצה לבצע.
import json
from flask import Blueprint, request, jsonify, session, current_app, send_from_directory, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db
from .models import User, Recipe, IngredientEntry, Rating
from .decorators import login_required, admin_required
from .utils import process_and_save_image, generate_recipe_pdf

main_bp = Blueprint('main', __name__)

# --- הורדת מתכון ב-PDF ---
@main_bp.route('/recipes/<int:recipe_id>/pdf', methods=['GET'])
def download_recipe_pdf(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    pdf_io = generate_recipe_pdf(recipe)
    return send_file(
        pdf_io,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"{recipe.title}.pdf"
    )

# --- הרשמה, התחברות והתנתקות ---
@main_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({'error': 'Email exists'}), 409
    new_user = User(email=data.get('email'), password=generate_password_hash(data.get('password')),
                    name=data.get('name'))
    new_user.save()
    return jsonify({'message': 'Registered successfully!'}), 201

@main_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get('email')).first()
    if user and check_password_hash(user.password, data.get('password')):
        session['user_id'] = user.id
        session['user_role'] = user.role
        return jsonify({'message': 'Login successful'}), 200
    return jsonify({'error': 'Invalid credentials'}), 401

@main_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200

# --- הוספת מתכון חדש ---
@main_bp.route('/recipes', methods=['POST'])
@login_required
def add_recipe():
    user = User.query.get(session.get('user_id'))
    if user.role != 'Admin' and not user.is_approved_uploader:
        return jsonify({'error': 'Permission denied. You must be an approved uploader.'}), 403

    title = request.form.get('title')
    instructions = request.form.get('instructions')
    recipe_type = request.form.get('recipe_type')
    prep_time = request.form.get('prep_time', type=int)
    difficulty = request.form.get('difficulty')
    image_file = request.files.get('image')

    if not title or not instructions:
        return jsonify({'error': 'Missing title or instructions'}), 400

    new_recipe = Recipe(
        title=title,
        instructions=instructions,
        recipe_type=recipe_type,
        prep_time=prep_time,
        difficulty=difficulty,
        user_id=user.id
    )

    try:
        db.session.add(new_recipe)
        db.session.flush()

        if image_file:
            original_path, variations = process_and_save_image(image_file, new_recipe.id)
            if original_path is None:
                db.session.rollback()
                return jsonify({'error': 'Invalid image format.'}), 400
            new_recipe.image_path = original_path
            new_recipe.variation_paths = json.dumps(variations)

        ingredients_json = request.form.get('ingredients')
        if ingredients_json:
            items = json.loads(ingredients_json)
            for item in items:
                new_recipe.ingredients.append(IngredientEntry(
                    product=item['product'], amount=item['amount'], unit=item['unit']
                ))

        db.session.commit()
        return jsonify({'message': 'Recipe created successfully!', 'id': new_recipe.id}), 201
    except Exception as e:
        print("Error found:", e)
        db.session.rollback()
        return jsonify({'error': 'An internal error occurred'}), 500

# --- הצגת כל המתכונים (כולל סינונים ומיונים) ---
@main_bp.route('/recipes', methods=['GET'])
def get_all_recipes():
    """
    מחזירה רשימה של כל המתכונים.
    תומכת בסינון אופציונלי לפי סוג (כשרות), קושי ושם, ובמיון לפי זמן, כותרת או דירוג.
    """
    query = Recipe.query

    # סינונים אופציונליים מה-Query Parameters
    recipe_type = request.args.get('type')      # חלבי/בשרי/פרווה
    difficulty = request.args.get('difficulty') # קל/בינוני/קשה
    title = request.args.get('title')           # חיפוש לפי שם המתכון

    if recipe_type:
        query = query.filter(Recipe.recipe_type == recipe_type)
    if difficulty:
        query = query.filter(Recipe.difficulty == difficulty)
    if title:
        query = query.filter(Recipe.title.contains(title))

    # מיונים
    sort_by = request.args.get('sort')
    if sort_by == 'time':
        query = query.order_by(Recipe.prep_time.asc())
    elif sort_by == 'title':
        query = query.order_by(Recipe.title.asc())

    recipes = query.all()
    output = []
    for recipe in recipes:
        ratings = [r.score for r in recipe.ratings]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        ingredients = [{'product': i.product, 'amount': i.amount, 'unit': i.unit} for i in recipe.ingredients]
        output.append({
            'id': recipe.id,
            'title': recipe.title,
            'prep_time': recipe.prep_time,
            'difficulty': recipe.difficulty,
            'recipe_type': recipe.recipe_type,
            'avg_rating': round(avg_rating, 1),
            'image_path': recipe.image_path,
            'ingredients': ingredients
        })

    # מיון לפי דירוג (מבוצע על הרשימה המעובדת כי הדירוג מחושב ב-Python)
    if sort_by == 'rating':
        output.sort(key=lambda x: x['avg_rating'], reverse=True)

    return jsonify({'recipes': output}), 200

# --- הצגת מתכון בודד ---
@main_bp.route('/recipes/<int:recipe_id>', methods=['GET'])
def get_single_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    ratings = [r.score for r in recipe.ratings]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    ingredients = [{'product': i.product, 'amount': i.amount, 'unit': i.unit} for i in recipe.ingredients]

    return jsonify({
        'id': recipe.id,
        'title': recipe.title,
        'instructions': recipe.instructions,
        'recipe_type': recipe.recipe_type,
        'prep_time': recipe.prep_time,
        'difficulty': recipe.difficulty,
        'avg_rating': round(avg_rating, 1),
        'image_path': recipe.image_path,
        'variation_paths': json.loads(recipe.variation_paths) if recipe.variation_paths else [],
        'ingredients': ingredients
    }), 200

# --- דירוג מתכון ---
@main_bp.route('/recipes/<int:recipe_id>/rate', methods=['POST'])
@login_required
def rate_recipe(recipe_id):
    data = request.get_json()
    score = data.get('score')
    user_id = session.get('user_id')
    if not score or not (1 <= score <= 5):
        return jsonify({'error': 'Score must be 1-5'}), 400
    existing = Rating.query.filter_by(user_id=user_id, recipe_id=recipe_id).first()
    if existing:
        existing.score = score
    else:
        new_rating = Rating(score=score, user_id=user_id, recipe_id=recipe_id)
        db.session.add(new_rating)
    db.session.commit()
    return jsonify({'message': 'Rating updated!'}), 200

# --- חיפוש מתקדם לפי רכיבים (אלגוריתם ה-Matching) ---
@main_bp.route('/recipes/match-by-ingredients', methods=['POST'])
def match_recipes():
    data = request.get_json()
    user_ingredients_set = set(data.get('ingredients', []))
    results = []
    for recipe in Recipe.query.all():
        # יצירת Set מרכיבי המתכון הנוכחי (שליפת שמות המוצרים בלבד)
        recipe_products_set = set([item.product for item in recipe.ingredients])
        if not recipe_products_set: continue
        #  פעולת ה-& (חיתוך) - מוצאת רק את הרכיבים שקיימים בשתי הקבוצות
        common = user_ingredients_set & recipe_products_set
        score = (len(common) / len(recipe_products_set)) * 100
        if score >= 20:
            results.append({
                'id': recipe.id,
                'title': recipe.title,
                'score': round(score, 1),
                'image_path': recipe.image_path
            })
    results.sort(key=lambda x: x['score'], reverse=True)
    return jsonify(results), 200

# --- ניהול הרשאות ומשתמשים ---
@main_bp.route('/user/request-uploader', methods=['PATCH'])
@login_required
#בקשת_הרשאת_מעלה_אתר
def request_uploader_permission():
    user = User.query.get(session.get('user_id'))
    user.requested_uploader_status = True
    user.save()
    return jsonify({'message': 'Request submitted successfully'}), 200

@main_bp.route('/admin/pending-users', methods=['GET'])
@admin_required
#קבלת משתמשים ממתינים
def get_pending_users():
    pending = User.query.filter_by(requested_uploader_status=True, is_approved_uploader=False).all()
    return jsonify([{'id': u.id, 'name': u.name, 'email': u.email} for u in pending]), 200

@main_bp.route('/admin/approve-user/<int:user_id>', methods=['PATCH'])
@admin_required
# לאשר משתמש שיכול להעלות
def approve_user(user_id):
    u = User.query.get(user_id)
    if u:
        u.is_approved_uploader = True
        u.requested_uploader_status = False
        u.save()
        return jsonify({'message': 'User approved as uploader'}), 200
    return jsonify({'error': 'User not found'}), 404

@main_bp.route('/admin/recipes/<int:recipe_id>', methods=['DELETE'])
@admin_required
#למחוק מתכון
def delete_recipe(recipe_id):
    r = Recipe.query.get(recipe_id)
    if r:
        db.session.delete(r)
        db.session.commit()
    return jsonify({'message': 'Recipe deleted'}), 200

# --- הגשת תמונות ---
@main_bp.route('/images/<path:filename>', methods=['GET'])
def get_image(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)