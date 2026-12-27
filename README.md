# Language Translator
A web app that translates text between languages with Gemini API. Built for the CodeAlpha Artificial Intelligence Internship.

## Features
- 23 languages, with automatic source detection
- Swap, Copy, Clear and Listen (text-to-speech) buttons
- Loading indicator and clear error messages
- Side-by-side layout that stacks on phones

## Technologies
Python, Streamlit, Gemini API, requests, gTTS

## Structure
    CodeAlpha_LanguageTranslator/
    ├── app.py            # interface
    ├── translator.py     # API logic
    ├── requirements.txt
    ├── README.md
    └── .gitignore

## Installation
Install Python 3.10 or newer, open a terminal in the project folder, then:

    python -m venv venv
    venv\Scripts\activate          # Windows
    source venv/bin/activate       # macOS/Linux
    pip install -r requirements.txt

## API
Uses the Gemini API (free tier). Create a key at aistudio.google.com. Never commit the key.

Windows PowerShell, before running:

    $env:GEMINI_API_KEY="your_key"

On Streamlit Cloud, add `GEMINI_API_KEY = "your_key"` under Settings > Secrets.

## Run
    streamlit run app.py
Open http://localhost:8501.

## Example
Source: English. Target: Hindi. Input: `Good morning`. Click Translate to see the Hindi text.

## Test checklist
| Do this | Expect |
|---|---|
| Translate with empty input | "Enter some text" error |
| Translate English to French | French text |
| Use Detect language | Translation appears |
| Choose the same language twice | "Choose two different languages" |
| Copy, then paste elsewhere | Same text |
| Click Listen | Audio player appears |
| Click Clear | Input and result empty |
| Turn off internet | Network error message |
| Narrow the browser window | Columns stack |

## Upload to GitHub
1. Install Git and create a GitHub account.
2. On GitHub, create an empty repository named `CodeAlpha_LanguageTranslator` (no README).
3. In the project folder run:

       git init
       git add .
       git status
       git commit -m "Add language translator"
       git branch -M main
       git remote add origin https://github.com/YOUR_USERNAME/CodeAlpha_LanguageTranslator.git
       git push -u origin main

If Git asks who you are, set `git config --global user.name` and `user.email`, then commit again.

## Put it online (optional)
Push to GitHub, then create an app at share.streamlit.io with `app.py` as the main file.

## Screenshots
![Home page](screenshot.png)

## Future improvements
Translation history, document translation, voice input.

## Note
Listen uses gTTS, an unofficial library that sends the translated text to Google's speech service. It needs internet and needs no key.
