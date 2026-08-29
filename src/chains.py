"""
LLMChain and ChatOpenAI configurations.
This module handles all interactions with the language model, abstracting away API calls.
"""
from typing import Dict, Any, Generator
from langchain_openai import ChatOpenAI
from langchain_classic.chains import LLMChain
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# Import configuration and prompts
from src.config import get_openai_api_key, MODEL_CONFIG
from src.prompts import (
    ASSESSMENT_PROMPT_TEMPLATE,
    STRUCTURED_CHAT_TEMPLATE,
    NARRATIVE_CHAT_TEMPLATE
)

def get_llm(streaming: bool = False) -> ChatOpenAI:
    """
    Initializes and returns the ChatOpenAI model using settings from config.py.
    Fails gracefully if the API key is not configured.
    """
    api_key = get_openai_api_key()
    if not api_key:
        raise ValueError("OpenAI API key is missing. Please configure it in the .env file.")
        
    return ChatOpenAI(
        openai_api_key=api_key,
        model_name=MODEL_CONFIG["model_name"],
        temperature=MODEL_CONFIG["temperature"],
        max_tokens=MODEL_CONFIG["max_tokens"],
        streaming=streaming
    )

def perform_structured_assessment(patient_inputs: Dict[str, Any]) -> str:
    """
    Performs the structured medical assessment using a reusable LLMChain.
    Returns the raw JSON string from the model.
    """
    llm = get_llm(streaming=False)
    
    # Requirement: Demonstrate the use of a reusable LLMChain.
    # We use the STRUCTURED_CHAT_TEMPLATE which enforces the safety rules and JSON format.
    chain = LLMChain(
        llm=llm,
        prompt=STRUCTURED_CHAT_TEMPLATE
    )
    
    # Execute the chain with the patient inputs
    result = chain.invoke(patient_inputs)
    
    # LLMChain returns a dictionary, the model's text output is usually under 'text'
    return result["text"]

def stream_narrative(patient_inputs: Dict[str, Any]) -> Generator[str, None, None]:
    """
    Streams a natural language narrative of the assessment.
    
    How streaming works here:
    1. We initialize the LLM with streaming=True.
    2. Instead of waiting for the full response, the model returns small 'chunks' of text as it thinks.
    3. We use a Python generator (yield) to immediately send each non-empty chunk to the UI.
    4. Streamlit's st.write_stream() consumes this generator, creating a natural typing effect.
    """
    try:
        llm = get_llm(streaming=True)
        
        # Format the prompt messages using the narrative template
        messages = NARRATIVE_CHAT_TEMPLATE.format_messages(**patient_inputs)
        
        # Requirement: Implement streaming generator using llm.stream()
        for chunk in llm.stream(messages):
            # Only yield non-empty text chunks
            if chunk.content:
                yield chunk.content
                
    except Exception as e:
        # If streaming fails, yield a friendly error message instead of crashing
        yield f"\n\n*(Error generating streaming narrative: {str(e)} Please check your API key or connection.)*"

def run_raw_message_demo(patient_symptoms: str) -> str:
    """
    Demonstrates a raw message interaction explicitly using SystemMessage, HumanMessage, and AIMessage.
    This fulfills the requirement to show how these message types work directly with ChatOpenAI.
    """
    llm = get_llm(streaming=False)
    
    # Explicitly constructing the conversation history
    messages = [
        SystemMessage(content="You are a helpful, safety-first medical AI assistant. You cannot diagnose."),
        HumanMessage(content=f"I have these symptoms: {patient_symptoms}. Can you diagnose me?"),
        AIMessage(content="I am an educational AI prototype and cannot provide a medical diagnosis. Please consult a doctor for a proper assessment. However, I can provide some educational information based on your symptoms."),
        HumanMessage(content="Okay, please give me the educational information then.")
    ]
    
    # We can pass these directly to the model's invoke method
    response = llm.invoke(messages)
    return response.content
