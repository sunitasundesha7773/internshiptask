import streamlit as st
import requests
import streamlit.components.v1 as components
import json

st.set_page_config(
    page_title="Language Translation Tool",
    page_icon="🌍",
    layout="centered"
)

LANGUAGES = {
    "Auto Detect": "autodetect",
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Japanese": "ja",
    "Chinese": "zh-CN",
    "Arabic": "ar",
    "Portuguese": "pt",
    "Russian": "ru",
    "Italian": "it",
    "Korean": "ko"
}

st.title("🌍 Language Translation Tool")
st.write("Translate text easily from one language to another.")

st.divider()

source_name = st.selectbox(
    "Select Source Language",
    list(LANGUAGES.keys())
)

target_names = [
    name for name in LANGUAGES
    if name != "Auto Detect"
]

target_name = st.selectbox(
    "Select Target Language",
    target_names,
    index=1
)

text_to_translate = st.text_area(
    "Enter Your Text",
    placeholder="Type your text here...",
    height=150
)

if st.button("🌐 Translate", type="primary",
             use_container_width=True):

    if not text_to_translate.strip():
        st.warning("Please enter some text!")

    else:
        try:
            response = requests.get(
                "https://api.mymemory.translated.net/get",
                params={
                    "q": text_to_translate,
                    "langpair":
                    f"{LANGUAGES[source_name]}|{LANGUAGES[target_name]}"
                },
                timeout=20
            )

            response.raise_for_status()
            data = response.json()

            if data.get("responseStatus") == 200:

                translated_text = data["responseData"][
                    "translatedText"
                ]

                st.session_state["translation"] = translated_text
                st.session_state["target_language"] = LANGUAGES[target_name]

            else:
                st.error("Translation failed. Please try again.")

        except requests.exceptions.RequestException:
            st.error("Internet connection or API error.")

        except (KeyError, ValueError):
            st.error("Unexpected response from translation service.")

if "translation" in st.session_state:

    st.divider()

    st.subheader("✅ Translated Text")

    st.text_area(
        "Your Translation",
        value=st.session_state["translation"],
        height=150,
        disabled=True
    )

    translated = st.session_state["translation"]
    lang = st.session_state["target_language"]

    safe_text = json.dumps(translated)
    safe_lang = json.dumps(lang)

    st.subheader("📋 Copy Translation")

    components.html(
        f"""
        <button onclick="copyText()"
        style="padding:10px 20px;
        background:#2563eb;color:white;
        border:none;border-radius:8px;
        cursor:pointer;">
        📋 Copy Text
        </button>

        <span id="copyStatus"></span>

        <script>
        async function copyText() {{
            try {{
                await navigator.clipboard.writeText({safe_text});
                document.getElementById("copyStatus").innerText =
                " Copied!";
            }} catch(e) {{
                document.getElementById("copyStatus").innerText =
                " Copy unavailable. Select the text manually.";
            }}
        }}
        </script>
        """,
        height=60
    )

    st.subheader("🔊 Listen to Translation")

    components.html(
        f"""
        <button onclick="speakText()"
        style="padding:10px 20px;
        background:#16a34a;color:white;
        border:none;border-radius:8px;
        cursor:pointer;">
        🔊 Listen
        </button>

        <button onclick="speechSynthesis.cancel()"
        style="padding:10px 20px;
        background:#dc2626;color:white;
        border:none;border-radius:8px;
        cursor:pointer;">
        ⏹ Stop
        </button>

        <script>
        function speakText() {{
            speechSynthesis.cancel();

            let speech = new SpeechSynthesisUtterance({safe_text});
            speech.lang = {safe_lang};

            speechSynthesis.speak(speech);
        }}
        </script>
        """,
        height=65
    )

st.divider()

st.caption("Developed using Python, Streamlit and MyMemory API.")
