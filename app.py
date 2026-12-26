import streamlit as st
from pypdf import PdfReader
from io import BytesIO

st.title("AI StudyMate")
st.write("Upload your study PDF and extract its text.")

uploaded_file = st.file_uploader(
    "Choose your PDF file",
    type=["pdf"]
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    pdf_bytes = uploaded_file.getvalue()

    try:
        reader = PdfReader(BytesIO(pdf_bytes))

        st.subheader("Extracted PDF Text")

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            st.markdown(f"**Page {page_number}**")

            if text.strip():
                st.write(text)
            else:
                st.warning("No selectable text found on this page.")

        st.success("PDF text extraction completed!")

    except Exception as e:
        st.error(f"Could not read PDF: {e}").\venv\Scripts\python.exe -m streamlit run app.py