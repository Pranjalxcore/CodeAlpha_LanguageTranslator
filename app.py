"""Streamlit interface for the Language Translator."""
import io
import os
import json

import streamlit as st
from gtts import gTTS

from translator import LANGUAGES, MAX_CHARS, TranslationError, translate_text

AUTO = "Detect language"

try:  # On Streamlit Cloud the key comes from the app's Secrets box.
    os.environ.setdefault("GEMINI_API_KEY", st.secrets["GEMINI_API_KEY"])
except Exception:  # No secrets file: the terminal's environment variable is used.
    pass

st.set_page_config(page_title="Language Translator", page_icon="🌐", layout="wide")

def reset_result():
    """Drop the old translation when the input or a language changes."""
    for key in ("result", "audio", "error"):
        st.session_state.pop(key, None)


def clear_all():
    reset_result()
    st.session_state.text = ""


def swap_languages():
    """Swap the languages and move the translation into the input box."""
    translated, detected, _ = st.session_state.get("result", ("", None, None))
    names = {code: name for name, code in LANGUAGES.items()}
    old_source = st.session_state.source
    if old_source == AUTO:
        old_source = names.get(detected)
    if old_source:
        st.session_state.source = st.session_state.target
        st.session_state.target = old_source
        if translated:
            st.session_state.text = translated[:MAX_CHARS]
        reset_result()
    else:
        st.toast("Translate first, or pick a source language, then swap.")


def copy_button(text):
    """A button that copies text using the browser clipboard."""
    safe_text = json.dumps(text).replace("<", "\\u003c")
    st.html(f"""
    <button id="copy" style="padding:.6rem 1.2rem;border-radius:8px;cursor:pointer;
      border:1px solid #888;background:transparent;color:inherit;font-weight:600">
      Copy translation</button>
    <script>
    document.getElementById("copy").onclick = async (event) => {{
      const button = event.currentTarget;
      try {{
        await navigator.clipboard.writeText({safe_text});
        button.textContent = "Copied";
      }} catch (error) {{
        button.textContent = "Copy failed. Select the text instead";
      }}
    }};
    </script>
    """, unsafe_allow_javascript=True)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
html, body, h1, p, textarea, button {font-family: 'Plus Jakarta Sans', sans-serif;}
.block-container {max-width: 1040px; padding-top: 3rem;}
.hero {background: #14213d; border-radius: 20px; padding: 2.2rem; margin-bottom: 1rem;}
.hero h1 {color: #fff; margin: 0; padding: 0; font-weight: 800;}
.hero p {color: #cdd6ea; margin: .4rem 0 0;}
.hero .hello {color: #ffb703; font-size: 1.15rem; font-weight: 600; word-spacing: .9rem; margin-top: 1.2rem;}
textarea {font-size: 1.15rem !important; line-height: 1.7 !important;}
textarea:disabled {-webkit-text-fill-color: inherit !important;}
textarea:disabled::placeholder {-webkit-text-fill-color: #8a93a8 !important;}
.stButton button, .stDownloadButton button {border-radius: 10px; font-weight: 600; min-height: 2.8rem;}
</style>
<div class="hero"><h1>Language Translator</h1>
<p>Translate text across multiple languages instantly.</p>
<div class="hello">Hello नमस्ते Bonjour こんにちは Hola Hallo</div></div>
""", unsafe_allow_html=True)


def use_example(phrase):
    reset_result()
    st.session_state.text = phrase
    st.session_state.source = "English"


st.session_state.setdefault("target", "Hindi")
st.session_state.setdefault("history", [])

with st.container(border=True):
    from_col, swap_col, to_col = st.columns([5, 1, 5], vertical_alignment="bottom")
    source_name = from_col.selectbox("From", [AUTO, *LANGUAGES], key="source", on_change=reset_result)
    swap_col.button("⇄", key="swap", help="Swap languages", on_click=swap_languages, width="stretch")
    target_name = to_col.selectbox("To", list(LANGUAGES), key="target", on_change=reset_result)

    left, right = st.columns(2, gap="medium")
    with left:
        text = st.text_area("Your text", key="text", height=220, max_chars=MAX_CHARS,
                            placeholder="Type or paste text here", on_change=reset_result)
        go_col, clear_col = st.columns([2, 1])
        clicked = go_col.button("Translate", key="go", type="primary", width="stretch")
        clear_col.button("Clear", key="clear", on_click=clear_all, width="stretch")

    if clicked:
        reset_result()
        try:
            with st.spinner("Translating..."):
                translated, detected = translate_text(
                    text, LANGUAGES[target_name], LANGUAGES.get(source_name))
            st.session_state.result = (translated, detected, LANGUAGES[target_name])
            entry = (text.strip(), translated, target_name)
            st.session_state.history = [entry, *st.session_state.history][:5]
        except TranslationError as error:
            st.session_state.error = str(error)

    translated, detected, target_code = st.session_state.get("result", ("", None, None))
    with right:
        st.text_area("Translation", value=translated, height=220, disabled=True,
                     placeholder="Your translation appears here")
        if "error" in st.session_state:
            st.error(st.session_state.error)
        if translated:
            if source_name == AUTO and detected:
                names = {code: name for name, code in LANGUAGES.items()}
                st.caption(f"Detected language: {names.get(detected, detected)}")
            copy_button(translated)
            listen_col, save_col = st.columns(2)
            if listen_col.button("Listen", width="stretch"):
                try:
                    with st.spinner("Creating audio..."):
                        audio = io.BytesIO()
                        gTTS(text=translated, lang=target_code).write_to_fp(audio)
                    st.session_state.audio = audio.getvalue()
                except Exception:  # gTTS raises several error types
                    st.warning("Audio is unavailable right now.")
            save_col.download_button("Download", translated, "translation.txt", width="stretch")
            if "audio" in st.session_state:
                st.audio(st.session_state.audio, format="audio/mp3")

st.caption("Try an example")
for column, phrase in zip(st.columns(3), ["Good morning", "How are you?", "Where is the library?"]):
    column.button(phrase, on_click=use_example, args=(phrase,), width="stretch")

if st.session_state.history:
    st.subheader("Recent translations")
    for original, result, language in st.session_state.history:
        with st.container(border=True):
            st.caption(f"To {language}")
            st.text(f"{original}\n{result}")

st.divider()
st.caption("Built by Pranjal Srivastava with Python, Streamlit and the Gemini API "
           "for the CodeAlpha AI Internship.")
