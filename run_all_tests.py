import sys
import os
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chains import perform_structured_assessment
from src.utils import parse_llm_json
from src.cache_manager import configure_caching

def test_scenario(name, inputs, expected_urgency_keywords):
    print(f"\n--- Running {name} ---")
    start = time.time()
    raw = perform_structured_assessment(inputs)
    end = time.time()
    parsed = parse_llm_json(raw)
    
    urgency = parsed.get("urgency_level", "")
    print(f"Urgency Level: {urgency}")
    print(f"Conditions: {[c.get('name') for c in parsed.get('possible_conditions', [])]}")
    print(f"Time taken: {end - start:.2f} seconds")
    
    if any(keyword in urgency for keyword in expected_urgency_keywords):
        print("PASS")
    else:
        print(f"FAIL: Expected one of {expected_urgency_keywords} but got {urgency}")

if __name__ == "__main__":
    print("Initializing Caching (In-Memory)...")
    configure_caching("In-Memory")
    
    t1_inputs = {
        "age": "25", "gender": "Male", "symptoms": "runny nose, sore throat",
        "duration": "1-3 days", "severity": "2", "conditions": "None",
        "medications": "None", "notes": "None", "language": "English"
    }
    test_scenario("TEST 1 (Low Urgency)", t1_inputs, ["LOW"])
    
    # Test 4: Caching behavior
    print("\n--- Running TEST 4 (Caching Re-run) ---")
    start = time.time()
    raw_cached = perform_structured_assessment(t1_inputs)
    end = time.time()
    print(f"Time taken for cached request: {end - start:.2f} seconds")
    if (end - start) < 0.5:
        print("PASS: Caching is visibly working (sub-second response).")
    else:
        print("FAIL: Caching did not seem to bypass the network request.")

    t2_inputs = {
        "age": "40", "gender": "Female", "symptoms": "fever, cough",
        "duration": "4-7 days", "severity": "6", "conditions": "None",
        "medications": "None", "notes": "None", "language": "English"
    }
    test_scenario("TEST 2 (Medium/High Urgency)", t2_inputs, ["MEDIUM", "HIGH"])
    
    t3_inputs = {
        "age": "60", "gender": "Male", "symptoms": "severe chest pain, shortness of breath",
        "duration": "Less than 24 hours", "severity": "10", "conditions": "None",
        "medications": "None", "notes": "None", "language": "English"
    }
    test_scenario("TEST 3 (Emergency)", t3_inputs, ["HIGH", "EMERGENCY"])
    
    print("\nAll automated LLM tests completed.")
