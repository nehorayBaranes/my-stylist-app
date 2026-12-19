import streamlit as st
from google import genai
from PIL import Image

st.set_page_config(
    page_title="הסטייליסטית האישית",
    page_icon="👕",
    layout="centered"
)

st.markdown(
    """
    <style>
    .hero-box {
        padding: 16px 18px;
        border-radius: 16px;
        background: #faf7f5;
        border: 1px solid #ece3de;
        margin-bottom: 14px;
    }
    .stButton > button {
        height: 3.4em;
        border-radius: 14px;
        font-size: 1.05rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("👕 הסטייליסטית האישית שלך")
st.markdown(
    '<div class="hero-box">בחרי איך נוח לך להעלות את הבגדים עכשיו — וקבלי תשובה מהירה לבוקר, ולמטה הסבר ללמידה כשיתפנה זמן.</div>',
    unsafe_allow_html=True
)

# קריאת המפתח מ-Secrets (עם נפילה לשדה צדדי רק אם שכחת להגדיר)
api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    st.sidebar.header("הגדרות")
    api_key = st.sidebar.text_input("הכנס מפתח Google Gemini API:", type="password")

if not api_key:
    st.warning("לא הוגדר מפתח ב-Secrets. הוסף GEMINI_API_KEY בהגדרות האפליקציה ב-Streamlit Cloud.")
    st.stop()

if "input_mode" not in st.session_state:
    st.session_state.input_mode = None

col1, col2 = st.columns(2)
with col1:
    if st.button("📷 צילום עכשיו", use_container_width=True):
        st.session_state.input_mode = "camera"
with col2:
    if st.button("🖼️ העלאה מהגלריה", use_container_width=True):
        st.session_state.input_mode = "upload"

image = None

if st.session_state.input_mode == "camera":
    camera_file = st.camera_input("צלמי את הבגדים:")
    if camera_file is not None:
        image = Image.open(camera_file)
        st.image(image, caption="התמונה שצולמה", use_container_width=True)
elif st.session_state.input_mode == "upload":
    uploaded_file = st.file_uploader("בחרי תמונה מהגלריה:", type=["jpg", "jpeg", "png", "webp"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="הבגדים שנבחרו", use_container_width=True)

if image is not None:
    if st.button("נתחי לי את ההופעה ✨", type="primary", use_container_width=True):
        with st.spinner("הסטייליסטית בודקת את השילוב..."):
            prompt = """
            אתה סטייליסט אישי דיגיטלי אמפתי, חיובי, מעודד ומקצועי.
            עזור למשתמשת להתאים בגדים (צבעים, טקסטורות וסגנון אחד לשני) מתוך התמונה.
            שמור על טון חם ומכיל, ואל תתייחס למבנה גוף בשום צורה.

            חלק את התשובה לשני חלקים ברורים:
            1. השורה התחתונה (לבוקר המהיר): חיזוק חיובי, ציון התאמה קצר, ו-1-2 טיפים פרקטיים לשדרוג מיידי.
            2. למה זה עובד? (להעשרה אחר כך): הסבר קצר על מעגל הצבעים, איזון גזרות או כללי סגנון.
            """
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[prompt, image],
                )
                st.markdown("---")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"אירעה שגיאה בניתוח התמונה: {e}")
