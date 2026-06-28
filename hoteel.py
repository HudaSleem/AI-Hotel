import streamlit as st
import pandas as pd
from datetime import datetime
import os
import random

st.set_page_config(
    page_title="مساعد شكاوي النزلاء الذكي",
    layout="wide"
)

st.markdown("""
<style>
.main {
    direction: rtl;
    text-align: right;
}
.stButton button {
    background-color: #8B6F47;
    color: white;
    border-radius: 10px;
    height: 45px;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

st.title("🏨 مساعد شكاوى النزلاء الذكي")
st.write("نظام ذكي لاستقبال شكاوى النزلاء وتحويلها تلقائيًا للقسم المختص.")

menu = st.sidebar.radio(
    "القائمة",
    ["تقديم شكوى", "لوحة المدير"]
)

file_name = "complaints.csv"

def classify_complaint(text):
    text = text.lower()

    maintenance_words = ["مكيف", "حار", "حر", "ماء", "خربان", "عطل", "كهرباء", "حمام", "دش", "تلفزيون"]
    cleaning_words = ["وسخ", "نظافة", "تنظيف", "مناشف", "شرشف", "ريحة", "غبار"]
    food_words = ["أكل", "طعام", "فطور", "مطعم", "قهوة", "عشاء", "غداء"]
    noise_words = ["إزعاج", "صوت", "ضجيج", "مزعج", "نوم"]
    reception_words = ["استقبال", "موظف", "تسجيل", "حجز", "تأخير", "انتظار"]

    if any(word in text for word in maintenance_words):
        return "الصيانة", "عالية"
    elif any(word in text for word in cleaning_words):
        return "النظافة", "متوسطة"
    elif any(word in text for word in food_words):
        return "المطعم", "متوسطة"
    elif any(word in text for word in noise_words):
        return "الإزعاج", "عالية"
    elif any(word in text for word in reception_words):
        return "الاستقبال", "متوسطة"
    else:
        return "أخرى", "منخفضة"

if menu == "تقديم شكوى":
    st.subheader("📝 تقديم شكوى جديدة")

    col1, col2 = st.columns(2)

    with col1:
        room_number = st.text_input("رقم الغرفة")
        guest_phone = st.text_input("(رقم الجوال (اختياري")

    with col2:
        guest_name = st.text_input("(اسم النزيل (اختياري")
        complaint_type = st.selectbox(
            "نوع الشكوى اختياري",
            ["تلقائي", "الصيانة", "النظافة", "الاستقبال", "المطعم", "الإزعاج", "أخرى"]
        )

    complaint = st.text_area("اكتب تفاصيل الشكوى هنا", height=150)

    if st.button("إرسال الشكوى"):
        if room_number and complaint:
            if complaint_type == "تلقائي":
                category, urgency = classify_complaint(complaint)
            else:
                category = complaint_type
                urgency = classify_complaint(complaint)[1]

            request_id = "REQ-" + str(random.randint(10000, 99999))

            new_data = pd.DataFrame([{
                "رقم الطلب": request_id,
                "الوقت": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "اسم النزيل": guest_name,
                "رقم الغرفة": room_number,
                "رقم الجوال": guest_phone,
                "الشكوى": complaint,
                "القسم المسؤول": category,
                "الأولوية": urgency,
                "الحالة": "جديدة"
            }])

            if os.path.exists(file_name):
                old_data = pd.read_csv(file_name)
                all_data = pd.concat([old_data, new_data], ignore_index=True)
            else:
                all_data = new_data

            all_data.to_csv(file_name, index=False, encoding="utf-8-sig")

            st.success("✅ تم استلام شكواك بنجاح")
            st.info(f"رقم الطلب: {request_id}")
            st.write("القسم المسؤول:", category)
            st.write("الأولوية:", urgency)
            st.write("الحالة: تم تحويل الشكوى للقسم المختص")
        else:
            st.warning("الرجاء إدخال رقم الغرفة وكتابة الشكوى.")

elif menu == "لوحة المدير":
    st.subheader("📊 لوحة مدير الشكاوى")

    if os.path.exists(file_name):
        data = pd.read_csv(file_name)

        total = len(data)
        high = len(data[data["الأولوية"] == "عالية"])
        new = len(data[data["الحالة"] == "جديدة"])

        col1, col2, col3 = st.columns(3)
        col1.metric("إجمالي الشكاوى", total)
        col2.metric("الشكاوى عالية الأولوية", high)
        col3.metric("الشكاوى الجديدة", new)

        st.divider()

        st.subheader("أكثر الأقسام استقبالًا للشكاوى")
        st.bar_chart(data["القسم المسؤول"].value_counts())

        st.subheader("جدول الشكاوى")
        st.dataframe(data, use_container_width=True)

    else:
        st.info("لا توجد شكاوى حتى الآن.")