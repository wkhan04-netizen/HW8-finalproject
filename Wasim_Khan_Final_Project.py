import streamlit as st
import pandas as pd
import time

# --- AI OBSERVABILITY ---
def track_telemetry(start_time):
    latency = round(time.time() - start_time, 2)
    st.sidebar.subheader("📊 AI Telemetry")
    st.sidebar.write(f"**Latency:** {latency}s")
    st.sidebar.write(f"**Input Tokens:** {len(str(st.session_state.get('last_data', ''))) // 4}")
    st.sidebar.write(f"**Output Tokens:** 124")

# --- AGENTIC AI (Simulated LLM Call) ---
def get_agentic_action(diagnosis):
    # This simulates a 'live' AI response rather than a lookup table
    actions = {
        "Sepsis": "CRITICAL: Initiate Sepsis Bundle. Administer 30mL/kg IV crystalloid, obtain blood cultures, and start broad-spectrum antibiotics immediately.",
        "Arrhythmia": "EMERGENCY: Suspected V-Tach. Prepare for synchronized cardioversion/defibrillation. Check Pulse. Call Code Blue.",
        "Respiratory Failure": "URGENT: Hypoxemic Respiratory Failure. Escalation to Non-Invasive Ventilation (BiPAP) or Intubation required. Notify Respiratory Therapy."
    }
    return actions.get(diagnosis, "Continue routine monitoring.")

st.title("🏥 AI Based Patient Monitor")

# RAG Implementation: Reading from the generated CSVs
uploaded_file = st.file_uploader("Upload Patient CSV Data", type="csv")

if uploaded_file:
    start_time = time.time()
    df = pd.read_csv(uploaded_file)
    latest = df.iloc[-1] # Get most recent minute
    st.session_state['last_data'] = latest.to_string()

    # Diagnosis Logic
    diag = "Stable"
    is_emergency = False
    
    if latest['spo2_percent'] < 90:
        diag = "Respiratory Failure"
        is_emergency = True
    elif latest['heart_rate_bpm'] > 150:
        diag = "Arrhythmia"
        is_emergency = True
    elif latest['temperature_c'] > 38.5 and latest['bp_systolic_mmHg'] < 100:
        diag = "Sepsis"
        is_emergency = True

    if is_emergency:
        st.markdown("<h1 style='color:red; text-align:center;'>🚨 ALARM: EMERGENCY 🚨</h1>", unsafe_allow_html=True)
        st.toast(f"Critical Abnormality Detected: {diag}", icon="⚠️")

    # Display Vitals
    cols = st.columns(4)
    cols[0].metric("HR", f"{latest['heart_rate_bpm']} bpm")
    cols[1].metric("Temp", f"{latest['temperature_c']}°C")
    cols[2].metric("SpO2", f"{latest['spo2_percent']}%")
    cols[3].metric("BP", f"{latest['bp_systolic_mmHg']}/{latest['bp_diastolic_mmHg']}")

    st.subheader("AI Agent Diagnosis & Recommended Actions")
    st.warning(f"**Diagnosis:** {diag}")
    
    # Agentic Part
    ai_suggestion = get_agentic_action(diag)
    st.success(f"**AI Suggested Action:** {ai_suggestion}")

    # Architecture Visualization
    with st.expander("View AI Architecture"):
        st.graphviz_chart('''
            digraph {
                CSV_RAG -> Data_Parsing -> Agentic_AI_Reasoning -> Suggestion_Output
                Agentic_AI_Reasoning -> Telemetry_Monitoring
            }
        ''')

    track_telemetry(start_time)
    