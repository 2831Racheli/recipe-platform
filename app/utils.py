# מכיל פונקציות עזר לביצוע משימות טכניות מורכבות שאינן קשורות ישירות לניהול ה-DB.
# אחראי על עיבוד תמונה מקורית ל-3 וריאציות שונות (שחור-לבן, טשטוש וסיבוב) בעזרת Pillow.
# מייצר את קובץ ה-PDF המעוצב של המתכון תוך שילוב נתונים דינמיים והוראות הכנה.
import os
import uuid
import io
from PIL import Image, ImageFilter
from flask import current_app
from weasyprint import HTML
from pypdf import PdfReader, PdfWriter


# --- פונקציה 1: עיבוד ושמירת תמונות ---
def process_and_save_image(image_file, recipe_id):
    """ מעבדת תמונה ויוצרת 3 וריאציות כפי שנדרש באפיון """
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    if not image_file or not allowed_file(image_file.filename):
        return None, []
    # משמש ליצירת שמות קבצים ייחודיים uuid.uuid4().
    #זה מונע מצב שבו שני משתמשים מעלים תמונה בשם my_cake.jpg ואחד דורס את השני
    filename = str(uuid.uuid4())
    ext = image_file.filename.rsplit('.', 1)[1].lower()
    recipe_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'recipes', str(recipe_id))

    if not os.path.exists(recipe_folder):
        os.makedirs(recipe_folder)

    original_path = os.path.join(recipe_folder, f"{filename}.{ext}")
    image_file.save(original_path)

    variations = []
    try:
        with Image.open(original_path) as img:
            bw_name = f"{filename}_bw.{ext}";
            img.convert('L').save(os.path.join(recipe_folder, bw_name))
            variations.append(f"/images/recipes/{recipe_id}/{bw_name}")
            blur_name = f"{filename}_blur.{ext}";
            img.filter(ImageFilter.BLUR).save(os.path.join(recipe_folder, blur_name))
            variations.append(f"/images/recipes/{recipe_id}/{blur_name}")
            rotate_name = f"{filename}_rotate.{ext}";
            img.rotate(90).save(os.path.join(recipe_folder, rotate_name))
            variations.append(f"/images/recipes/{recipe_id}/{rotate_name}")
    except Exception as e:
        print(f"Error: {e}")
    return f"/images/recipes/{recipe_id}/{filename}.{ext}", variations


# --- פונקציה 2: ייצור PDF המשלב את כל הפרטים במיקום גבוה ---
def generate_recipe_pdf(recipe):
    """ מייצרת PDF עם כל הנתונים (חלבי, זמן, קושי) במיקום גבוה יותר """

#ספריית WeasyPrint – הפיכת עיצוב (HTML/CSS) ל-PDF
# ספרייה שמאפשרת לי לעצב את המתכון כאילו הוא דף אינטרנט, ולהפוך אותו לקובץ PDF. היא תומכת בעיצובים מתקדמים.
    #בתחילה השתמשתי בספריית ReportLab וכשעברתי לעיצוב מתקדם לא הסתדר עם העברית-עברתי לFPDF וגם בו לא עבד ולכן עברתי לספריה הזאת שנותנת גמישות עיצובית...
    html_content = f"""
    <html>
    <head>
        <style>
            @page {{ size: A4; margin: 0; }}
            body {{
                margin: 0; padding: 0;
                font-family: 'Comix No2 CLM', sans-serif;
                direction: rtl;
                background: transparent;
                width: 210mm; height: 297mm;
                color: #3d2b1f;
            }}
            .main-container {{
                position: absolute;
                top: 60mm; /* העלינו חזרה למיקום הגבוה שאהבת */
                left: 35mm;
                width: 140mm;
                text-align: center;
            }}
            .english-header {{
                font-family: 'Forte', cursive, sans-serif;
                font-size: 26px;
                color: #d35400;
                margin-bottom: 2px;
                direction: ltr;
            }}
            .recipe-title {{
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 8px;
                display: block;
            }}
            /* שורת המידע שביקשת (חלבי, זמן הכנה וכו') */
            .meta-info-bar {{
                font-size: 14px;
                color: #7a944d;
                border-top: 1px solid #c5d9a5;
                border-bottom: 1px solid #c5d9a5;
                padding: 5px 0;
                margin-bottom: 20px;
                display: block;
                text-align: center;
            }}
            .recipe-details {{
                text-align: right;
                font-size: 14px;
                line-height: 1.5;
            }}
            .section-label {{ font-weight: bold; color: #d35400; margin-top: 15px; display: block; }}
            .footer-note {{
                position: absolute;
                bottom: 25mm; left: 0; right: 0;
                text-align: center;
                font-size: 12px;
                color: #888;
                font-style: Forte;
            }}
        </style>
    </head>
    <body>
        <div class="main-container">
            <div class="english-header">My Special Recipe</div>
            <div class="recipe-title">{recipe.title}</div>

            <div class="meta-info-bar">
                <span>🕒 {recipe.prep_time} דקות</span> | 
                <span>📊 {recipe.difficulty}</span> | 
                <span>🥛 {recipe.recipe_type}</span>
            </div>

            <div class="recipe-details">
                <span class="section-label">רכיבים:</span>
                {''.join([f'<div>• {i.amount} {i.unit} {i.product}</div>' for i in recipe.ingredients])}

                <span class="section-label">אופן ההכנה:</span>
                <div style="text-align: justify;">
                    {recipe.instructions.replace('\\n', '<br>')}
                </div>
            </div>
        </div>
        <div class="footer-note">כל הזכויות שמורות &copy; מרחלי באהבה</div>
    </body>
    </html>
    """

    # יצירת ה-PDF והמיזוג עם המסגרת
    text_pdf_bytes = HTML(string=html_content).write_pdf()
    # משמשת כ"זיכרון זמני". במקום לשמור כל שלב בייצור ה-PDF כקובץ על הדיסק (מה שמאט את המערכת), io.BytesIO
    #אני שומרת אותו בתוך ה-RAM של השרת ומשם שולחת למשתמש.
    text_reader = PdfReader(io.BytesIO(text_pdf_bytes))
    text_page = text_reader.pages[0]
    #אני פותחת את ה-PDF של הטקסט (שיצרתי עם WeasyPrint) ואת ה-PDF של המסגרת, וממזגת ביניהם דף על דף.merge_page.
    frame_path = os.path.join(current_app.root_path, 'static', 'frame.pdf')
    if os.path.exists(frame_path):
        frame_reader = PdfReader(frame_path)
        base_page = frame_reader.pages[0]
        base_page.merge_page(text_page)
        writer = PdfWriter();
        writer.add_page(base_page)
        output = io.BytesIO();
        writer.write(output);
        output.seek(0)
        return output
    return io.BytesIO(text_pdf_bytes)