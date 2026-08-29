"""
Main Streamlit application for MediGuide AI.
Provides a professional, beginner-friendly UI while keeping business logic in src/.
"""
import streamlit as st

# Import configuration, caching, chains, and utilities from src/
from src.config import FORM_OPTIONS
from src.cache_manager import configure_caching
from src.chains import perform_structured_assessment, stream_narrative
from src.utils import parse_llm_json

# ==============================================================================
# 1. PAGE CONFIGURATION & CONSTANTS
# ==============================================================================
st.set_page_config(
    page_title="MediGuide AI",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Mandatory safety disclaimer that must appear on every screen
DISCLAIMER_TEXT = """
**IMPORTANT MEDICAL & SAFETY NOTICE**
This application is an **educational AI prototype only**. It is **NOT** a replacement for a licensed doctor, professional medical diagnosis, emergency services, or medical treatment. It will never present a confirmed diagnosis. Always consult a qualified healthcare professional. 
**If you are experiencing a medical emergency, seek help immediately.**
"""

# ==============================================================================
# 2. SIDEBAR
# ==============================================================================
with st.sidebar:
    st.title("⚕️ MediGuide AI")
    st.caption("AI-Powered Medical Symptom Assessment and Patient Guidance Assistant")
    
    # Prominent disclaimer in the sidebar
    st.error(DISCLAIMER_TEXT)
    
    st.header("⚙️ Configuration")
    
    # Model Configuration Display
    st.info("**Model**: `gpt-4o-mini`\n\nOptimized for cost-efficient analysis.")
    
    # Caching Selection
    cache_selection = st.selectbox(
        "Caching Mode",
        options=["None", "In-Memory", "SQLite"],
        index=1,
        help="Select caching mechanism. SQLite survives app restarts. In-Memory is fastest."
    )
    
    # Apply global caching configuration based on UI selection
    configure_caching(cache_selection)

# ==============================================================================
# 3. MAIN AREA: PATIENT FORM
# ==============================================================================
st.title("Medical Symptom Assessment")

# Disclaimer in the main area
st.warning(DISCLAIMER_TEXT)

# Wrap inputs in a Streamlit Form
with st.form("patient_form"):
    st.subheader("1. Patient Information")
    col1, col2 = st.columns(2)
    with col1:
        age = st.text_input("Patient Age", placeholder="e.g., 45")
    with col2:
        gender = st.selectbox("Gender", options=FORM_OPTIONS["genders"])
        
    st.subheader("2. Symptoms & Context")
    symptoms = st.multiselect("Select Symptoms", options=FORM_OPTIONS["symptoms_list"])
    free_text_symptoms = st.text_area("Additional/Other Symptoms (Optional)", placeholder="Describe any other symptoms not listed above...")
    
    col3, col4 = st.columns(2)
    with col3:
        duration = st.selectbox("Duration of symptoms", options=FORM_OPTIONS["durations"])
    with col4:
        severity = st.slider("Severity Level (1-10)", min_value=1, max_value=10, value=5, help="1 = Mild, 10 = Most Severe")
        
    st.subheader("3. Medical History")
    conditions = st.text_area("Existing Medical Conditions", placeholder="e.g., Asthma, Hypertension (Optional)")
    medications = st.text_area("Current Medications", placeholder="e.g., Lisinopril, Ibuprofen (Optional)")
    notes = st.text_area("Additional Notes", placeholder="Any other relevant information (Optional)")
    
    st.subheader("4. Preferences")
    language = st.selectbox("Preferred Answer Language", options=FORM_OPTIONS["languages"])
    
    # Submit button
    submitted = st.form_submit_button("Assess Symptoms", type="primary")

# ==============================================================================
# 4. SUBMISSION LOGIC & RESULTS DASHBOARD
# ==============================================================================
if submitted:
    # Validation: Do not call OpenAI API if symptoms are empty
    if not symptoms and not free_text_symptoms.strip():
        st.warning("⚠️ **Validation Error**: Please select at least one symptom or describe it in the text box before submitting.")
    else:
        # Prepare inputs for the chains
        all_symptoms = ", ".join(symptoms)
        if free_text_symptoms.strip():
            all_symptoms += f", {free_text_symptoms.strip()}"
            
        patient_inputs = {
            "age": age if age else "Not provided",
            "gender": gender,
            "symptoms": all_symptoms,
            "duration": duration,
            "severity": str(severity),
            "conditions": conditions if conditions else "None reported",
            "medications": medications if medications else "None reported",
            "notes": notes if notes else "None",
            "language": language
        }
        
        st.markdown("---")
        st.header("📋 Assessment Dashboard")
        
        # Medical disclaimer clearly visible in the results area
        st.error(DISCLAIMER_TEXT)
        
        with st.spinner("Consulting knowledge base..."):
            try:
                # Execute Structured LLM Chain
                raw_json_response = perform_structured_assessment(patient_inputs)
                
                # Safely parse and validate the JSON
                results = parse_llm_json(raw_json_response)
                
                # --- A. Urgency Level ---
                urgency = results.get("urgency_level", "MEDIUM")
                if urgency == "EMERGENCY":
                    st.error(f"🚨 **URGENCY LEVEL: {urgency}** - SEEK EMERGENCY MEDICAL HELP IMMEDIATELY!")
                elif urgency == "HIGH":
                    st.warning(f"⚠️ **URGENCY LEVEL: {urgency}** - Please consult a doctor promptly.")
                elif urgency == "MEDIUM":
                    st.info(f"⚠️ **URGENCY LEVEL: {urgency}** - Monitor symptoms and consult a doctor if they persist.")
                else:
                    st.success(f"✅ **URGENCY LEVEL: {urgency}** - Keep monitoring your symptoms.")
                
                # --- B. Patient Symptom Summary ---
                st.subheader("Patient Symptom Summary")
                st.info(results.get("summary", "No summary generated."))
                
                # --- C. Streaming AI Narrative ---
                st.subheader("AI-Generated General Information")
                narrative_placeholder = st.empty()
                with narrative_placeholder:
                    # Uses the stream() generator to provide typing effect
                    st.write_stream(stream_narrative(patient_inputs))
                
                # --- D. Detailed Structured Information (Tabs) ---
                tab1, tab2, tab3 = st.tabs(["Possible Conditions", "Next Steps & Questions", "Warning Signs"])
                
                with tab1:
                    st.info("💡 **EDUCATIONAL PURPOSES ONLY - NOT A DIAGNOSIS**")
                    conditions_list = results.get("possible_conditions", [])
                    if conditions_list:
                        for cond in conditions_list:
                            with st.expander(f"📌 {cond.get('name', 'Unknown')}"):
                                st.write(f"**Reason:** {cond.get('reason', 'No reason provided')}")
                    else:
                        st.write("No specific educational conditions were identified.")
                        
                with tab2:
                    col_steps, col_q = st.columns(2)
                    with col_steps:
                        st.subheader("Recommended Next Steps")
                        for step in results.get("recommended_next_steps", []):
                            st.write(f"- {step}")
                    with col_q:
                        st.subheader("Questions for Doctor")
                        for q in results.get("questions_for_doctor", []):
                            st.write(f"- {q}")
                            
                with tab3:
                    st.subheader("⚠️ Warning Signs")
                    st.write("Seek immediate attention if you experience any of the following:")
                    for sign in results.get("warning_signs", []):
                        st.error(f"- {sign}")
                        
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")
                st.write("Please check your API key and network connection.")
