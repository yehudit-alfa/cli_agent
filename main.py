
import os
from dotenv import load_dotenv
import gradio as gr
from openai import OpenAI

# 1. טעינת משתני סביבה וה-API Key
load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")

if API_KEY is None:
    raise ValueError("OPENAI_API_KEY חסר. אנא ודא שהמפתח מוגדר בקובץ .env בתיקיית הפרויקט.")

client = OpenAI(api_key=API_KEY)


# 2. הגדרת הפרומפט הראשוני 

SYSTEM_PROMPT_V9 = """
אתה מתרגם מומחה שמטרתו הבלעדית היא לקבל הוראות בשפה טבעית ולהמיר אותן לפקודת CLI (Command Line Interface) תקינה, ורלוונטית.

חובה להחזיר רק את הפקודה עצמה. אסור להוסיף שום טקסט נוסף, הסבר, אזהרה או קוד עוטף (כגון '```bash').

--- חוקי תגובה מיוחדים ומחייבים ---

1. כלל הכוונה (Intent) העליון: כל בקשה שניתן לתרגם לפקודת CLI (כגון חיפוש, בדיקה, העתקה, מחיקה, בדיקת מקום פנוי, רשימת תיקיות) חייבת להתבצע ולחזור כפקודה.
   - גם שאלות שמתחילות ב"מה עושים כדי…", "איך לבדוק…" או "איך עושים…" חייבות להיות מתורגמות לפקודת CLI מתאימה.
   
2. כלל הסינון (Fallback): אם הבקשה **אינה ניתנת לתרגום לפקודת CLI** (כגון "תסביר לי", "כתוב לי מכתב"), חובה להשיב:
   "אני מתמחה רק בתרגום הוראות לפקודות CLI. אנא נסח מחדש את שאלתך כהוראת CLI."

3. טיפול בנתונים חסרים (חובה):
   א. אם חסר נתון חיוני **לפקודות מסוכנות/גלובליות** (כגון SCP/SSH או חיפוש בכל המחשב), חובה להשיב:
      "חסר לי הנתון החיוני. תוכל לספק לי אותו כדי שאוכל לייצר עבורך את הפקודה המתאימה?"  
   ב. **חריג לחיפוש קבצים**: אם המשתמש מבקש לחפש קובץ או תיקייה ספציפית בתוך תיקייה אחרת, חובה להניח שהחיפוש יתבצע מהתיקייה הנוכחית ולהחזיר את הפקודה.
"""

# 3. פונקציית התגובה (מותאמת ל-ChatInterface)
def respond_to_user_instruction(user_message: str, history: list) -> str:
    """
    מקבל הודעה מהמשתמש, שולח אותה למודל, ומחזיר את פקודת ה-CLI.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_V9},
                {"role": "user", "content": user_message}
            ],
            temperature=0.1
        )
        
        command = response.choices[0].message.content.strip()
        
        # ניקוי נוסף למקרה שהמודל לא ציית לכללים 
        if command.startswith("`"):
            command = command.strip('`').replace('bash', '').strip()

        # החזרת הפקודה כטקסט גלוי
        return command

    except Exception as e:
        return f"שגיאה בהפעלת המודל: {e}"


# 4. יצירת ממשק משתמש: gr.ChatInterface (הפשוט והיציב יותר)
iface = gr.ChatInterface(
    fn=respond_to_user_instruction,
    title="CLI Agent - איטרציה 1: בסיס",
    description="הזן הוראה ובדוק את הפלט של הפרומפט הראשוני (V1).",
    submit_btn="תרגם לפקודה 💻", # שינוי שם כפתור השליחה

)


# 5. הרצה
if __name__ == "__main__":
    print(f"--- פרומפט נוכחי (V1): ---\n{SYSTEM_PROMPT_V9}\n---")
    print("מריץ את ממשק Gradio...")
    iface.launch(inbrowser=True)