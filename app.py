
import os
import io
import re
import json
import hashlib
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- PREMIUM UI DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#080D1B 0%,#11152B 50%,#17112C 100%);
    color: #F5F3FF;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}
h1 {
    background: linear-gradient(90deg,#A78BFA,#60A5FA,#22D3EE,#A78BFA);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 5s ease infinite;
    font-weight: 800 !important;
}
@keyframes gradientMove {
    0% {background-position:0% 50%}
    50% {background-position:100% 50%}
    100% {background-position:0% 50%}
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#11172B,#1C1635);
    border-right: 1px solid #38305C;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#1B2340,#242044);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #51427A;
    transition: all .3s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #A78BFA;
    box-shadow: 0 8px 25px #8B5CF644;
}
.stButton > button, .stFormSubmitButton > button {
    background: linear-gradient(90deg,#7C3AED,#4F46E5);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 20px;
    font-weight: 700;
    transition: all .3s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 5px 20px #8B5CF677;
    border: none;
    color: white;
}
.stTextInput input, .stTextArea textarea {
    background: #171D32;
    color: white;
    border: 1px solid #51427A;
    border-radius: 10px;
}
button[data-baseweb="tab"] {
    color: #C4B5FD;
    font-weight: 700;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #A78BFA;
    border-bottom-color: #A78BFA;
}
div[data-testid="stChatMessage"] {
    background: #171D32;
    border: 1px solid #37315C;
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 12px;
}
hr {
    border-color: #55417D;
    box-shadow: 0 0 8px #8B5CF644;
}
</style>
""", unsafe_allow_html=True)

# ---------------- CONFIGURATION ----------------

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def ask_gemini(prompt):
    client = get_client()

    if client is None:
        return "GEMINI_API_KEY was not found. Please check your .env file."

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response.text or "The AI returned an empty response."
    except Exception as e:
        return f"Gemini API error: {str(e)}"

# ---------------- PDF EXTRACTION ----------------

def extract_pdf(uploaded_file):
    try:
        pdf_bytes = uploaded_file.getvalue()
        reader = PdfReader(io.BytesIO(pdf_bytes))

        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append({
                "page": page_number,
                "text": text.strip()
            })

        return pages

    except Exception as e:
        st.error(f"PDF extraction failed: {e}")
        return []

def get_full_text(pages):
    return "\n\n".join(
        f"Page {p['page']}:\n{p['text']}"
        for p in pages if p["text"]
    )

def find_relevant_pages(question, pages, limit=5):
    words = set(re.findall(r"\w+", question.lower()))
    scored_pages = []

    for page in pages:
        page_words = set(re.findall(r"\w+", page["text"].lower()))
        score = len(words.intersection(page_words))

        if score > 0:
            scored_pages.append((score, page))

    scored_pages.sort(key=lambda x: x[0], reverse=True)

    if not scored_pages:
        return pages[:limit]

    return [item[1] for item in scored_pages[:limit]]

# ---------------- SESSION STATE ----------------

defaults = {
    "pages": [],
    "filename": "",
    "file_hash": "",
    "chat_history": [],
    "summary": "",
    "quiz": [],
    "quiz_result": None,
    "quiz_history": [],
    "weak_topics": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("📚 AI StudyMate")
    st.caption("Your personal AI learning assistant")

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload your study PDF",
        type=["pdf"]
    )

    if uploaded_file:
        current_hash = hashlib.md5(
            uploaded_file.getvalue()
        ).hexdigest()

        if current_hash != st.session_state.file_hash:
            if st.button("🚀 Process Document", use_container_width=True):
                with st.spinner("Reading your PDF..."):
                    extracted_pages = extract_pdf(uploaded_file)

                    if extracted_pages:
                        st.session_state.pages = extracted_pages
                        st.session_state.filename = uploaded_file.name
                        st.session_state.file_hash = current_hash
                        st.session_state.chat_history = []
                        st.session_state.summary = ""
                        st.session_state.quiz = []
                        st.session_state.quiz_result = None
                        st.success("PDF processed successfully!")
                    else:
                        st.error("No text could be extracted from this PDF.")

        else:
            st.success("Document ready!")

    if st.session_state.pages:
        st.divider()
        st.success("📄 " + st.session_state.filename)
        st.caption(f"{len(st.session_state.pages)} pages extracted")

        if st.button("🗑️ Clear Document", use_container_width=True):
            for key in defaults:
                st.session_state[key] = defaults[key]
            st.rerun()

    st.divider()
    st.caption("Built with Python, Streamlit and Gemini AI")

# ---------------- MAIN HEADER ----------------

st.title("✨ AI StudyMate")
st.markdown(
    "### Learn smarter. Understand faster. Study better."
)

if not st.session_state.pages:
    st.info("👈 Upload a PDF from the sidebar and click Process Document to get started.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("AI Assistant", "Ready")
        st.caption("Ask questions about your notes")

    with col2:
        st.metric("Smart Summary", "Ready")
        st.caption("Generate summaries from PDFs")

    with col3:
        st.metric("AI Quiz", "Ready")
        st.caption("Test your understanding")

    st.stop()

# ---------------- DOCUMENT METRICS ----------------

total_pages = len(st.session_state.pages)
total_words = sum(
    len(p["text"].split()) for p in st.session_state.pages
)

col1, col2, col3 = st.columns(3)

col1.metric("📄 Total Pages", total_pages)
col2.metric("📝 Total Words", f"{total_words:,}")
col3.metric("🧠 Quiz Attempts", len(st.session_state.quiz_history))

st.divider()

# ---------------- TABS ----------------

tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat Q&A",
    "📖 Summary",
    "🧠 Quiz",
    "📊 Progress"
])

# ==================================================
# TAB 1: CHAT Q&A
# ==================================================

with tab1:
    st.subheader("💬 Ask Your Study Material")

    st.caption(
        "Ask questions based on the content extracted from your PDF."
    )

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask a question about your PDF..."
    )

    if question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        relevant_pages = find_relevant_pages(
            question,
            st.session_state.pages
        )

        context = "\n\n".join(
            f"Page {p['page']}:\n{p['text']}"
            for p in relevant_pages
        )

        prompt = f"""
You are AI StudyMate, a helpful study assistant.

Answer the student's question using ONLY the PDF content below.

If the answer is not available in the provided PDF content,
clearly say that the uploaded material does not provide enough
information.

Explain in simple language.
Use bullet points when useful.
Do not invent facts.

PDF CONTENT:
{context}

STUDENT QUESTION:
{question}

Give a clear and helpful answer.
"""

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer = ask_gemini(prompt)
                st.markdown(answer)

                page_numbers = [
                    str(p["page"]) for p in relevant_pages
                ]
                st.caption(
                    "Relevant PDF pages provided to AI: "
                    + ", ".join(page_numbers)
                )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

# ==================================================
# TAB 2: SUMMARY
# ==================================================

with tab2:
    st.subheader("📖 Smart PDF Summary")

    st.write(
        "Generate a simple and structured summary of your uploaded document."
    )

    if st.button("✨ Generate Summary", key="generate_summary"):
        full_text = get_full_text(st.session_state.pages)

        if not full_text.strip():
            st.warning("No readable text found in this PDF.")
        else:
            prompt = f"""
You are an expert study assistant.

Create a clear study summary of the following PDF content.

Include:
1. Main topic
2. Important concepts
3. Key points
4. Important definitions
5. Short conclusion

Use simple English and organized headings.
Do not add information that is not in the source.

PDF CONTENT:
{full_text[:45000]}
"""

            with st.spinner("Creating your summary..."):
                st.session_state.summary = ask_gemini(prompt)

    if st.session_state.summary:
        st.markdown("---")
        st.markdown(st.session_state.summary)

        st.download_button(
            "⬇️ Download Summary",
            data=st.session_state.summary,
            file_name="AI_StudyMate_Summary.txt",
            mime="text/plain"
        )

# ==================================================
# TAB 3: QUIZ
# ==================================================

with tab3:
    st.subheader("🧠 AI Practice Quiz")

    st.write(
        "Generate multiple-choice questions from your uploaded PDF."
    )

    if st.button("🎯 Generate New Quiz", key="generate_quiz"):
        full_text = get_full_text(st.session_state.pages)

        prompt = f"""
Create exactly 5 multiple-choice quiz questions using
ONLY the PDF content below.

Return valid JSON only, without markdown code fences.

Use this exact structure:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Option A",
      "explanation": "Short explanation based on the PDF"
    }}
  ]
}}

Make questions clear and educational.
The answer must exactly match one of the four options.

PDF CONTENT:
{full_text[:35000]}
"""

        with st.spinner("Generating quiz questions..."):
            result = ask_gemini(prompt)

        try:
            cleaned = result.strip()
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)

            quiz_data = json.loads(cleaned)
            questions = quiz_data.get("questions", [])

            if questions:
                st.session_state.quiz = questions
                st.session_state.quiz_result = None
            else:
                st.error("The AI did not return any questions.")

        except Exception:
            st.error("Could not read the generated quiz. Please try again.")
            st.code(result)

    if st.session_state.quiz:
        st.divider()

        with st.form("quiz_form"):
            answers = []

            for i, question in enumerate(st.session_state.quiz):
                st.markdown(f"**Q{i + 1}. {question['question']}**")

                options = question.get("options", [])

                selected = st.radio(
                    "Choose your answer:",
                    options,
                    key=f"quiz_answer_{i}",
                    index=None
                )

                answers.append(selected)
                st.divider()

            submitted = st.form_submit_button(
                "✅ Submit Quiz",
                use_container_width=True
            )

        if submitted:
            score = 0
            review = []

            for i, question in enumerate(st.session_state.quiz):
                correct_answer = question.get("answer", "")
                user_answer = answers[i]

                is_correct = user_answer == correct_answer

                if is_correct:
                    score += 1

                review.append({
                    "question": question["question"],
                    "your_answer": user_answer or "Not answered",
                    "correct_answer": correct_answer,
                    "explanation": question.get("explanation", ""),
                    "correct": is_correct
                })

            percentage = round(
                score / len(st.session_state.quiz) * 100
            )

            st.session_state.quiz_result = {
                "score": score,
                "total": len(st.session_state.quiz),
                "percentage": percentage,
                "review": review
            }

            st.session_state.quiz_history.append({
                "score": score,
                "total": len(st.session_state.quiz),
                "percentage": percentage
            })

    if st.session_state.quiz_result:
        result = st.session_state.quiz_result

        st.divider()
        st.subheader("📊 Your Quiz Result")

        col1, col2 = st.columns(2)
        col1.metric(
            "Correct Answers",
            f"{result['score']}/{result['total']}"
        )
        col2.metric(
            "Your Score",
            f"{result['percentage']}%"
        )

        st.progress(result["percentage"] / 100)

        if result["percentage"] >= 80:
            st.success("Excellent work! 🎉")
        elif result["percentage"] >= 50:
            st.info("Good effort! Keep practising.")
        else:
            st.warning("Keep studying and try again!")

        st.subheader("Answer Review")

        for i, item in enumerate(result["review"]):
            st.markdown(f"**Q{i + 1}. {item['question']}**")

            if item["correct"]:
                st.success("Correct!")
            else:
                st.error("Incorrect")

            st.write("Your answer:", item["your_answer"])
            st.write("Correct answer:", item["correct_answer"])
            st.caption("Explanation: " + item["explanation"])
            st.divider()

# ==================================================
# TAB 4: PROGRESS DASHBOARD
# ==================================================

with tab4:
    st.subheader("📊 Learning Progress Dashboard")

    history = st.session_state.quiz_history

    if not history:
        st.info(
            "Complete a quiz to see your learning progress here."
        )
    else:
        attempts = len(history)

        average_score = round(
            sum(x["percentage"] for x in history) / attempts
        )

        best_score = max(
            x["percentage"] for x in history
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Quiz Attempts", attempts)
        col2.metric("Average Score", f"{average_score}%")
        col3.metric("Best Score", f"{best_score}%")

        st.divider()
        st.markdown("### 📈 Quiz Performance")

        chart_data = {
            "Quiz Attempt": list(range(1, attempts + 1)),
            "Score (%)": [
                x["percentage"] for x in history
            ]
        }

        st.line_chart(
            chart_data,
            x="Quiz Attempt",
            y="Score (%)"
        )

        st.markdown("### 📚 Attempt History")

        for i, item in enumerate(history, start=1):
            st.write(
                f"Quiz {i}: {item['score']}/{item['total']} "
                f"({item['percentage']}%)"
            )

st.divider()

st.markdown(
    "<div style='text-align:center;color:#A78BFA;'>"
    "✨ AI StudyMate | Learn Smarter, Study Better"
    "</div>",
    unsafe_allow_html=True
)
