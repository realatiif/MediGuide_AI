"""
Helper functions including safe JSON parsing, validation, and caching utilities.
These functions ensure the application remains stable and safe, regardless of what the LLM outputs.
"""
import json
import re
import hashlib
from typing import Dict, Any

def sanitize_json_string(raw_text: str) -> str:
    """
    Removes accidental markdown formatting (like ```json ... ```) 
    and surrounding conversational text from the model's raw response.
    """
    text = str(raw_text).strip()
    
    # Try to extract content between markdown code blocks
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if match:
        text = match.group(1).strip()
    else:
        # If no markdown blocks, try to isolate the main JSON object
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        if start_idx != -1 and end_idx != -1 and end_idx >= start_idx:
            text = text[start_idx:end_idx+1]
            
    return text

def normalize_urgency_level(urgency: str) -> str:
    """
    Normalizes the urgency level to ensure it strictly matches the allowed schema.
    Defaults to 'MEDIUM' if the model hallucinated an invalid level.
    """
    valid_levels = ["LOW", "MEDIUM", "HIGH", "EMERGENCY"]
    normalized = str(urgency).strip().upper()
    
    if normalized in valid_levels:
        return normalized
    return "MEDIUM"

def validate_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates that all expected fields exist in the JSON object.
    Fills in missing fields with safe default values so the Streamlit UI never crashes.
    """
    if not isinstance(data, dict):
        data = {}
        
    validated_data = {
        "summary": data.get("summary", "No summary provided by the model."),
        "possible_conditions": data.get("possible_conditions", []),
        "urgency_level": normalize_urgency_level(data.get("urgency_level", "MEDIUM")),
        "recommended_next_steps": data.get("recommended_next_steps", []),
        "questions_for_doctor": data.get("questions_for_doctor", []),
        "warning_signs": data.get("warning_signs", [])
    }
    
    return validated_data

def parse_llm_json(raw_response: str) -> Dict[str, Any]:
    """
    Safely parses the model's JSON output. 
    Never crashes Streamlit. Returns a safe error state fallback on failure.
    """
    sanitized_text = sanitize_json_string(raw_response)
    
    try:
        # Attempt to parse the clean JSON string
        data = json.loads(sanitized_text)
        # Validate the schema structure before returning
        return validate_schema(data)
        
    except json.JSONDecodeError:
        # Return a safe error state structure so the UI can render gracefully
        return {
            "summary": "Error: Failed to process the AI response.",
            "possible_conditions": [],
            "urgency_level": "MEDIUM",
            "recommended_next_steps": [
                "Please try submitting your symptoms again.",
                "If the problem persists, strongly consider contacting a healthcare professional."
            ],
            "questions_for_doctor": [],
            "warning_signs": [],
            "error_details": {
                "message": "The AI provided an improperly formatted response.",
                "raw_response": raw_response # Preserved for debugging UI
            }
        }
    except Exception as e:
         # Catch-all for any other unexpected errors during parsing
         return {
            "summary": "An unexpected error occurred while processing the response.",
            "possible_conditions": [],
            "urgency_level": "MEDIUM",
            "recommended_next_steps": ["Please consult a doctor directly instead of relying on this tool."],
            "questions_for_doctor": [],
            "warning_signs": [],
            "error_details": {
                "message": str(e),
                "raw_response": raw_response
            }
        }

def generate_cache_key(patient_inputs: Dict[str, Any]) -> str:
    """
    Generates a deterministic hash key from the patient inputs.
    Useful for uniquely identifying identical submissions in a manual caching implementation (e.g., SQLite).
    """
    # Create a stable string representation by sorting the dictionary keys
    stable_string = json.dumps(patient_inputs, sort_keys=True)
    # Hash the string using SHA-256
    return hashlib.sha256(stable_string.encode('utf-8')).hexdigest()
