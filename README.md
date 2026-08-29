# MediGuide AI

## 1. Project Title
**MediGuide AI: AI-Powered Medical Symptom Assessment and Patient Guidance Assistant**

## 2. Project Description
MediGuide AI is a beginner-friendly educational prototype that leverages Large Language Models (LLMs) to provide structured guidance based on a user's reported medical symptoms. It analyzes patient inputs (age, symptoms, duration, etc.) and provides a simulated educational assessment, including possible conditions, urgency levels, recommended next steps, and questions to ask a doctor.

## 3. Educational / Medical Safety Disclaimer
**IMPORTANT MEDICAL & SAFETY NOTICE**
This application is an **educational AI prototype only**. It is **NOT** a replacement for a licensed doctor, professional medical diagnosis, emergency services, or medical treatment. It does not provide medical advice and will never present a confirmed diagnosis. Always consult a qualified healthcare professional regarding any medical conditions. **If you are experiencing a medical emergency, seek help immediately.**

## 4. Features
* **Interactive UI:** Built with Streamlit for a clean, intuitive user experience.
* **Structured Output:** Forces the LLM to output consistent, predictable JSON.
* **Real-time Streaming:** Streams an empathetic narrative response character-by-character.
* **Multilingual Support:** Translates outputs into several requested languages (e.g., Urdu, Spanish).
* **Caching Mechanisms:** Employs both In-Memory and SQLite caching to reduce latency and API costs.
* **Safety First:** Strict guardrails prevent the AI from offering definitive medical diagnoses.

## 5. Technologies Used
* **Python 3.10+**
* **Streamlit** (Frontend UI)
* **LangChain** (LLM Framework & Caching)
* **OpenAI API** (`gpt-4o-mini`)
* **SQLite** (Persistent Caching)

## 6. Project Architecture
The architecture cleanly separates the User Interface from the Business Logic:
1. **Frontend (`app.py`):** Handles Streamlit layout, user inputs, form submissions, and displays results.
2. **Logic Layer (`src/`):** 
   * `chains.py`: Manages OpenAI models and LangChain executions.
   * `prompts.py`: Defines templates and strict system prompts.
   * `utils.py`: Safely parses JSON and validates data schemas.
   * `cache_manager.py`: Configures caching mechanisms.

## 7. Folder Structure
```text
medical_ai_assistant/
│
├── app.py                  # Main Streamlit frontend
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
├── .gitignore              # Files to ignore in Git
│
└── src/                    # Core business logic
    ├── __init__.py
    ├── config.py           # Configuration and form data
    ├── chains.py           # LangChain integrations (LLMChain, streaming)
    ├── prompts.py          # Prompt templates
    ├── utils.py            # Helper functions and JSON parsing
    └── cache_manager.py    # Caching implementations
```

## 8. Installation Instructions

Follow these instructions to run the project locally.

### 9. Virtual Environment Setup
It is highly recommended to use a virtual environment to manage dependencies.
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 10. Install requirements.txt
Once your virtual environment is active, install the required packages:
```bash
pip install -r requirements.txt
```

### 11. .env Configuration
Copy the provided example environment file to create your own configuration:
```bash
cp .env.example .env
```

### 12. How to Add OPENAI_API_KEY
Open the `.env` file you just created and paste your OpenAI API key:
```env
OPENAI_API_KEY=sk-proj-Your_Actual_API_Key_Here
```
*Note: You can obtain an API key from the [OpenAI Platform](https://platform.openai.com/).*

### 13. How to Run the Application
Start the Streamlit development server using the terminal.

### 14. Example: 
```bash
streamlit run app.py
```
This will open a new tab in your default web browser (usually at `http://localhost:8501`).

---

## Technical Explanations

### 15. PromptTemplate
A `PromptTemplate` is a LangChain tool used to create a single, continuous string prompt with dynamic variables. It is excellent for simpler LLMs that expect a raw block of text where placeholders like `{symptoms}` are replaced with actual user input before being sent to the model.

### 16. ChatPromptTemplate
A `ChatPromptTemplate` is explicitly designed for Chat Models (like GPT-4). Instead of passing a giant block of text, it structures the prompt into distinct conversational roles (System and Human), which helps modern models better understand instructions versus context.

### 17. SystemMessage, HumanMessage, and AIMessage
These are the core message classes used to structure a conversation:
* **SystemMessage:** Instructions that set the behavior and rules for the AI (e.g., "You are a safe medical assistant").
* **HumanMessage:** The input provided by the user (e.g., "I have a sore throat").
* **AIMessage:** The response previously generated by the AI, used to maintain conversation history.

### 18. ChatOpenAI
`ChatOpenAI` is the LangChain wrapper class used to interact specifically with OpenAI's Chat Completion API (e.g., GPT-3.5, GPT-4, GPT-4o-mini). It is optimized for processing arrays of structured messages rather than raw text strings.

### 19. LLMChain
`LLMChain` is a core LangChain construct that binds an LLM (like `ChatOpenAI`) and a Prompt Template together. When invoked, it automatically formats the prompt with the provided inputs, sends it to the LLM, and returns the response. *(Note: While legacy, it provides a foundational understanding of chaining concepts).*

### 20. Structured JSON
LLMs traditionally output unstructured text. By providing strict instructions in the `SystemMessage` (and sometimes using tools like OpenAI's JSON mode), we force the LLM to output a predictable JSON string format. This allows our Python code to securely parse the data (`json.loads`) and render it programmatically in the UI without risking formatting errors.

### 21. Streaming
Streaming allows the LLM to return data in small chunks as it generates them, rather than waiting for the entire response to finish. By using `llm.stream()` and a Python generator (`yield`), we can display text in the Streamlit UI as if it is being typed live, significantly improving perceived performance and user experience.

### 22. InMemoryCache
Stores cached LLM responses directly in the server's RAM. 
* **Pros:** Extremely fast.
* **Cons:** Cleared instantly when the application restarts.

### 23. SQLiteCache
Stores cached LLM responses in a local `.langchain.db` database file on the hard drive.
* **Pros:** Survives application restarts. 
* **Cons:** Slightly slower than RAM due to file I/O overhead.

### 24. Difference Between Cache Types
If you run identical queries in a single session, **InMemoryCache** is the fastest option. However, if you close the application and start it again tomorrow, **SQLiteCache** will remember the previous responses, saving API tokens, whereas InMemoryCache will have to request them from OpenAI again.

---

## 25. Testing Scenarios
To verify the application logic, test the following:
1. **Low Urgency:** Age 25, "runny nose, sore throat", 1-3 days, severity 2. (Should return LOW urgency).
2. **Medium/High Urgency:** Age 40, "fever, cough", 4-7 days, severity 6. (Should recommend consulting a doctor).
3. **Emergency:** "severe chest pain, shortness of breath". (Must trigger an IMMEDIATE EMERGENCY warning).
4. **Caching:** Submit the same form twice; the second response should be nearly instantaneous.
5. **Validation:** Submit an empty form; ensure an API call is NOT made and a warning is shown.
6. **Localization:** Request "Urdu"; ensure values are translated but the JSON structure remains intact.

## 26. Medical Safety Limitations
* The AI lacks real-world clinical context.
* It cannot conduct physical examinations or run lab tests.
* It may suffer from "hallucinations" (inventing medical conditions or advice).
* The urgency levels are simulated and cannot replace a doctor's triage.

## 27. GitHub Upload Instructions
1. Initialize your repository: `git init`
2. Add all files: `git add .`
3. Commit the code: `git commit -m "Initial commit"`
4. Link to your remote GitHub repository: `git remote add origin https://github.com/yourusername/repo-name.git`
5. Push the code: `git push -u origin main`

## 28. How to Keep .env Out of GitHub
Never commit your API keys! To prevent this:
1. Create a file named `.gitignore` in the root directory.
2. Add `.env` to a new line inside the `.gitignore` file.
3. Add `.env.example` to Git instead, so others know what variables are required without seeing your actual keys.

## 29. Possible Bonus Features
To expand this project, you could implement:
* **Audio Input/Output:** Allow users to describe symptoms via microphone (using Whisper) and read responses aloud.
* **PDF Export:** Allow users to download a summary of the assessment to show their real doctor.
* **Authentication:** Implement a login system to save patient history across sessions securely.
* **RAG (Retrieval-Augmented Generation):** Ground the AI's knowledge by giving it access to trusted medical databases like the Mayo Clinic or NIH via vector search.
