# CricketMind AI

A beginner-friendly Streamlit cricket assistant for international, franchise and domestic cricket.

## Run locally or in a cloud Python workspace

1. Install Python 3.11+.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create `.streamlit/secrets.toml` using `.streamlit/secrets.toml.example` as a template.
4. Add your own Gemini and cricket data API keys. Never commit secrets to GitHub.
5. Run:
   ```bash
   streamlit run app.py
   ```

## Included
- Gemini-powered cricket chat
- Current-match data integration using the CricAPI currentMatches endpoint
- Player comparison starter interface
- IPL auction purse calculator

## Notes
- Live scores require a valid provider API key and an active plan/allowance.
- AI responses may be wrong; verify statistics and match facts against trusted scorecards.
- The project does not contain API keys.
