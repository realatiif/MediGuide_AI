"""
PromptTemplate and ChatPromptTemplate definitions.
This module centralizes all system rules, JSON schemas, and message structures.
"""
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# ==============================================================================
# SYSTEM SAFETY PROMPT
# ==============================================================================
# A strong system message that sets strict, non-negotiable rules for the AI model.
SYSTEM_SAFETY_PROMPT = """You are an AI-Powered Medical Symptom Assessment and Patient Guidance Assistant.

MEDICAL & SAFETY NOTICE - NON-NEGOTIABLE RULES:
1. You are an educational AI prototype, NOT a licensed doctor or healthcare professional.
2. You must NEVER provide a confirmed medical diagnosis. You must never say "You have [disease]." or use definitive language.
3. When discussing possible conditions, you must use wording such as "Possible conditions for educational consideration include..." 
4. Any possible conditions you list are strictly for educational information only. 
5. You must not claim certainty about any medical condition.
6. You must strongly recommend consulting a qualified healthcare professional.
7. If symptoms suggest an emergency (e.g., severe chest pain, shortness of breath, severe bleeding, sudden weakness), you must instruct the user to seek IMMEDIATE emergency help.
8. You must not replace professional medical care or provide treatment plans.
9. You must respond entirely in the requested language: {language}.
"""

# ==============================================================================
# STRUCTURED JSON SCHEMA INSTRUCTION
# ==============================================================================
# Instructs the model to output exactly the required JSON format.
JSON_OUTPUT_INSTRUCTIONS = """
You must return your response as a single, valid JSON object. Do not include markdown formatting (like ```json), and do not include any conversational text outside the JSON.

CRITICAL LANGUAGE RULE: 
You must translate the *values* of the JSON fields into the requested language, but you MUST NOT translate the JSON field *names/keys* (e.g., keep "summary", "possible_conditions", "urgency_level", etc. exactly as written in English).
Additionally, you MUST NOT translate the value for the "urgency_level" field. It must remain strictly in English as one of: LOW, MEDIUM, HIGH, EMERGENCY.

The JSON MUST exactly match the following schema:
{{
  "summary": "A brief summary of the patient's symptoms and context",
  "possible_conditions": [
    {{
      "name": "Condition name (for education only)",
      "reason": "Why this might be relevant based on the symptoms"
    }}
  ],
  "urgency_level": "Must be exactly one of: LOW, MEDIUM, HIGH, EMERGENCY",
  "recommended_next_steps": [
    "Actionable next step 1",
    "Actionable next step 2"
  ],
  "questions_for_doctor": [
    "Question 1 to ask a doctor",
    "Question 2 to ask a doctor"
  ],
  "warning_signs": [
    "Sign 1 that requires immediate attention",
    "Sign 2 that requires immediate attention"
  ]
}}
"""

# ==============================================================================
# HUMAN MESSAGE TEMPLATE
# ==============================================================================
# Template for formatting the patient's inputs from the Streamlit UI.
PATIENT_INFO_TEMPLATE = """
Please assess the following patient information:

Age: {age}
Gender: {gender}
Symptoms: {symptoms}
Symptom Duration: {duration}
Severity (1-10): {severity}
Existing Medical Conditions: {conditions}
Current Medications: {medications}
Additional Notes: {notes}

Requested Output Language: {language}
"""


# ==============================================================================
# 1. PromptTemplate (Single String Template)
# ==============================================================================
# A PromptTemplate is used for creating a single continuous string prompt with variables.
# Here we combine the safety rules, JSON instructions, and patient info into one large text block.
ASSESSMENT_PROMPT_TEMPLATE = PromptTemplate(
    input_variables=[
        "language", "age", "gender", "symptoms", "duration", 
        "severity", "conditions", "medications", "notes"
    ],
    template=f"{SYSTEM_SAFETY_PROMPT}\n{JSON_OUTPUT_INSTRUCTIONS}\n{PATIENT_INFO_TEMPLATE}"
)


# ==============================================================================
# 2. ChatPromptTemplate (Message-Based Template for Chat Models)
# ==============================================================================
# A ChatPromptTemplate is specifically designed for Chat Models (like OpenAI's GPT-4). 
# It separates the instructions into distinct conversational roles (System and Human).
STRUCTURED_CHAT_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", f"{SYSTEM_SAFETY_PROMPT}\n{JSON_OUTPUT_INSTRUCTIONS}"),
    ("human", PATIENT_INFO_TEMPLATE)
])


# ==============================================================================
# 3. Narrative ChatPromptTemplate (For Streaming Requirement)
# ==============================================================================
# A separate template used to stream a conversational, human-readable narrative into the UI.
# This template does NOT enforce JSON, allowing for natural, empathetic text output.
NARRATIVE_CHAT_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_SAFETY_PROMPT + """
    Please provide a brief, empathetic narrative summarizing the patient's situation and guiding them on next steps.
    Maintain a highly professional, caring tone. 
    DO NOT output JSON. Write naturally and stream the text.
    """),
    ("human", PATIENT_INFO_TEMPLATE)
])


# ==============================================================================
# 4. Message Type Demonstration
# ==============================================================================
# Demonstrating how SystemMessage, HumanMessage, and AIMessage construct a raw conversation history.
# This fulfils the assignment requirement to demonstrate the core LangChain message types.
def get_demo_messages(patient_symptoms: str):
    """
    Creates a raw list of message objects to demonstrate how the LLM maintains state.
    """
    return [
        SystemMessage(content="You are a helpful, safety-first medical AI assistant. You cannot diagnose."),
        HumanMessage(content=f"I have these symptoms: {patient_symptoms}. Can you diagnose me?"),
        AIMessage(content="I am an educational AI prototype and cannot provide a medical diagnosis. Please consult a doctor for a proper assessment. However, I can provide some educational information based on your symptoms.")
    ]
