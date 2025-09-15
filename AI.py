import streamlit as st
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import io
import datetime
from PIL import Image

# LangChain + Groq
from langchain.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

# ------------------------------
# Page Config
# ------------------------------
st.set_page_config(
    page_title="AI Resume & Cover Letter Generator",
    page_icon="📝",
    layout="wide"
)

# ------------------------------
# Global CSS (Professional Style)
# ------------------------------
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&family=Roboto:wght@400;500&display=swap');

        html, body, [class*="css"] {
            font-family: 'Roboto', sans-serif;
            color: black !important;
        }

        h1, h2, h3 {
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            color: #0078D7 !important;
        }

        .resume-box {
            padding: 20px;
            background: linear-gradient(135deg,#f9f9f9,#eef6ff);
            border-radius: 12px;
            font-size: 16px;
            line-height: 1.6;
            color: black;
        }

        .cover-box {
            padding: 20px;
            background: linear-gradient(135deg,#fff5f5,#ffecec);
            border-radius: 12px;
            font-size: 16px;
            line-height: 1.6;
            color: black;
        }

        .skill-bubble {
            background: #0078D7;
            color: white;
            padding: 8px 14px;
            margin: 6px;
            border-radius: 20px;
            display: inline-block;
            font-size: 14px;
            font-weight: 500;
            box-shadow: 0px 2px 5px rgba(0,0,0,0.2);
        }
    </style>
""", unsafe_allow_html=True)

# ------------------------------
# Title
# ------------------------------
st.title("🌟 AI Resume & Cover Letter Generator")
st.caption("⚡ Create Beautiful, Professional & Modern CV + Cover Letter | Powered by LangChain + Groq 🚀")

# ------------------------------
# Sidebar for API Key + Photo
# ------------------------------
with st.sidebar:
    st.subheader("🔑 Configuration")
    groq_api_key = st.text_input("Enter your Groq API Key", type="password")
    st.subheader("🖼️ Profile Photo (Optional)")
    uploaded_photo = st.file_uploader("Upload your profile image", type=["png", "jpg", "jpeg"])

# ------------------------------
# Form Inputs
# ------------------------------
st.subheader("📌 Enter Your Details")

col1, col2 = st.columns(2)
with col1:
    name = st.text_input("👤 Full Name")
    email = st.text_input("📧 Email")
    phone = st.text_input("📱 Phone")
    skills = st.text_area("💡 Skills (comma separated)")
with col2:
    education = st.text_area("🎓 Education (with years)")
    experience = st.text_area("💼 Work Experience (with years)")
    job_role = st.text_input("🎯 Target Job Role")
    company = st.text_input("🏢 Target Company")

generate_btn = st.button("🚀 Generate Resume & Cover Letter")

# ------------------------------
# AI Generation
# ------------------------------
if generate_btn:
    if not groq_api_key:
        st.error("⚠️ Please provide your Groq API Key in the sidebar.")
    else:
        llm = ChatGroq(api_key=groq_api_key, model="llama-3.3-70b-versatile")

        # Resume prompt
        resume_prompt = ChatPromptTemplate.from_template("""
        You are a professional resume designer.
        Create a modern, stylish, and ATS-friendly resume with:
        - Emojis in section titles
        - Highlights for name and headings
        - Bullet points for clarity
        - Timeline-style formatting for Education & Experience
        - Skills as a clean list
        Keep it professional and visually appealing.

        Candidate Info:
        Name: {name}
        Email: {email}
        Phone: {phone}
        Skills: {skills}
        Education: {education}
        Experience: {experience}
        Target Role: {job_role}
        Target Company: {company}
        """)
        resume_chain = resume_prompt | llm
        resume = resume_chain.invoke({
            "name": name,
            "email": email,
            "phone": phone,
            "skills": skills,
            "education": education,
            "experience": experience,
            "job_role": job_role,
            "company": company
        }).content

        # Cover Letter prompt
        cover_prompt = ChatPromptTemplate.from_template("""
        You are an expert HR.
        Write a professional cover letter with:
        - Formal tone
        - Emojis in section titles
        - Exactly 1 page
        - Confidence and professionalism

        Candidate Info:
        Name: {name}
        Skills: {skills}
        Education: {education}
        Experience: {experience}
        Job Role: {job_role}
        Company: {company}
        """)
        cover_chain = cover_prompt | llm
        cover_letter = cover_chain.invoke({
            "name": name,
            "skills": skills,
            "education": education,
            "experience": experience,
            "job_role": job_role,
            "company": company
        }).content

        # ------------------------------
        # Display Results
        # ------------------------------
        st.success("✅ Resume & Cover Letter Generated Successfully!")

        if uploaded_photo:
            img = Image.open(uploaded_photo)
            st.image(img, width=150, caption="👤 Profile Photo")

        st.markdown(f"<h2 style='text-align:center;'>{name}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align:center; font-size:16px;'>📧 {email} | 📱 {phone}</p>", unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["📄 Resume", "✉️ Cover Letter"])
        with tab1:
            st.markdown(f"<div class='resume-box'>{resume}</div>", unsafe_allow_html=True)
        with tab2:
            st.markdown(f"<div class='cover-box'>{cover_letter}</div>", unsafe_allow_html=True)

        # ------------------------------
        # Export Functions
        # ------------------------------
        def export_docx(resume_text, cover_text):
            doc = Document()
            doc.add_heading("🌟 Resume", 0)
            doc.add_paragraph(resume_text)
            doc.add_page_break()
            doc.add_heading("✉️ Cover Letter", 0)
            doc.add_paragraph(cover_text)
            buffer = io.BytesIO()
            doc.save(buffer)
            buffer.seek(0)
            return buffer

        def export_pdf_rl(resume_text, cover_text, name, email, phone):
            buffer = io.BytesIO()
            pdf = canvas.Canvas(buffer, pagesize=A4)
            width, height = A4
            y = height - 60

            # Name & Contact
            pdf.setFont("Helvetica-Bold", 20)
            pdf.setFillColor(colors.darkblue)
            pdf.drawCentredString(width/2, y, name)
            y -= 30
            pdf.setFont("Helvetica", 12)
            pdf.setFillColor(colors.black)
            pdf.drawCentredString(width/2, y, f"📧 {email} | 📱 {phone}")
            y -= 40

            # Resume
            pdf.setFont("Helvetica-Bold", 16)
            pdf.setFillColor(colors.darkblue)
            pdf.drawString(50, y, "🌟 Resume")
            y -= 25
            pdf.setFont("Helvetica", 11)
            for line in resume_text.split("\n"):
                pdf.drawString(50, y, line)
                y -= 16
                if y < 50:
                    pdf.showPage()
                    y = height - 50

            y -= 30
            # Cover Letter
            pdf.setFont("Helvetica-Bold", 16)
            pdf.setFillColor(colors.darkred)
            pdf.drawString(50, y, "✉️ Cover Letter")
            y -= 25
            pdf.setFont("Helvetica", 11)
            pdf.setFillColor(colors.black)
            for line in cover_text.split("\n"):
                pdf.drawString(50, y, line)
                y -= 16
                if y < 50:
                    pdf.showPage()
                    y = height - 50

            pdf.save()
            buffer.seek(0)
            return buffer

        # ------------------------------
        # Download Buttons
        # ------------------------------
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "📥 Download DOCX",
                data=export_docx(resume, cover_letter),
                file_name=f"{name}_Resume_{datetime.date.today()}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        with col2:
            st.download_button(
                "📥 Download PDF",
                data=export_pdf_rl(resume, cover_letter, name, email, phone),
                file_name=f"{name}_Resume_{datetime.date.today()}.pdf",
                mime="application/pdf"
            )









