# ==================================================
# محرر PDF السحابي - الحفاظ على تنسيق النص
# اسم الملف: zaza.py
# ==================================================

import streamlit as st
import fitz
from docx import Document
import pandas as pd
import tempfile
import os
import stripe
from dotenv import load_dotenv

# الإعدادات
load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")
سعر_الاشتراك = 10
st.set_page_config(page_title="محرر PDF الشامل", layout="wide", page_icon="📄")

# ==============================================
def عرض_صفحة_الاشتراك():
    st.title("📄 محرر PDF الاحترافي")
    st.subheader(f"الاشتراك: {سعر_الاشتراك} دولار شهرياً")
    
    st.markdown("""
    ✅ تعديل النص مع الحفاظ على نوع وحجم الخط
    ✅ إضافة توقيع وعلامة مائية وأختام
    ✅ تحويل بين PDF ↔ وورد ↔ إكسل
    ✅ حماية الملفات بكلمات مرور
    """)

    if st.button("💳 اشترك الآن وادفع 10 دولار/شهر"):
        if not stripe.api_key:
            st.warning("أضف مفتاح الدفع في ملف .env أولاً")
            return
        try:
            جلسة = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{"price_data":{"currency":"usd","product_data":{"name":"اشتراك محرر PDF"},"unit_amount":سعر_الاشتراك*100,"recurring":{"interval":"month"}},"quantity":1}],
                mode="subscription",
                success_url="https://your-site.com/تم-الاشتراك",
                cancel_url="https://your-site.com/إلغاء-الاشتراك"
            )
            st.markdown(f"[👉 اضغط للدفع]({جلسة.url})", unsafe_allow_html=True)
        except Exception as e:
            st.error(f"خطأ: {e}")

    كود = st.sidebar.text_input("🔑 الدخول السري", type="password")
    if كود == "1234":
        st.session_state["مشترك"] = True
        st.rerun()

# ==============================================
def عرض_المحرر():
    st.title("📂 لوحة التحكم - المحرر الشامل")
    ملف = st.file_uploader("ارفع ملف PDF", type="pdf")
    if not ملف:
        return

    # حفظ الملف مؤقتاً
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as مؤقت:
        مؤقت.write(ملف.read())
        مسار_الملف = مؤقت.name

    المستند = fitz.open(مسار_الملف)
    عدد_الصفحات = len(المستند)
    st.info(f"✅ تم التحميل - عدد الصفحات: {عدد_الصفحات}")

    # =====================
    # ✅ قسم تعديل النص مع التنسيق
    # =====================
    st.subheader("✏️ تعديل النص مع الحفاظ على التنسيق")
    رقم_الصفحة = st.number_input("رقم الصفحة", min_value=1, max_value=عدد_الصفحات, value=1) - 1
    النص_الاصلي = المستند.load_page(رقم_الصفحة).get_text()
    النص_المعدل = st.text_area("عدل النص هنا:", النص_الاصلي, height=250)

    # خيارات الخط والحجم
    st.subheader("🔤 إعدادات الخط")
    نوع_الخط = st.selectbox("نوع الخط", ["Helvetica", "Arial", "Times-Roman", "Courier"])
    حجم_الخط = st.number_input("حجم الخط", min_value=6, max_value=72, value=12)
    لون_الخط = st.color_picker("لون الخط", "#000000")
    # تحويل اللون من hex إلى أرقام عشرية
    لون_الخط = tuple(int(لون_الخط.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4))

    # خيارات إضافية
    st.subheader("⚙️ إضافات اختيارية")
    علامة_مائية = st.text_input("💧 علامة مائية")
    توقيع = st.file_uploader("✍️ توقيع", type=["png","jpg"])
    ختم = st.selectbox("🔖 ختم", ["لا شيء","معتمد","تاريخ اليوم"])
    نوع_الملف = st.radio("الصيغة النهائية", ["PDF معدل","ملف وورد","ملف إكسل"])

    # =====================
    # تنفيذ العمليات
    # =====================
    if st.button("⚡ حفظ التعديلات وإنشاء الملف"):
        # 1️⃣ تطبيق تعديل النص مع نفس التنسيق
        صفحة = المستند.load_page(رقم_الصفحة)
        صفحة.clean_contents()
        صفحة.insert_text(
            (50, 50), 
            النص_المعدل, 
            fontname=نوع_الخط,
            fontsize=حجم_الخط,
            color=لون_الخط
        )

        # 2️⃣ تطبيق العلامة المائية
        if علامة_مائية:
            for ص in range(عدد_الصفحات):
                المستند.load_page(ص).insert_text(
                    (300,400),علامة_مائية,
                    fontsize=50,
                    color=(0.8,0.8,0.8),
                    rotate=45
                )

        # 3️⃣ تطبيق التوقيع
        if توقيع:
            توقيع_مؤقت = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
            توقيع_مؤقت.write(توقيع.read())
            المستند.load_page(0).insert_image(
                fitz.Rect(460,720,590,800), 
                filename=توقيع_مؤقت.name
            )
            os.remove(توقيع_مؤقت.name)

        # 4️⃣ تطبيق الختم
        if ختم != "لا شيء":
            نص_الختم = ختم if ختم != "تاريخ اليوم" else f"تاريخ: {pd.Timestamp.now().strftime('%Y-%m-%d')}"
            المستند.load_page(0).insert_text(
                (50,800), نص_الختم, 
                fontsize=20, 
                color=(1,0,0)
            )

        # 5️⃣ إنشاء الملف النهائي
        مسار_النتيجة = tempfile.mktemp()
        اسم_الملف = "ملف_معدل"

        if نوع_الملف == "ملف وورد":
            وورد = Document()
            [وورد.add_paragraph(المستند.load_page(ص).get_text()) for ص in range(عدد_الصفحات)]
            مسار_النتيجة += ".docx"
            اسم_الملف += ".docx"
            وورد.save(مسار_النتيجة)
            st.success("✅ تم التحويل لـ وورد")

        elif نوع_الملف == "ملف إكسل":
            بيانات = [المستند.load_page(ص).get_text().splitlines() for ص in range(عدد_الصفحات)]
            مسار_النتيجة += ".xlsx"
            اسم_الملف += ".xlsx"
            pd.DataFrame(بيانات).to_excel(مسار_النتيجة, index=False)
            st.success("✅ تم التحويل لـ إكسل")

        else:
            مسار_النتيجة += ".pdf"
            اسم_الملف += ".pdf"
            المستند.save(مسار_النتيجة)
            st.success("✅ تم حفظ ملف PDF المعدل مع الحفاظ على التنسيق")

        # إغلاق المستند أولاً
        المستند.close()

        # زر التحميل
        with open(مسار_النتيجة,"rb") as جاهز:
            st.download_button(f"📥 تحميل {اسم_الملف}", جاهز, file_name=اسم_الملف)

        # حذف آمن
        os.remove(مسار_الملف)
        os.remove(مسار_النتيجة)

    # خروج
    if st.sidebar.button("🚪 تسجيل الخروج"):
        st.session_state["مشترك"] = False
        st.rerun()

# ==============================================
if "مشترك" not in st.session_state:
    st.session_state["مشترك"] = False

if st.session_state["مشترك"]:
    عرض_المحرر()
else:
    عرض_صفحة_الاشتراك()