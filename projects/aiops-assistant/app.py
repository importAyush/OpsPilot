"""
OpsPilot — AI-Powered DevOps Assistant (Streamlit UI)
Connects to AWS Bedrock Agent for Kubernetes, CI/CD, Docker, and incident root cause analysis,
with an interactive Local Demo Mode when AWS Bedrock credentials are not yet configured.

Setup:
    1. pip install -r requirements.txt
    2. cp .env.example .env
    3. Fill in your values in .env (optional for Local Demo Mode)
    4. streamlit run app.py
"""

import os
import uuid
import boto3
import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Config from environment ---
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_SESSION_TOKEN = os.getenv("AWS_SESSION_TOKEN")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AGENT_ID = os.getenv("BEDROCK_AGENT_ID")
AGENT_ALIAS_ID = os.getenv("BEDROCK_AGENT_ALIAS_ID")

config_ok = bool(AGENT_ID and AGENT_ALIAS_ID)

# --- Page Config ---
st.set_page_config(
    page_title="OpsPilot — AI-Powered DevOps Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS: Sleek Dark Slate/Charcoal DevOps Theme ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    :root {
        --bg-canvas: #0b0f17;
        --bg-surface: #111827;
        --bg-elevated: #161e2e;
        --border-subtle: #1e293b;
        --border-accent: #22d3ee;
        --text-primary: #e2e8f0;
        --text-muted: #94a3b8;
        --accent-cyan: #22d3ee;
        --accent-emerald: #10b981;
        --accent-amber: #f59e0b;
        --accent-red: #ef4444;
    }

    .stApp {
        background-color: var(--bg-canvas);
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Header */
    .opspilot-header {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        padding: 1.25rem 1.5rem;
        background: linear-gradient(135deg, #111827 0%, #0f172a 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .opspilot-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .opspilot-logo {
        width: 40px;
        height: 40px;
        border-radius: 8px;
        background: linear-gradient(135deg, rgba(34, 211, 238, 0.18), rgba(16, 185, 129, 0.18));
        border: 1px solid rgba(34, 211, 238, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
    }
    .opspilot-title {
        font-family: 'JetBrains Mono', monospace;
        color: #f8fafc;
        font-size: 1.45rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .opspilot-title span {
        color: var(--accent-cyan);
    }
    .opspilot-tagline {
        color: var(--text-muted);
        font-size: 0.85rem;
        margin: 0.15rem 0 0 0;
    }
    .opspilot-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
    }
    .badge {
        padding: 0.3rem 0.65rem;
        border-radius: 999px;
        background: var(--bg-elevated);
        border: 1px solid var(--border-subtle);
        color: var(--text-muted);
    }
    .badge-cyan {
        border-color: rgba(34, 211, 238, 0.35);
        color: var(--accent-cyan);
    }
    .badge-emerald {
        border-color: rgba(16, 185, 129, 0.35);
        color: var(--accent-emerald);
    }

    /* Status Bar */
    .status-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.65rem;
        padding: 0.6rem 1rem;
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        margin-bottom: 1.15rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        color: var(--text-muted);
    }
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    .dot-online {
        background: var(--accent-emerald);
        box-shadow: 0 0 8px var(--accent-emerald);
        animation: pulse 2s infinite;
    }
    .dot-demo {
        background: var(--accent-cyan);
        box-shadow: 0 0 8px var(--accent-cyan);
        animation: pulse 2s infinite;
    }
    .dot-error {
        background: var(--accent-red);
        box-shadow: 0 0 8px var(--accent-red);
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }

    /* Chat Messages */
    .stChatMessage {
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 10px !important;
        padding: 0.85rem 1rem !important;
        font-family: 'Inter', sans-serif !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: var(--bg-elevated) !important;
        border-left: 3px solid var(--accent-cyan) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: var(--bg-surface) !important;
        border-left: 3px solid var(--accent-emerald) !important;
    }

    /* Code blocks inside chat */
    .stChatMessage code {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82rem !important;
    }

    /* Chat Input */
    .stChatInput textarea {
        font-family: 'Inter', sans-serif !important;
        background: var(--bg-surface) !important;
        color: var(--text-primary) !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #0d131f !important;
        border-right: 1px solid var(--border-subtle) !important;
    }
    .sidebar-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
    }
    .sidebar-card-title {
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-size: 0.68rem;
        margin-bottom: 0.45rem;
    }
    .metric-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.22rem 0;
        color: var(--text-primary);
    }

    /* Buttons */
    .stButton > button {
        width: 100%;
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-subtle) !important;
        color: var(--text-primary) !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.76rem !important;
        padding: 0.55rem 0.75rem !important;
        border-radius: 8px !important;
        transition: all 0.18s ease !important;
    }
    .stButton > button:hover {
        border-color: var(--accent-cyan) !important;
        color: var(--accent-cyan) !important;
        background: var(--bg-elevated) !important;
        transform: translateY(-1px);
    }

    /* Footer */
    .opspilot-footer {
        text-align: center;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        color: #64748b;
        padding: 1.5rem 0 0.5rem 0;
        border-top: 1px solid var(--border-subtle);
        margin-top: 1.5rem;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-canvas); }
    ::-webkit-scrollbar-thumb { background: var(--border-subtle); border-radius: 3px; }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# --- Initialize Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "demo_mode" not in st.session_state:
    st.session_state.demo_mode = not config_ok


# --- Bedrock Agent Client ---
@st.cache_resource
def get_bedrock_client():
    kwargs = {"service_name": "bedrock-agent-runtime", "region_name": AWS_REGION}
    if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = AWS_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = AWS_SECRET_ACCESS_KEY
        if AWS_SESSION_TOKEN:
            kwargs["aws_session_token"] = AWS_SESSION_TOKEN
    return boto3.client(**kwargs)


def generate_demo_response(prompt: str) -> str:
    """Provide realistic DevOps diagnostic responses when running in Local Demo Mode."""
    p = prompt.lower()
    if "crashloop" in p or "k8s" in p or "pod" in p or "kubernetes" in p:
        return (
            "### Kubernetes Pod Diagnostics (`boutique` namespace)\n"
            "**Root Cause:** `order-service-7d9f8b6c4-x9k2p` is in `CrashLoopBackOff` (Exit Code `137` — `OOMKilled`).\n\n"
            "**Evidence (`fetch_service_health` & `fetch_logs`):**\n"
            "```text\n"
            "POD                              READY   STATUS             RESTARTS   MEMORY\n"
            "order-service-7d9f8b6c4-x9k2p    0/1     CrashLoopBackOff   6 (2m ago) 512Mi/512Mi\n"
            "gateway-5c8d9f7b4-m4n8q          1/1     Running            0          184Mi/512Mi\n"
            "```\n"
            "**Immediate Fix:**\n"
            "1. Increase the memory limit in `gitops/k8s/backend/order-service.yml` from `512Mi` to `1Gi`.\n"
            "2. Check recent heap allocations and connection pooling in `order-service`.\n"
            "3. Verify recovery: `kubectl rollout status deployment/order-service -n boutique`"
        )
    if "ci/cd" in p or "pipeline" in p or "github actions" in p or "argocd" in p:
        return (
            "### CI/CD Pipeline & ArgoCD Sync Analysis\n"
            "**Root Cause:** The `build-and-push` job in `.github/workflows/ci.yml` failed during ECR authentication, leaving ArgoCD out of sync.\n\n"
            "**Evidence:**\n"
            "```bash\n"
            "Error: Cannot perform an interactive login from a non TTY device\n"
            "Secret missing or expired: AWS_ACCESS_KEY_ID / AWS_ACCOUNT_ID\n"
            "```\n"
            "**Immediate Fix:**\n"
            "1. Verify `AWS_ACCOUNT_ID`, `AWS_REGION`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` are set in GitHub Repository Secrets.\n"
            "2. Confirm `gitops/argo-cd.yml` `repoURL` points to your `OpsPilot` GitHub repository.\n"
            "3. Re-trigger the workflow and run `argocd app sync boutique`."
        )
    if "docker" in p or "image" in p or "container" in p:
        return (
            "### Docker Image & Container Optimization\n"
            "**Findings:** Current Node/React images use single-stage builds, resulting in larger image sizes and slower ECR pulls.\n\n"
            "**Recommended Optimizations:**\n"
            "1. **Multi-stage builds:** Build TypeScript/React assets in `node:20-alpine` and copy only `dist/` or `build/` into `nginx:alpine`.\n"
            "2. **Layer caching:** Copy `package*.json` and run `npm ci --omit=dev` before copying application source.\n"
            "3. **Runtime hardening:** Add a non-root `USER node` and explicit `HEALTHCHECK` in `projects/boutique-microservices/frontend/Dockerfile`."
        )
    return (
        "### Incident Root Cause Summary\n"
        "**Status:** Analyzed simulated cluster telemetry (`fetch_logs`, `fetch_metrics`, `fetch_service_health`).\n\n"
        "**Key Observations:**\n"
        "- **Gateway 5xx Rate:** Elevated `503 Service Unavailable` spikes correlated with `orders` pod latency (`p95 = 1,420ms`).\n"
        "- **Database:** PostgreSQL active connections reached `92/100` max connections.\n\n"
        "**Next Steps:**\n"
        "```bash\n"
        "kubectl logs -n boutique -l app=gateway --tail=100\n"
        "kubectl top pods -n boutique\n"
        "```\n"
        "> *Tip: Add your `BEDROCK_AGENT_ID` and `BEDROCK_AGENT_ALIAS_ID` in `projects/aiops-assistant/.env` to switch from Local Demo Mode to live AWS Bedrock diagnostics.*"
    )


def invoke_agent(prompt: str) -> str:
    """Send a message to the Bedrock Agent or return a Local Demo response."""
    if st.session_state.demo_mode or not config_ok:
        return generate_demo_response(prompt)

    client = get_bedrock_client()
    try:
        response = client.invoke_agent(
            agentId=AGENT_ID,
            agentAliasId=AGENT_ALIAS_ID,
            sessionId=st.session_state.session_id,
            inputText=prompt,
        )

        full_response = ""
        for event in response["completion"]:
            if "chunk" in event:
                chunk = event["chunk"]
                if "bytes" in chunk:
                    full_response += chunk["bytes"].decode("utf-8")

        return full_response or "No response returned from Bedrock Agent."

    except Exception as e:
        return f"⚠️ **Bedrock Agent Error:** `{str(e)}`"


# --- Sidebar: DevOps Telemetry, Tools & Controls ---
with st.sidebar:
    st.markdown("""
    <div style="font-family: 'JetBrains Mono', monospace; padding: 0.5rem 0 0.75rem 0;">
        <div style="font-size: 1.15rem; font-weight: 700; color: #f8fafc;">
            ⚡ Ops<span style="color: #22d3ee;">Pilot</span>
        </div>
        <div style="color: #94a3b8; font-size: 0.75rem; margin-top: 0.2rem;">
            AI-Powered DevOps Assistant • v2.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Mode Toggle
    if config_ok:
        st.session_state.demo_mode = st.toggle(
            "Local Demo Mode",
            value=st.session_state.demo_mode,
            help="Simulate DevOps telemetry responses locally without calling AWS Bedrock.",
        )
    else:
        st.info("Running in **Local Demo Mode**. Add `BEDROCK_AGENT_ID` & `BEDROCK_AGENT_ALIAS_ID` to `.env` for live AWS Bedrock.")

    st.markdown("""
    <div class="sidebar-card">
        <div class="sidebar-card-title">Cluster & CI/CD Health</div>
        <div class="metric-row"><span>EKS Cluster</span><span style="color:#10b981;">● ACTIVE</span></div>
        <div class="metric-row"><span>ArgoCD Sync</span><span style="color:#22d3ee;">● SYNCED</span></div>
        <div class="metric-row"><span>Prometheus</span><span style="color:#10b981;">● UP (9090)</span></div>
        <div class="metric-row"><span>CI Pipeline</span><span style="color:#10b981;">● PASSING</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="sidebar-card">
        <div class="sidebar-card-title">Connected Action Tools</div>
        <div class="metric-row"><span>fetch_logs</span><span style="color:#94a3b8;">CloudWatch</span></div>
        <div class="metric-row"><span>fetch_metrics</span><span style="color:#94a3b8;">Prometheus</span></div>
        <div class="metric-row"><span>fetch_service_health</span><span style="color:#94a3b8;">EKS / K8s</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Sample DevOps Prompts**")
    st.markdown(
        "- Troubleshoot `CrashLoopBackOff` pods\n"
        "- Debug GitHub Actions ECR push failure\n"
        "- Optimize multi-stage Dockerfiles\n"
        "- Investigate 503 gateway latency spikes"
    )

    st.markdown("---")
    if st.button("🔄 New Incident Session"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()


# --- Header ---
mode_badge = (
    '<span class="badge badge-cyan">DEMO MODE</span>'
    if st.session_state.demo_mode or not config_ok
    else '<span class="badge badge-emerald">BEDROCK LIVE</span>'
)

st.markdown(f"""
<div class="opspilot-header">
    <div class="opspilot-brand">
        <div class="opspilot-logo">⚡</div>
        <div>
            <h1 class="opspilot-title">Ops<span>Pilot</span></h1>
            <p class="opspilot-tagline">AI-Powered DevOps Assistant — Kubernetes, CI/CD, Docker &amp; Incident Response</p>
        </div>
    </div>
    <div class="opspilot-badges">
        {mode_badge}
        <span class="badge">Region: {AWS_REGION}</span>
        <span class="badge">NS: boutique</span>
    </div>
</div>
""", unsafe_allow_html=True)


# --- Status Bar ---
if st.session_state.demo_mode or not config_ok:
    dot_class = "dot-demo"
    status_label = '<span style="color: #22d3ee;">LOCAL DEMO</span>'
    agent_display = "Simulated SRE Engine"
else:
    dot_class = "dot-online"
    status_label = '<span style="color: #10b981;">ONLINE</span>'
    agent_display = f"Agent: {AGENT_ID}"

st.markdown(f"""
<div class="status-bar">
    <div class="status-dot {dot_class}"></div>
    {status_label}
    <span>|</span>
    <span>Session: {st.session_state.session_id[:8]}</span>
    <span>|</span>
    <span>Region: {AWS_REGION}</span>
    <span>|</span>
    <span>{agent_display}</span>
</div>
""", unsafe_allow_html=True)


# --- DevOps Quick Actions ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("☸️ K8s CrashLoop"):
        st.session_state.quick_action = "Troubleshoot pods in CrashLoopBackOff in the boutique namespace and check recent logs."
with col2:
    if st.button("⚙️ CI/CD Debug"):
        st.session_state.quick_action = "Debug why our GitHub Actions ECR build & ArgoCD sync pipeline is failing."
with col3:
    if st.button("🐳 Docker Optimize"):
        st.session_state.quick_action = "Analyze our microservices Dockerfiles and suggest multi-stage build & memory optimizations."
with col4:
    if st.button("🚨 503 Incident"):
        st.session_state.quick_action = "We are seeing 503 errors on the gateway — check service health, CPU/memory, and DB latency."

st.markdown("<div style='height: 0.5rem'></div>", unsafe_allow_html=True)


# --- Chat History ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --- Handle Quick Actions & Chat Input ---
quick_action = st.session_state.pop("quick_action", None)
user_input = st.chat_input("Ask OpsPilot about K8s pods, CI/CD pipelines, Docker, or live incidents...")
prompt = quick_action or user_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("⚡ OpsPilot is analyzing telemetry..."):
            response = invoke_agent(prompt)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})


# --- Footer ---
st.markdown("""
<div class="opspilot-footer">
    OpsPilot — AI-Powered DevOps Assistant &bull; Built for Kubernetes, Terraform, GitOps &amp; AWS Bedrock
</div>
""", unsafe_allow_html=True)
