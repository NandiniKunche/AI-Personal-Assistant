
# import streamlit as st
# import hashlib

# from chatbot.llm import get_ai_response
# from chatbot.speech import transcribe_audio
# from chatbot.document_rag import process_pdf, add_documents


# # -------------------------
# # Page Configuration
# # -------------------------

# st.set_page_config(
#     page_title="AI Personal Assistant",
#     page_icon="🤖",
#     layout="wide"
# )

# st.title("🤖 AI Personal Assistant")
# st.caption("Your personal chatbot with document-based RAG")


# # -------------------------
# # Session State
# # -------------------------

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "waiting_for_response" not in st.session_state:
#     st.session_state.waiting_for_response = False

# if "uploaded_docs" not in st.session_state:
#     st.session_state.uploaded_docs = []

# if "message_input" not in st.session_state:
#     st.session_state.message_input = ""

# if "last_audio" not in st.session_state:
#     st.session_state.last_audio = None


# # -------------------------
# # Send Message Callback
# # -------------------------

# def send_message():

#     prompt = st.session_state.message_input.strip()

#     if prompt:

#         st.session_state.messages.append({
#             "role": "user",
#             "content": prompt
#         })

#         st.session_state.message_input = ""
#         st.session_state.waiting_for_response = True


# # -------------------------
# # Display Chat History
# # -------------------------

# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):

#         st.markdown(message["content"])


# # -------------------------
# # Chat Input Composer
# # -------------------------

# st.divider()

# attach_col, voice_col, text_col, send_col = st.columns(
#     [0.8, 0.8, 6, 0.8],
#     vertical_alignment="bottom"
# )


# # -------------------------
# # PDF Attachment
# # -------------------------

# with attach_col:

#     with st.popover("📎"):

#         st.write("📄 Upload PDF")

#         uploaded_file = st.file_uploader(
#             "Choose a PDF",
#             type=["pdf"],
#             key="pdf_upload"
#         )

#         if uploaded_file is not None:

#             pdf_bytes = uploaded_file.getvalue()

#             file_hash = hashlib.sha256(pdf_bytes).hexdigest()

#             if st.button(
#                 "Process PDF",
#                 use_container_width=True
#             ):

#                 if file_hash in st.session_state.uploaded_docs:

#                     st.info("This PDF is already processed in this session.")

#                 else:

#                     with st.spinner("Processing PDF..."):

#                         chunks = process_pdf(pdf_bytes)

#                         if not chunks:

#                             st.warning("No readable text found in this PDF.")

#                         else:

#                             count = add_documents(
#                                 chunks,
#                                 uploaded_file.name
#                             )

#                             st.session_state.uploaded_docs.append(file_hash)

#                             st.success(
#                                 f"Successfully processed {count} chunks!"
#                             )


# # -------------------------
# # Voice Input
# # -------------------------

# with voice_col:

#     with st.popover("🎤"):

#         st.write("Record your message")

#         audio_value = st.audio_input("Record audio")

#         if audio_value is not None:

#             audio_bytes = audio_value.getvalue()

#             audio_hash = hashlib.sha256(audio_bytes).hexdigest()

#             if audio_hash != st.session_state.last_audio:

#                 st.session_state.last_audio = audio_hash

#                 with st.spinner("Converting speech to text..."):

#                     voice_text = transcribe_audio(audio_bytes)

#                 if voice_text:

#                     st.session_state.message_input = voice_text

#                     st.success(
#                         "Speech converted! You can review your message."
#                     )

#                 else:

#                     st.error(
#                         "Couldn't understand the audio. Please try again."
#                     )


# # -------------------------
# # Text Input
# # -------------------------

# with text_col:

#     st.text_area(
#         "Message",
#         key="message_input",
#         height=68,
#         placeholder="Ask me anything...",
#         label_visibility="collapsed"
#     )


# # -------------------------
# # Send Button
# # -------------------------

# with send_col:

#     st.button(
#         "➤",
#         type="primary",
#         use_container_width=True,
#         on_click=send_message
#     )


# # -------------------------
# # Generate AI Response
# # -------------------------

# if (
#     st.session_state.waiting_for_response
#     and st.session_state.messages
#     and st.session_state.messages[-1]["role"] == "user"
# ):

#     with st.chat_message("assistant"):

#         with st.spinner("Thinking..."):

#             response = get_ai_response(
#                 st.session_state.messages
#             )

#             st.markdown(response)

#     st.session_state.messages.append({
#         "role": "assistant",
#         "content": response
#     })


#     st.session_state.waiting_for_response = False

#     st.rerun()



import streamlit as st
import hashlib
import html

from chatbot.llm import get_ai_response
from chatbot.speech import transcribe_audio
from chatbot.document_rag import process_pdf, add_documents


# -------------------------
# Page Configuration
# -------------------------

st.set_page_config(
    page_title="AI Personal Assistant",
    page_icon="🤖",
    layout="wide"
)

# st.title("🤖 AI Personal Assistant")
# st.caption("Your personal chatbot with document-based RAG")

st.markdown("""
<div class="app-header">
    <h2>🤖 AI Personal Assistant</h2>
    <p>Your personal chatbot with document-based RAG</p>
</div>
<div class="header-space"></div>
""", unsafe_allow_html=True)


st.markdown("""
<style>

/* Keep heading fixed at the top */
header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 110px;
}

/* Fixed application heading */
.app-header {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    z-index: 999;
    background: var(--background-color);
    padding: 12px 25px 10px 25px;
}

/* Reserve space for heading */
.header-space {
    height: 90px;
}

/* Fixed bottom input composer */
.composer {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    z-index: 999;
    background: var(--background-color);
    padding: 12px 3% 18px 3%;
    border-top: 1px solid rgba(128,128,128,0.25);
}

/* User message */
.user-row {
    display: flex;
    justify-content: flex-end;
    margin: 12px 0;
}

.user-bubble {
    background: #DCF8C6;
    color: #222;
    padding: 12px 16px;
    border-radius: 16px 16px 2px 16px;
    max-width: 70%;
    overflow-wrap: anywhere;
}

/* Assistant message */
.assistant-row {
    display: flex;
    justify-content: flex-start;
    margin: 12px 0;
}

.assistant-bubble {
    background: var(--secondary-background-color);
    color: var(--text-color);
    padding: 12px 16px;
    border-radius: 16px 16px 16px 2px;
    max-width: 70%;
    overflow-wrap: anywhere;
}

</style>
""", unsafe_allow_html=True)



# -------------------------
# Chat Styling
# -------------------------

st.markdown("""
<style>

.user-row {
    display: flex;
    justify-content: flex-end;
    margin: 12px 0;
}

.user-bubble {
    background-color: #DCF8C6;
    color: #222222;
    padding: 12px 16px;
    border-radius: 16px 16px 2px 16px;
    max-width: 70%;
    overflow-wrap: anywhere;
}

.assistant-row {
    display: flex;
    justify-content: flex-start;
    margin: 12px 0;
}

.assistant-bubble {
    background-color: #F0F2F6;
    color: #222222;
    padding: 12px 16px;
    border-radius: 16px 16px 16px 2px;
    max-width: 70%;
    overflow-wrap: anywhere;
}

</style>
""", unsafe_allow_html=True)


# -------------------------
# Session State
# -------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "waiting_for_response" not in st.session_state:
    st.session_state.waiting_for_response = False

if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = []

if "message_input" not in st.session_state:
    st.session_state.message_input = ""

if "last_audio" not in st.session_state:
    st.session_state.last_audio = None


# -------------------------
# Send Message Callback
# -------------------------

def send_message():

    prompt = st.session_state.message_input.strip()

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        st.session_state.message_input = ""
        st.session_state.waiting_for_response = True


# -------------------------
# Display Chat History
# -------------------------

for message in st.session_state.messages:

    safe_content = html.escape(
        str(message["content"])
    ).replace("\n", "<br>")

    if message["role"] == "user":

        st.markdown(
            f"""
            <div class="user-row">
                <div class="user-bubble">
                    {safe_content}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="assistant-row">
                <div class="assistant-bubble">
                    {safe_content}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# -------------------------
# Chat Input Composer
# -------------------------

# st.divider()

# attach_col, voice_col, text_col, send_col = st.columns(
#     [0.8, 0.8, 6, 0.8],
#     vertical_alignment="bottom"
# )

# -------------------------
# Fixed Bottom Composer
# -------------------------

st.markdown('<div class="composer">', unsafe_allow_html=True)

attach_col, voice_col, text_col, send_col = st.columns(
    [0.8, 0.8, 6, 0.8],
    vertical_alignment="bottom"
)


# -------------------------
# PDF Attachment
# -------------------------

with attach_col:

    with st.popover("📎"):

        st.write("📄 Upload PDF")

        uploaded_file = st.file_uploader(
            "Choose a PDF",
            type=["pdf"],
            key="pdf_upload"
        )

        if uploaded_file is not None:

            pdf_bytes = uploaded_file.getvalue()

            file_hash = hashlib.sha256(pdf_bytes).hexdigest()

            if st.button(
                "Process PDF",
                use_container_width=True
            ):

                if file_hash in st.session_state.uploaded_docs:

                    st.info(
                        "This PDF is already processed in this session."
                    )

                else:

                    with st.spinner("Processing PDF..."):

                        chunks = process_pdf(pdf_bytes)

                        if not chunks:

                            st.warning(
                                "No readable text found in this PDF."
                            )

                        else:

                            count = add_documents(
                                chunks,
                                uploaded_file.name
                            )

                            st.session_state.uploaded_docs.append(file_hash)

                            st.success(
                                f"Successfully processed {count} chunks!"
                            )


# -------------------------
# Voice Input
# -------------------------

with voice_col:

    with st.popover("🎤"):

        st.write("Record your message")

        audio_value = st.audio_input("Record audio")

        if audio_value is not None:

            audio_bytes = audio_value.getvalue()

            audio_hash = hashlib.sha256(audio_bytes).hexdigest()

            if audio_hash != st.session_state.last_audio:

                st.session_state.last_audio = audio_hash

                with st.spinner("Converting speech to text..."):

                    voice_text = transcribe_audio(audio_bytes)

                if voice_text:

                    st.session_state.message_input = voice_text

                    st.success(
                        "Speech converted! Review your message below."
                    )

                else:

                    st.error(
                        "Couldn't understand the audio. Please try again."
                    )


# -------------------------
# Text Input
# -------------------------

with text_col:

    st.text_area(
        "Message",
        key="message_input",
        height=68,
        placeholder="Ask me anything...",
        label_visibility="collapsed"
    )


# -------------------------
# Send Button
# -------------------------

with send_col:

    st.button(
        "➤",
        type="primary",
        use_container_width=True,
        on_click=send_message
    )

st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Generate AI Response
# -------------------------

# -------------------------
# Generate AI Response
# -------------------------

if st.session_state.waiting_for_response:

    try:
        with st.spinner("🤖 Thinking..."):

            response = get_ai_response(
                st.session_state.messages
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

    except Exception as e:

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Sorry, something went wrong: {e}"
        })

    finally:

        st.session_state.waiting_for_response = False

    st.rerun()