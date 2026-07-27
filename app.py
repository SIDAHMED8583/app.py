# ==================================================
# محرر PDF السحابي - بدون نظام دفع مؤقتاً
# اسم الملف: app.py
# ==================================================

import streamlit as st
import fitz
from docx import Document
import pandas as pd
import tempfile
import os

# الإعدادات
st.set_page_config(page_title="محرر PDF الشامل", layout="wide", page_icon="📄")

# ==============================================
def صفحة_الدخول():
    st.title("📄 محرر PDF الاحترافي")
    كود_الدخول = st.text_input("🔑 الدخول السري", type="password")
    if كود_الدخول == "1234":
        st.session_state["مشترك"] = True
        st.rerun()
    elif كود_الدخول and كود_الدخول != "1234":
        st.error("كود الدخول غير صحيح")

# ==============================================
def عرض_المحرر():
    st.title("📂 لوحة التحكم - المحرر الشامل")
    st.success("✅ جميع الأدوات متاحة وجاهزة للاستخدام")

    ملف_PDF = st.file_uploader("📤 اختر ملف PDF للتعديل", type="pdf")
    if not ملف_PDF:
        st.info("قم برفع ملف أولاً لبدء العمل")
        return

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as ملف_مؤقت:
        ملف_مؤقت.write(ملف_PDF.read())
        مسار_الملف = ملف_مؤقت.name

    المستند = fitz.open(مسار_الملف)
    عدد_الصفحات = len(المستند)
    st.info(f"✅ تم التحميل بنجاح - عدد الصفحات: {عدد_الصفحات}")

    st.subheader("✏️ تعديل النص مع التحكم بالخط")
    رقم_الصفحة = st.number_input("رقم الصفحة", min_value=1, max_value=عدد_الصفحات, value=1) - 1
    النص_الاصلي = المستند.load_page(رقم_الصفحة).get_text()
    النص_المعدل = st.text_area("عدل النص هنا:", النص_الاصلي, height=250)

    نوع_الخط = st.selectbox("نوع الخط", ["Helvetica", "Arial", "Times-Roman", "Courier"])
    حجم_الخط = st.number_input("حجم الخط", min_value=6, max_value=72, value=12)
    لون_الخط = st.color_picker("لون الخط", "#000000")
    لون_الخط = tuple(int(لون_الخط.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4))

    st.subheader("⚙️ إضافات اختيارية")
    علامة_مائية = st.text_input("💧 علامة مائية")
    توقيع_الملف = st.file_uploader("✍️ رفع صورة التوقيع", type=["png", "jpg", "jpeg"])
    نوع_الختم = st.selectbox("🔖 نوع الختم", ["لا يوجد", "معتمد", "أصلي", "نسخة", "تاريخ اليوم"])
    نوع_النتيجة = st.radio("🔄 الصيغة النهائية", ["ملف PDF معدل", "ملف وورد", "ملف إكسل"])

    if st.button("⚡ تنفيذ المعالجة وإنشاء الملف"):
        صفحة = المستند.load_page(رقم_الصفحة)
        صفحة.clean_contents()
        صفحة.insert_text((50, 50), النص_المعدل, fontname=نوع_الخط, fontsize=حجم_الخط, color=لون_الخط)

        if علامة_مائية:
            for ص in range(عدد_الصفحات):
                المستند.load_page(ص).insert_text((300,400),علامة_مائية,fontsize=50,color=(0.8,0.8,0.8),rotate=45)

        if توقيع_الملف:
            توقيع_مؤقت = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
            توقيع_مؤقت.write(توقيع_الملف.read())
            المستند.load_page(0).insert_image(fitz.Rect(460,720,590,800),filename=توقيع_مؤقت.name)
            os.remove(توقيع_مؤقت.name)

        if نوع_الختم != "لا يوجد":
            نص_الختم = نوع_الختم if نوع_الختم != "تاريخ اليوم" else f"تاريخ: {pd.Timestamp.now().strftime('%Y-%m-%d')}"
            المستند.load_page(0).insert_text((50,800), نص_الختم, fontsize=20, color=(1,0,0))

        مسار_النتيجة = tempfile.mktemp()
        اسم_الملف_الجديد = "ملف_معدل"
        if نوع_النتيجة == "ملف وورد":
            ملف_وورد = Document()
            [ملف_وورد.add_paragraph(المستند.load_page(ص).get_text()) for ص in range(عدد_الصفحات)]
            مسار_النتيجة += ".docx"
            اسم_الملف_الجديد += ".docx"
            ملف_وورد.save(مسار_النتيجة)
            st.success("✅ تم التحويل لـ وورد")
        elif نوع_النتيجة == "ملف إكسل":
            بيانات_الصفحات = [المستند.load_page(ص).get_text().splitlines() for ص in range(عدد_الصفحات)]
            مسار_النتيجة += ".xlsx"
            اسم_الملف_الجديد += ".xlsx"
            pd.DataFrame(بيانات_الصفحات).to_excel(مسار_النتيجة, index=False)
            st.success("✅ تم التحويل لـ إكسل")
        else:
            مسار_النتيجة += ".pdf"
            اسم_الملف_الجديد += ".pdf"
            المستند.save(مسار_النتيجة)
            st.success("✅ تم إنشاء ملف PDF")

        المستند.close()
        with open(مسار_النتيجة,"rb") as ملف_جاهز:
            st.download_button(f"📥 تحميل {اسم_الملف_الجديد}", ملف_جاهز, file_name=اسم_الملف_الجديد)
        os.remove(مسار_الملف)
        os.remove(مسار_النتيجة)

    if st.sidebar.button("🚪 تسجيل الخروج"):
        st.session_state["مشترك"] = False
        st.rerun()

# ==============================================
if "مشترك" not in st.session_state:
    st.session_state["مشترك"] = False

if st.session_state["مشترك"]:
    عرض_المحرر()
else:
    صفحة_الدخول()