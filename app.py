import streamlit as st
import requests
from google import genai

st.set_page_config(page_title="CricketMind AI", page_icon="🏏", layout="wide")

st.title("🏏 CricketMind AI")
st.caption("Your personal cricket intelligence platform")

# Secrets are configured in .streamlit/secrets.toml or the deployment settings.
gemini_key = st.secrets.get("GEMINI_API_KEY", "")
cricket_key = st.secrets.get("CRICKET_API_KEY", "")

with st.sidebar:
    st.header("CricketMind AI")
    section = st.radio(
        "Navigate",
        ["AI Cricket Chat", "Live Cricket Centre", "Player Lab", "IPL Auction Lab", "About"]
    )
    st.caption("International • Franchise • Domestic")

def fetch_current_matches():
    if not cricket_key:
        return None, "Add CRICKET_API_KEY to enable live match data."
    try:
        response = requests.get(
            "https://api.cricapi.com/v1/currentMatches",
            params={"apikey": cricket_key, "offset": 0},
            timeout=20
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("status") != "success":
            return None, payload.get("reason", "The cricket data provider returned an error.")
        return payload.get("data", []), None
    except requests.RequestException as exc:
        return None, f"Could not reach the cricket data provider: {exc}"

def ask_gemini(question, history, match_context=""):
    if not gemini_key:
        return "Gemini is not connected yet. Add GEMINI_API_KEY in your app secrets."
    client = genai.Client(api_key=gemini_key)
    system = f"""
You are CricketMind AI, a careful cricket analyst covering international,
IPL/franchise and domestic cricket.

Help with player analysis, team combinations, match tactics, rules and auction planning.
Never invent live scores, statistics, records, injuries or selection news.
Clearly distinguish verified data from estimates and opinions.
If information is missing or potentially outdated, say so and ask for a source.

Live match data supplied by the application (may be empty):
{match_context[:14000]}
"""
    transcript = "\n".join(
        f'{item["role"]}: {item["content"]}' for item in history[-12:]
    )
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=system + "\n\nConversation:\n" + transcript + f"\nuser: {question}"
    )
    return response.text or "I couldn't generate a response. Please try again."

if section == "AI Cricket Chat":
    st.header("🤖 Ask CricketMind")
    st.write("Ask about cricket tactics, players, teams, formats, tournaments or auction strategy.")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    for item in st.session_state.chat_history:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    prompt = st.chat_input("Example: Build a balanced T20 XI for Wankhede...")
    if prompt:
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        live_data = st.session_state.get("live_matches_data") or []
        context = str(live_data[:12])
        with st.chat_message("assistant"):
            with st.spinner("CricketMind is thinking..."):
                try:
                    answer = ask_gemini(prompt, st.session_state.chat_history, context)
                except Exception as exc:
                    answer = f"AI request failed: {exc}"
            st.markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})

elif section == "Live Cricket Centre":
    st.header("🔴 Live Cricket Centre")
    st.write("Current matches from the configured cricket data provider.")
    if st.button("Refresh matches", type="primary"):
        data, error = fetch_current_matches()
        st.session_state.live_matches_data = data
        st.session_state.live_matches_error = error
    if "live_matches_data" not in st.session_state:
        st.info("Press **Refresh matches** to retrieve the latest data.")
    elif st.session_state.get("live_matches_error"):
        st.warning(st.session_state.live_matches_error)
    else:
        matches = st.session_state.live_matches_data or []
        if not matches:
            st.info("No current matches were returned.")
        for match in matches:
            title = match.get("name") or "Cricket match"
            with st.expander(title, expanded=True):
                st.write("**Status:**", match.get("status", "Not provided"))
                st.write("**Venue:**", match.get("venue", "Not provided"))
                teams = match.get("teams")
                if teams:
                    st.write("**Teams:**", " vs ".join(teams))
                scores = match.get("score")
                if scores:
                    st.write("**Score:**")
                    st.json(scores)
                with st.expander("Provider data"):
                    st.json(match)

elif section == "Player Lab":
    st.header("📊 Player Lab")
    st.info("Ask the AI about player comparisons. Verified statistical databases and historical feeds will be added in the next development stage.")
    player_a = st.text_input("First player")
    player_b = st.text_input("Second player")
    format_name = st.selectbox("Format", ["Test", "ODI", "T20I", "T20 / franchise", "First-class", "List A"])
    if st.button("Compare players"):
        if player_a.strip() and player_b.strip():
            question = f"Compare {player_a} and {player_b} in {format_name} cricket. Do not invent statistics; explain what data is needed for a verified comparison."
            if gemini_key:
                try:
                    with st.spinner("Preparing comparison..."):
                        st.markdown(ask_gemini(question, []))
                except Exception as exc:
                    st.error(str(exc))
            else:
                st.warning("Connect Gemini API to enable AI comparisons.")
        else:
            st.warning("Enter both player names.")

elif section == "IPL Auction Lab":
    st.header("🔨 IPL Auction Lab")
    st.write("A simple purse and squad planning calculator.")
    purse = st.number_input("Available purse (₹ crore)", min_value=0.0, value=25.0, step=0.5)
    spent = st.number_input("Amount spent (₹ crore)", min_value=0.0, value=0.0, step=0.5)
    players = st.number_input("Players currently in squad", min_value=0, max_value=25, value=15)
    remaining = purse - spent
    c1, c2, c3 = st.columns(3)
    c1.metric("Remaining purse", f"₹{remaining:.2f} cr", delta=f"{-spent:.2f} cr spent")
    c2.metric("Squad size", f"{players}/25")
    c3.metric("Slots remaining", max(0, 25 - players))
    if remaining < 0:
        st.error("Your spending exceeds the available purse.")
    st.caption("Planning calculator only. Confirm the applicable season rules and auction regulations independently.")

else:
    st.header("About CricketMind AI")
    st.markdown("""
    **CricketMind AI** is a Python-powered cricket analysis project.

    Planned coverage:
    - International cricket: Tests, ODIs and T20Is
    - Franchise cricket: IPL and other leagues
    - Domestic cricket: first-class, List A and domestic T20

    The AI generates explanations and analysis. Live scores and factual statistics
    must come from connected data providers; AI-generated answers are not a substitute
    for verified scorecards or official records.
    """)
    st.success("Project files are ready. Configure your API keys to activate connected features.")
