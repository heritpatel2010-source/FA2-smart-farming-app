# AgroNova AI — Smart Farming Assistant

## Files
- `app.py`: Streamlit application.
- `requirements.txt`: Python dependencies.
- `.streamlit/secrets.toml.example`: Example API-key configuration.

## Run locally
1. Install Python 3.10+.
2. Run `pip install -r requirements.txt`.
3. Create `.streamlit/secrets.toml` with:
   `GEMINI_API_KEY = "YOUR_ACTUAL_GEMINI_API_KEY"`
4. Run `streamlit run app.py`.

Get a Gemini API key at https://aistudio.google.com/. Keep it private.

## Deploy on Streamlit Community Cloud
Upload `app.py`, `requirements.txt`, and `README.md` to GitHub.
In Streamlit Community Cloud select your repository, branch `main`, and
main file `app.py`. Add `GEMINI_API_KEY` in the app's Secrets settings.

## Limitations
This prototype does not fetch live weather, market prices, farm sensor data,
or independently diagnose crop problems. Verify important advice locally.
link of the app  AgroNova AI — Smart Farming Assistant is -https://fa2-smart-farming-app-dqhodq7f6mzbpsdgfbysiz.streamlit.app/
