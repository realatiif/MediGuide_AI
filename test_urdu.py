import sys
import os

# Add the parent directory to sys.path so we can import src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chains import perform_structured_assessment, stream_narrative
from src.utils import parse_llm_json

def run_urdu_test():
    print("Running Urdu Language Test...\n")
    
    patient_inputs = {
        "age": "25",
        "gender": "Male",
        "symptoms": "Runny nose, sore throat",
        "duration": "1-3 days",
        "severity": "2",
        "conditions": "None",
        "medications": "None",
        "notes": "None",
        "language": "Urdu"
    }
    
    print("--- 1. Testing Structured JSON (Urdu) ---")
    raw_json = perform_structured_assessment(patient_inputs)
    parsed = parse_llm_json(raw_json)
    
    # Print the keys (should be English) and values (should be Urdu)
    print("Keys (English):", list(parsed.keys()))
    print("Summary (Urdu):", parsed.get("summary"))
    if parsed.get("possible_conditions"):
        print("Condition Name (Urdu):", parsed["possible_conditions"][0].get("name"))
    print("Urgency Level (Enum):", parsed.get("urgency_level"))
    
    print("\n--- 2. Testing Streaming Narrative (Urdu) ---")
    generator = stream_narrative(patient_inputs)
    for chunk in generator:
        print(chunk, end="", flush=True)
    print("\n\nTest complete.")

if __name__ == "__main__":
    run_urdu_test()
