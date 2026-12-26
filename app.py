
import streamlit as st

st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide"
)

# Sidebar
st.sidebar.title("📚 AI StudyMate")
st.sidebar.write("Your Personal Learning Companion")

uploaded_file = st.sidebar.file_uploader(
    "Upload your study PDF",
    type=["pdf"]
)

if uploaded_file:
    st.sidebar.success(f"Uploaded: {uploaded_file.name}")

if st.sidebar.button("Process Document"):
    if uploaded_file:
        st.sidebar.success("Document processed successfully!")
    else:
        st.sidebar.warning("Please upload a PDF first.")

# Main heading
st.title("📚 AI StudyMate")
st.write("Learn smarter with your study documents.")

# Create tabs
chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs([
    "💬 Chat Q&A",
    "📝 Summary",
    "🎯 Quiz",
    "📊 Progress"
])

# Chat Q&A
with chat_tab:
    st.header("Ask Your Study Document")

    question = st.text_input("Enter your question")

    if st.button("Ask AI"):
        if question:
            st.info("Demo answer: This is placeholder text. Actual answers will come from your uploaded PDF.")
            st.caption("📄 Source: sample_notes.pdf | Page: 1")

    st.subheader("Source Information")
    st.info("Supporting PDF name and page number will appear here.")

# Summary
with summary_tab:
    st.header("Study Notes Summary")

    if st.button("Generate Summary"):
        st.write("### Sample Summary")
        st.write("""
        - This is a sample study summary.
        - Important concepts are explained here.
        - Key points can be revised quickly.
        """)

# Quiz
with quiz_tab:
    st.header("Practice Quiz")

    st.write("Sample Question 1:")

    answer = st.radio(
        "What is the main purpose of learning?",
        ["To gain knowledge", "To waste time", "To avoid studying", "None of these"],
        index=None
    )

    if st.button("Submit Quiz"):
        if answer == "To gain knowledge":
            st.success("Correct answer! 🎉")
            st.metric("Your Score", "1 / 1")
        elif answer:
            st.error("Incorrect answer. Try again!")
            st.metric("Your Score", "0 / 1")
        else:
            st.warning("Please select an answer.")

# Progress Dashboard
with progress_tab:
    st.header("Your Learning Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric("Topics Covered", "5")
    col2.metric("Quiz Score", "80%")
    col3.metric("Weak Areas", "2")

    st.subheader("Topics Covered")
    st.write("1. Introduction to Python")
    st.write("2. Variables")
    st.write("3. Data Types")
    st.write("4. Functions")
    st.write("5. Loops")

    st.subheader("Areas to Improve")
    st.warning("Loops and Functions need more practice.")

    st.progress(0.8)
    st.caption("Overall learning progress: 80%")
