import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_openai_api_key():
    """
    Retrieves the OpenAI API key from the environment.
    Fails gracefully by returning None if the key is missing or invalid.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key.strip() == "" or api_key == "your_openai_api_key_here":
        return None
    return api_key

# Model Configuration
# Using gpt-4o-mini as it is a cost-efficient and capable model suitable for this assignment
MODEL_CONFIG = {
    "model_name": "gpt-4o-mini",
    "temperature": 0.0, # Low temperature for more deterministic/factual responses
    "max_tokens": 1500
}

# Form Options for Streamlit UI
FORM_OPTIONS = {
    "genders": ["Select Gender", "Male", "Female", "Other", "Prefer not to say"],
    "symptoms_list": [
        "Fever",
        "Cough",
        "Shortness of breath",
        "Fatigue",
        "Muscle or body aches",
        "Headache",
        "New loss of taste or smell",
        "Sore throat",
        "Congestion or runny nose",
        "Nausea or vomiting",
        "Diarrhea",
        "Chest pain",
        "Dizziness",
        "Rash",
        "Other"
    ],
    "durations": [
        "Select Duration",
        "Less than 24 hours",
        "1-3 days",
        "4-7 days",
        "1-2 weeks",
        "More than 2 weeks"
    ],
    "languages": [
        "English",
        "Urdu",
        "Spanish",
        "French",
        "German",
        "Hindi",
        "Arabic"
    ]
}
