
import streamlit as st
import requests
import re
from streamlit_mic_recorder import speech_to_text

API_URL = "https://customer-support-bot-sub4.onrender.com"


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Customer Support Assistant",
    page_icon="🎧",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fc;
}

.main-title {
    background: linear-gradient(120deg, #123b70, #2878c8);
    padding: 30px;
    border-radius: 18px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}

.main-title h1 {
    color: white;
    font-size: 34px;
}

.main-title p {
    color: #e5efff;
    font-size: 16px;
}

.welcome-card {
    background-color: white;
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #e1e8f0;
    margin-bottom: 20px;
}

.welcome-card h3 {
    color: #174477;
}

.welcome-card p {
    color: #526477;
}

div[data-testid="stChatMessage"] {
    background-color: white;
    border-radius: 12px;
    border: 1px solid #e5eaf0;
    padding: 12px;
}

div[data-testid="stSidebar"] {
    background-color: #edf3fb;
}

.stButton button {
    border-radius: 10px;
    font-weight: bold;
}

.footer {
    text-align: center;
    color: #718096;
    padding: 20px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_document" not in st.session_state:
    st.session_state.selected_document = None

if "last_processed_voice" not in st.session_state:
    st.session_state.last_processed_voice = None

if "summary" not in st.session_state:
    st.session_state.summary = None



# ---------------- LOGIN & SIGNUP ----------------

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "auth_token" not in st.session_state:
    st.session_state.auth_token = None
if "auth_username" not in st.session_state:
    st.session_state.auth_username = None


def show_authentication_page():
    st.markdown("""
    <div class="main-title">
        <h1>🎧 Customer Support Assistant</h1>
        <p>Please login or create an account to continue</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["🔐 Login", "📝 Sign Up"])

    with login_tab:
        st.subheader("Welcome Back!")
        with st.form("login_form"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input(
                "Password", type="password", key="login_password"
            )
            login_submitted = st.form_submit_button(
                "Login", use_container_width=True
            )

        if login_submitted:
            if not login_email.strip() or not login_password:
                st.error("Please enter your email and password.")
            else:
                try:
                    response = requests.post(
                        f"{API_URL}/api/login",
                        json={"email": login_email.strip(),
                              "password": login_password},
                        timeout=20
                    )
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.authenticated = True
                        st.session_state.auth_token = result.get("access_token")
                        st.session_state.auth_username = result.get("username")
                        st.session_state.messages = []
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        try:
                            detail = response.json().get("detail", "Login failed.")
                        except ValueError:
                            detail = "Login failed. Please try again."
                        st.error(detail)
                except requests.exceptions.RequestException:
                    st.error("Backend connection failed. Check that FastAPI is running.")

    with signup_tab:
        st.subheader("Create Your Account")
        with st.form("signup_form"):
            signup_username = st.text_input("Username", key="signup_username")
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input(
                "Password (at least 8 characters)",
                type="password", key="signup_password"
            )
            signup_confirm_password = st.text_input(
                "Confirm password", type="password",
                key="signup_confirm_password"
            )
            signup_submitted = st.form_submit_button(
                "Create Account", use_container_width=True
            )

        if signup_submitted:
            username_value = signup_username.strip()
            email_value = signup_email.strip()

            if not username_value or not email_value or not signup_password:
                st.error("Please fill in all fields.")
            elif len(signup_password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif len(signup_password) > 72:
                st.error("Password must be 72 characters or fewer.")
            elif signup_password != signup_confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    response = requests.post(
                        f"{API_URL}/api/signup",
                        json={"username": username_value,
                              "email": email_value,
                              "password": signup_password},
                        timeout=20
                    )
                    if response.status_code == 200:
                        st.success(
                            "Account created successfully! "
                            "Please select the Login tab to sign in."
                        )
                    else:
                        st.error(f"Signup Error: {response.status_code}")
                        st.code(response.text)
                except requests.exceptions.RequestException:
                    st.error("Backend connection failed. Check that FastAPI is running.")


if not st.session_state.authenticated:
    show_authentication_page()
    st.stop()


# ---------------- LANGUAGE DETECTION ----------------

def get_reply_language(message, selected_language):

    if re.search(r'[\u0C00-\u0C7F]', message):
        return "Telugu"

    normalized = message.lower()

    telugu_requests = [
        "reply in telugu",
        "answer in telugu",
        "speak in telugu",
        "telugu lo reply",
        "telugu lo cheppu",
        "telugu lo matladu"
    ]

    if any(word in normalized for word in telugu_requests):
        return "Telugu"

    return selected_language


# ---------------- GREETING DETECTION ----------------

def is_greeting(message):

    normalized = message.lower().strip()

    greeting_phrases = [
        "hello",
        "hi",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
        "how are you",
        "what are you doing",
        "em chestunnav",
        "emi chestunnav",
        "ela unnava",
        "ela unnav"
    ]

    if normalized in greeting_phrases:
        return True

    if re.match(
        r"^(hello|hi|hey)\b.*(how are you|what are you doing|em chestunnav)",
        normalized
    ):
        return True

    telugu_greetings = [
        "హలో",
        "హాయ్",
        "నమస్కారం",
        "ఏం చేస్తున్నావ్",
        "ఏమి చేస్తున్నావ్",
        "ఎలా ఉన్నావ్",
        "ఎలా ఉన్నారు"
    ]

    if any(normalized.startswith(word) for word in telugu_greetings):
        return True

    if normalized.startswith(
        ("em chestunnav", "emi chestunnav", "ela unnava")
    ):
        return True

    return False


# ---------------- GREETING REPLY ----------------

def get_greeting_reply(language):

    if language == "Telugu":
        return (
            "హలో! 👋 నేను మీకు సహాయం చేయడానికి సిద్ధంగా ఉన్నాను. "
            "మీరు అడిగిన ప్రశ్నలకు తెలుగులో సమాధానాలు ఇస్తాను. "
            "మీకు ఏ విషయంలో సహాయం కావాలి?"
        )

    return (
        "Hello! 👋 Welcome to Customer Support. "
        "I'm here to help you. What can I do for you today?"
    )


# ---------------- HEADER ----------------

st.markdown("""
<div class="main-title">
    <h1>🎧 Customer Support Assistant</h1>
    <p>Your AI-powered assistant for quick and helpful answers</p>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("🎧 Support Dashboard")
st.sidebar.caption("Manage your documents and conversations")
st.sidebar.success(f"Logged in as: {st.session_state.auth_username or 'User'}")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.auth_token = None
    st.session_state.auth_username = None
    st.session_state.messages = []
    st.session_state.summary = None
    st.session_state.last_processed_voice = None
    st.rerun()

st.sidebar.divider()

# Language selection
st.sidebar.subheader("🌐 Language")

selected_language = st.sidebar.selectbox(
    "Choose your preferred language",
    ["English", "Telugu"]
)

st.sidebar.divider()


# ---------------- DOCUMENT UPLOAD ----------------

st.sidebar.subheader("📁 Upload Documents")

uploaded_file = st.sidebar.file_uploader(
    "Choose PDF or TXT",
    type=["pdf", "txt"]
)

if uploaded_file:

    if st.sidebar.button(
        "⬆️ Upload Document",
        use_container_width=True
    ):

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type
            )
        }

        try:

            with st.spinner("Uploading document..."):

                response = requests.post(
                    f"{API_URL}/api/documents/upload",
                    files=files,
                    timeout=120
                )

            if response.status_code == 200:

                st.sidebar.success(
                    "Document uploaded successfully!"
                )

                st.rerun()

            else:
                st.sidebar.error(response.text)

        except requests.exceptions.RequestException:
            st.sidebar.error("Backend connection failed.")


st.sidebar.divider()


# ---------------- DOCUMENT LIST ----------------

st.sidebar.subheader("📄 Select Document")

try:

    response = requests.get(
        f"{API_URL}/api/documents",
        timeout=10
    )

    if response.status_code == 200:
        documents = response.json().get("documents", [])

    else:
        documents = []
        st.sidebar.error("Could not load documents.")

except requests.exceptions.RequestException:

    documents = []
    st.sidebar.error("Backend connection failed.")


selected_document = None

if documents:

    selected_document = st.sidebar.selectbox(
        "Choose a document",
        documents,
        format_func=lambda name: name.split("_", 1)[-1]
    )

    if st.session_state.selected_document != selected_document:

        st.session_state.selected_document = selected_document
        st.session_state.messages = []
        st.session_state.summary = None

else:

    st.sidebar.info("Upload a document to get started.")


# ---------------- DOCUMENT SUMMARY ----------------

st.sidebar.divider()

st.sidebar.subheader("📝 Document Summary")

if selected_document:

    if st.sidebar.button(
        "Generate Summary",
        use_container_width=True
    ):

        try:

            with st.spinner("Generating document summary..."):

                response = requests.post(
                    f"{API_URL}/api/summary",
                    json={
                        "filename": selected_document,
                        "language": selected_language
                    },
                    timeout=180
                )

            if response.status_code == 200:

                result = response.json()

                st.session_state.summary = result.get(
                    "summary",
                    "No summary generated."
                )

                st.sidebar.success("Summary generated!")

            else:

                st.sidebar.error(
                    f"Summary failed: {response.text}"
                )

        except requests.exceptions.RequestException:

            st.sidebar.error("Could not connect to backend.")

else:

    st.sidebar.info("Please select a document first.")


# ---------------- DISPLAY SUMMARY ----------------

if st.session_state.summary:

    st.markdown("## 📝 Document Summary")

    st.markdown(
        st.session_state.summary
    )

    if st.button("🗑️ Clear Summary"):

        st.session_state.summary = None
        st.rerun()


st.sidebar.divider()


# ---------------- CLEAR CONVERSATION ----------------

if st.sidebar.button(
    "🗑️ Clear Conversation",
    use_container_width=True
):

    st.session_state.messages = []
    st.session_state.last_processed_voice = None
    st.rerun()


# ---------------- WELCOME SCREEN ----------------

if not st.session_state.messages:

    st.markdown("""
    <div class="welcome-card">
        <h3>👋 Welcome!</h3>
        <p>
        I'm your AI Customer Support Assistant.
        I can read your uploaded documents and help you
        find the information you need.
        </p>
        <p><b>How can I help you today?</b></p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📄 Document Search")

    with col2:
        st.info("🤖 AI-Powered Answers")

    with col3:
        st.info("⚡ Quick Support")

    st.markdown("### 💡 Example questions")

    st.markdown("""
    - What is the main information in this document?
    - Explain this topic.
    - Give me important details.
    - హలో ఏం చేస్తున్నావ్?
    """)


# ---------------- CHAT DISPLAY ----------------

for i, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("sources"):

                with st.expander("📚 View Sources"):

                    for source in message["sources"]:
                        st.write(source)

            feedback = st.feedback(
                "thumbs",
                key=f"feedback_{i}"
            )

            if feedback == 1:
                st.caption("Thanks for your feedback! 👍")

            elif feedback == 0:
                st.caption("Thanks for your feedback!")


# ---------------- VOICE INPUT ----------------

st.markdown("### 🎤 Voice Input")

st.write(
    "Click the microphone, speak your question, "
    "and finish recording."
)

voice_language = (
    "en" if selected_language == "English" else "te"
)

voice_question = speech_to_text(
    language=voice_language,
    just_once=True,
    use_container_width=True,
    key="voice_input"
)

if voice_question:
    st.success(f"Recognized: {voice_question}")


# ---------------- CHAT INPUT ----------------

typed_question = st.chat_input(
    "Ask your question here..."
)

user_question = typed_question

if voice_question:

    if (
        voice_question.strip()
        != st.session_state.last_processed_voice
    ):

        user_question = voice_question.strip()

        st.session_state.last_processed_voice = (
            voice_question.strip()
        )


# ---------------- PROCESS QUESTION ----------------

if user_question:

    user_question = user_question.strip()

    if user_question:

        reply_language = get_reply_language(
            user_question,
            selected_language
        )

        st.session_state.messages.append({
            "role": "user",
            "content": user_question
        })

        # Greeting handling
        if is_greeting(user_question):

            answer = get_greeting_reply(reply_language)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": []
            })

            st.rerun()

        # Document selection check
        elif not selected_document:

            if reply_language == "Telugu":

                answer = (
                    "దయచేసి ముందుగా PDF లేదా TXT డాక్యుమెంట్‌ను "
                    "అప్‌లోడ్ చేసి ఎంచుకోండి."
                )

            else:

                answer = (
                    "Please upload and select a PDF or TXT "
                    "document before asking document-related questions."
                )

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": []
            })

            st.rerun()

        else:

            with st.spinner("🤖 Finding your answer..."):

                try:

                    response = requests.post(
                        f"{API_URL}/api/chat",
                        json={
                            "question": user_question,
                            "filename": selected_document,
                            "language": reply_language
                        },
                        timeout=120
                    )

                    if response.status_code == 200:

                        result = response.json()

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": result["answer"],
                            "sources": result.get("sources", [])
                        })

                        st.rerun()

                    else:

                        st.error(response.text)

                except requests.exceptions.RequestException:

                    st.error("Could not connect to backend.")


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    AI Customer Support Chatbot | Built with Python, Streamlit and FastAPI
</div>
""", unsafe_allow_html=True)
