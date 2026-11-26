
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

import database


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PyChat AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. ENVIRONMENT VARIABLES AND DATABASE
# ==========================================

load_dotenv()

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

ULTRON_IMAGE_URL = (
    "https://images.squarespace-cdn.com/content/v1/"
    "5bfdc74875f9ee194f3e0add/1596669984658-"
    "8BDVZHORNLHL82VBSFQV/maxresdefault-3.jpg"
)

try:
    database.create_tables()
except Exception as error:
    st.error(
        "Unable to initialize the database. "
        "Please check the database file and permissions."
    )
    st.stop()


# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #080f20;
    color: #f5f7ff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

section[data-testid="stSidebar"] {
    background: #0d172c;
    border-right: 1px solid #24324d;
}

section[data-testid="stSidebar"] > div {
    padding: 24px 18px;
}

.sidebar-logo {
    color: #ffffff;
    font-size: 27px;
    font-weight: 850;
    letter-spacing: 1.5px;
    margin-top: 12px;
}

.sidebar-subtitle {
    color: #8797b5;
    font-size: 12px;
    margin-top: 3px;
}

section[data-testid="stSidebar"] [data-testid="stImage"] img {
    width: 145px;
    height: 145px;
    object-fit: cover;
    object-position: center;
    border-radius: 50%;
    border: 2px solid #a52d42;
    box-shadow: 0 0 25px rgba(220, 40, 65, 0.25);
}

.hero {
    text-align: center;
    padding: 75px 10px 45px;
}

.hero h1 {
    color: #ffffff;
    font-size: clamp(30px, 4vw, 45px);
    font-weight: 850;
    letter-spacing: -1.5px;
}

.hero p {
    color: #9aa9c4;
    font-size: 15px;
    line-height: 1.8;
    margin-top: 15px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #101d35;
    border: 1px solid #263957;
    border-radius: 16px;
    transition: 0.2s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #438fff;
    background: #142542;
}

div[data-testid="stChatMessage"] {
    background: #101d35;
    border: 1px solid #263957;
    border-radius: 15px;
    padding: 17px;
    margin-bottom: 14px;
}

div[data-testid="stChatInput"] {
    background: #111f38;
    border: 1px solid #354b70;
    border-radius: 16px;
}

div[data-testid="stChatInput"] textarea {
    color: #ffffff;
}

.stButton > button {
    background: #172744;
    color: #ffffff;
    border: 1px solid #30476b;
    border-radius: 11px;
    padding: 10px 14px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #234477;
    border-color: #4a9cff;
    color: #ffffff;
}

.stTextInput input {
    background: #14233d;
    color: #ffffff;
    border: 1px solid #30476b;
    border-radius: 10px;
}

p, label {
    color: #d0d9ed;
}

hr {
    border-color: #263957;
}

a {
    color: #65aaff !important;
}

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-thumb {
    background: #344866;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. GEMINI CLIENT
# ==========================================

@st.cache_resource
def get_gemini_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY was not found in your .env file."
        )

    return genai.Client(api_key=api_key)


try:
    client = get_gemini_client()

except Exception:
    st.error(
        "Gemini connection failed. "
        "Check your API key and internet connection."
    )
    st.stop()


# ==========================================
# 5. SESSION STATE INITIALIZATION
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "last_error" not in st.session_state:
    st.session_state.last_error = None

if "rename_conversation_id" not in st.session_state:
    st.session_state.rename_conversation_id = None

if "delete_conversation_id" not in st.session_state:
    st.session_state.delete_conversation_id = None


# ==========================================
# 6. CONVERSATION FUNCTIONS
# ==========================================

def start_new_chat():

    st.session_state.messages = []
    st.session_state.pending_question = None
    st.session_state.last_error = None
    st.session_state.active_conversation_id = None

    st.session_state.rename_conversation_id = None
    st.session_state.delete_conversation_id = None


def load_conversation(conversation_id):

    saved_messages = database.get_messages(conversation_id)

    st.session_state.messages = [
        {
            "role": role,
            "content": content
        }
        for role, content, created_at in saved_messages
    ]

    st.session_state.active_conversation_id = conversation_id
    st.session_state.pending_question = None
    st.session_state.last_error = None


def build_conversation():

    conversation = []

    for message in st.session_state.messages:

        role = (
            "user"
            if message["role"] == "user"
            else "model"
        )

        conversation.append({
            "role": role,
            "parts": [
                {"text": message["content"]}
            ]
        })

    return conversation


def generate_response(save_to_database=True):

    try:

        conversation = build_conversation()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=conversation
        )

        answer = response.text

        if not answer:
            raise ValueError(
                "Gemini returned an empty response."
            )

        # Save response before updating the interface
        if save_to_database:

            database.save_message(
                st.session_state.active_conversation_id,
                "assistant",
                answer
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        st.session_state.last_error = None

        return True

    except Exception as error:

        st.session_state.last_error = str(error)

        return False


def regenerate_response():

    messages = st.session_state.messages

    if not messages:
        return False

    if messages[-1]["role"] != "assistant":
        return False

    previous_answer = messages.pop()

    success = generate_response(save_to_database=False)

    if success:

        new_answer = messages[-1]["content"]

        try:
            database.update_last_assistant_message(
                st.session_state.active_conversation_id,
                new_answer
            )

        except Exception as error:

            # Restore the previous answer if database update fails
            messages[-1] = previous_answer

            st.session_state.last_error = str(error)

            return False

    else:
        messages.append(previous_answer)

    return success


# ==========================================
# 7. SIDEBAR
# ==========================================

with st.sidebar:

    # Logo

    try:
        st.image(
            ULTRON_IMAGE_URL,
            width=150
        )

    except Exception:
        st.markdown(
            "<h1 style='text-align:center;'>🤖</h1>",
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="sidebar-logo">PYCHAT AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-subtitle">'
        'Your Personal AI Workspace'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # New chat

    if st.button(
        "＋  New Chat",
        use_container_width=True
    ):
        start_new_chat()
        st.rerun()

    st.write("")

    # Search

    search_query = st.text_input(
        "Search",
        placeholder="🔍 Search this conversation...",
        label_visibility="collapsed"
    )

    st.write("")

    # Download conversation

    if st.session_state.messages:

        chat_text = "\n\n".join(
            (
                "You" if message["role"] == "user"
                else "PyChat AI"
            ) + ":\n" + message["content"]
            for message in st.session_state.messages
        )

        st.download_button(
            "⬇️ Download Conversation",
            data=chat_text,
            file_name="pychat_conversation.txt",
            mime="text/plain",
            use_container_width=True
        )

    st.divider()

    # ======================================
    # RECENT CHATS
    # ======================================

    st.markdown("### Recent Chats")

    try:
        saved_conversations = database.get_conversations()

    except Exception:
        saved_conversations = []
        st.error("Unable to load saved conversations.")

    
    if saved_conversations:

        for conversation_id, title, created_at in saved_conversations:

            chat_col, rename_col, delete_col = st.columns(
                [5, 1.5, 1.5],
                gap="small"
            )

            with chat_col:

                if st.button(
                    f"💬 {title[:25]}",
                    key=f"chat_{conversation_id}",
                    use_container_width=True
                ):
                    try:
                        load_conversation(conversation_id)
                        st.rerun()
                    except Exception:
                        st.error("Unable to open this conversation.")

            with rename_col:

                if st.button(
                    "Edit",
                    key=f"rename_{conversation_id}",
                    use_container_width=True
                ):
                    st.session_state.rename_conversation_id = conversation_id
                    st.session_state.delete_conversation_id = None
                    st.rerun()

            with delete_col:

                if st.button(
                    "Del",
                    key=f"delete_{conversation_id}",
                    use_container_width=True
                ):
                    st.session_state.delete_conversation_id = conversation_id
                    st.session_state.rename_conversation_id = None
                    st.rerun()

            
            # Rename interface
            if st.session_state.rename_conversation_id == conversation_id:

                with st.form(key=f"rename_form_{conversation_id}"):

                    new_title = st.text_input(
                        "New conversation title",
                        value=title,
                        key=f"new_title_{conversation_id}"
                    )

                    save_col, cancel_col = st.columns(2)

                    with save_col:
                        save_clicked = st.form_submit_button(
                            "Save",
                            use_container_width=True
                        )

                    with cancel_col:
                        cancel_clicked = st.form_submit_button(
                            "Cancel",
                            use_container_width=True
                        )

                    if save_clicked:

                        if new_title.strip():

                            try:
                                database.rename_conversation(
                                    conversation_id,
                                    new_title.strip()
                                )

                                st.session_state.rename_conversation_id = None
                                st.success("Conversation renamed.")
                                st.rerun()

                            except Exception:
                                st.error("Unable to rename this conversation.")

                        else:
                            st.warning("Title cannot be empty.")

                    if cancel_clicked:
                        st.session_state.rename_conversation_id = None
                        st.rerun()


            # Delete confirmation
            if st.session_state.delete_conversation_id == conversation_id:

                st.warning(f"Delete '{title}'? This cannot be undone.")

                yes_col, no_col = st.columns(2)

                with yes_col:
                    if st.button("Yes, Delete", key=f"confirm_delete_{conversation_id}"):
                        try:
                            database.delete_conversation(conversation_id)

                            if st.session_state.active_conversation_id == conversation_id:
                                start_new_chat()

                            st.session_state.delete_conversation_id = None
                            st.success("Conversation deleted.")
                            st.rerun()
                        except Exception:
                            st.error("Unable to delete this conversation.")

                with no_col:
                    if st.button("Cancel", key=f"cancel_delete_{conversation_id}"):
                        st.session_state.delete_conversation_id = None
                        st.rerun()

    else:
        st.caption("No saved conversations yet.")


    st.divider()

    # About

    with st.expander("About PyChat AI"):

        st.write(
            "PyChat AI is an AI-powered personal assistant "
            "built using Python, Streamlit and Google Gemini."
        )

        st.write(f"Model: {MODEL_NAME}")


# ==========================================
# 8. WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    st.markdown(
        "<div class='hero'>"
        "<h1>How can <span>PyChat AI</span><br>assist you today?</h1>"
        "<p>Your personal AI assistant powered by Google Gemini.<br>"
        "Ask questions, explore ideas and learn something new.</p>"
        "</div>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    suggestions = [
        (
            "🐍 Python Programming",
            "Learn Python with simple examples.",
            "Help me learn Python programming with simple examples."
        ),
        (
            "📊 Data Science",
            "Explore data science concepts.",
            "Explain important Data Science concepts for beginners."
        ),
        (
            "🤖 AI & Technology",
            "Discover the world of AI.",
            "Explain important AI and technology concepts."
        )
    ]

    for index, (heading, description, question) in enumerate(suggestions):

        with [col1, col2, col3][index]:

            with st.container(border=True):

                st.markdown(f"**{heading}**")
                st.caption(description)

                if st.button(
                    "Explore →",
                    key=f"suggestion_{index}",
                    use_container_width=True
                ):
                    st.session_state.pending_question = question
                    st.rerun()


# ==========================================
# 9. DISPLAY CHAT HISTORY
# ==========================================

visible_messages = 0

for message in st.session_state.messages:

    if (
        search_query
        and search_query.lower()
        not in message["content"].lower()
    ):
        continue

    visible_messages += 1

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if (
    search_query
    and visible_messages == 0
    and st.session_state.messages
):
    st.info("No matching messages found.")


# ==========================================
# 10. REGENERATE / RETRY
# ==========================================

messages = st.session_state.messages

if messages:

    last_message = messages[-1]

    if last_message["role"] == "assistant":

        if st.button("🔄 Regenerate Response"):

            with st.spinner("Generating a new response..."):

                success = regenerate_response()

            if success:
                st.rerun()

            else:
                st.error(
                    "Regeneration failed. "
                    "Please try again."
                )

    elif last_message["role"] == "user":

        st.warning(
            "Your last message did not receive a response."
        )

        if st.button("🔁 Retry Response"):

            with st.spinner("Retrying..."):

                success = generate_response()

            if success:
                st.rerun()

            else:
                st.error(
                    "Unable to generate a response. "
                    "Please check your connection and try again."
                )


# ==========================================
# 11. CHAT INPUT
# ==========================================

user_question = st.chat_input(
    "Message PyChat AI..."
)

# Handle Explore card clicks

if st.session_state.pending_question is not None:

    user_question = st.session_state.pending_question

    st.session_state.pending_question = None


# ==========================================
# 12. GENERATE RESPONSE
# ==========================================

if user_question:

    try:

        # Create a conversation if this is a new chat

        if st.session_state.active_conversation_id is None:

            st.session_state.active_conversation_id = (
                database.create_conversation(
                    user_question[:50] or "New Chat"
                )
            )

        # Save user's question

        database.save_message(
            st.session_state.active_conversation_id,
            "user",
            user_question
        )

        # Add question to session state

        st.session_state.messages.append({
            "role": "user",
            "content": user_question
        })

    except Exception:

        st.error(
            "Unable to save your message. "
            "Please check the database and try again."
        )
        st.stop()

    # Display user message

    with st.chat_message("user"):
        st.markdown(user_question)

    # Generate Gemini response

    with st.chat_message("assistant"):

        with st.spinner("PyChat AI is thinking..."):

            success = generate_response()

        if success:

            answer = st.session_state.messages[-1]["content"]

            st.markdown(answer)

            st.rerun()

        else:

            st.error(
                "Unable to generate a response. "
                "Please click Retry Response."
            )
