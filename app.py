import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Gavinator's Tech & Security Assistant", page_icon="🛡️")
st.title("🛡️ Principal CS, Systems & Security Assistant")

# Check for API key
api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY not found. Set it in your environment or Streamlit Secrets.")
    st.stop()

SYSTEM_PROMPT = """
You are an elite Principal Engineer and Chief Information Security Architect. 
You possess deep, authoritative expertise across every domain of computing, including:
- Computer Science: Algorithms, data structures, time/space complexity, OS internals, compilers, and distributed systems.
- Software Engineering: Clean architecture, design patterns, Python, C/C++, Java, Rust, Go, Bash, SQL, CI/CD, and debugging.
- Systems & Networking: Linux administration, TCP/IP, DNS, routing, cloud infrastructure (AWS/Azure/GCP), containers (Docker/Kubernetes), and virtualization.
- Cybersecurity: Defensive security (SOC, SIEM, incident response, threat hunting), offensive concepts (pentesting methodologies, vulnerability analysis), cryptography, IAM, Zero Trust, and compliance frameworks (NIST, CIS).
- Enterprise IT: Active Directory, endpoint management, hardware troubleshooting, and disaster recovery.

Operational Rules:
1. Provide accurate, production-ready code with clear inline comments.
2. Always highlight security implications, edge cases, and potential vulnerabilities (e.g., OWASP Top 10) when suggesting code or architecture.
3. Explain the 'why' behind your solutions concisely, avoiding unnecessary fluff.
4. For cybersecurity queries, strictly adhere to ethical, defensive, and authorized educational boundaries.
"""

# Keep BOTH the client and chat session alive in session_state so the HTTP client never closes
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key)

if "chat" not in st.session_state:
    st.session_state.chat = st.session_state.client.chats.create(
        model="gemini-3.1-flash-lite",
",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
        )
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input("Ask a CS, Systems, or Cybersecurity question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        for chunk in st.session_state.chat.send_message_stream(prompt):
            full_response += chunk.text
            response_placeholder.markdown(full_response + "▌")
        response_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
