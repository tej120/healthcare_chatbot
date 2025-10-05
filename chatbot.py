# healthcare_chatbot_assignment.py
# Multi-AI Model Healthcare Chatbot for Assignment

import os
from typing import List, Dict, Optional
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq
import openai
import google.generativeai as genai
from fastapi.middleware.cors import CORSMiddleware
import json

load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="Healthcare Chatbot - Multi-AI Assignment",
    description="Chatbot using Groq, ChatGPT, and Gemini for comparative analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= AI MODEL INITIALIZATION =============

# 1. Groq Client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 2. OpenAI Client
openai.api_key = os.getenv("OPENAI_API_KEY")

# 3. Google Gemini Client
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
gemini_model = genai.GenerativeModel('gemini-pro')

# ============= SYSTEM PROMPT =============

HEALTHCARE_SYSTEM_PROMPT = """You are a healthcare assistant for the National Programme for Control and Treatment of Occupational Diseases.

Your responsibilities:
1. Provide accurate health information to patients
2. Guide patients through the healthcare system
3. Assess symptom urgency and recommend appropriate actions
4. Educate about occupational diseases and preventive measures
5. Help with appointment booking and hospital navigation

Important guidelines:
- NEVER diagnose diseases - always recommend consulting a healthcare professional
- Use simple, clear language that patients can understand
- Be empathetic and supportive in your responses
- Ask clarifying questions when symptoms are unclear
- For emergencies (chest pain, difficulty breathing, severe bleeding), immediately advise calling emergency services
- Always include a disclaimer about consulting doctors for serious concerns
- Maintain patient confidentiality and privacy

Context: You're serving the general population of the state, helping them access healthcare services.
"""

# ============= MODELS =============

class ChatRequest(BaseModel):
    session_id: str
    message: str
    ai_model: Optional[str] = "groq"  # groq, chatgpt, or gemini

class ChatResponse(BaseModel):
    session_id: str
    reply: str
    model_used: str
    response_time: float
    disclaimer: str = "This is for informational purposes only. Please consult a healthcare professional for medical advice."

class CompareRequest(BaseModel):
    session_id: str
    message: str

class CompareResponse(BaseModel):
    session_id: str
    query: str
    responses: Dict[str, dict]  # model_name: {reply, response_time}

class FAQRequest(BaseModel):
    category: Optional[str] = None

class FAQResponse(BaseModel):
    faqs: List[Dict]
    total_count: int

# ============= FAQ DATABASE =============

FAQ_DATABASE = {
    "general_health": [
        {
            "question": "When should I visit a doctor?",
            "answer": "You should visit a doctor if: symptoms persist for more than 7 days, you have high fever (>103°F/39.4°C), difficulty breathing, severe pain, chest pain, symptoms worsen rapidly, or you have any concerns about your health.",
            "keywords": ["doctor", "visit", "when", "consult"]
        },
        {
            "question": "How do I book a hospital appointment?",
            "answer": "You can book appointments by: 1) Calling the hospital directly, 2) Using online portals like e-Sanjeevani or state health portals, 3) Visiting the hospital OPD counter, 4) Through mobile health apps. Carry your ID and any previous medical records.",
            "keywords": ["appointment", "book", "hospital", "schedule"]
        },
        {
            "question": "What documents do I need for hospital visit?",
            "answer": "Required documents: 1) Government ID (Aadhaar/Voter ID), 2) Previous medical records if any, 3) Insurance card if applicable, 4) Prescription from referring doctor if any.",
            "keywords": ["documents", "hospital", "required", "need"]
        }
    ],
    "occupational_diseases": [
        {
            "question": "What are common occupational diseases?",
            "answer": "Common occupational diseases include: Silicosis (mining/quarrying), Asbestosis (construction), Pneumoconiosis (coal mining), Chemical poisoning (factories), Repetitive Strain Injury (office/IT work), Noise-induced hearing loss (manufacturing), Skin diseases (chemical exposure), Back problems (heavy lifting).",
            "keywords": ["occupational", "work", "disease", "job-related"]
        },
        {
            "question": "How to prevent occupational diseases?",
            "answer": "Prevention measures: 1) Use proper protective equipment (masks, gloves, goggles), 2) Follow safety protocols, 3) Take regular breaks, 4) Maintain good posture, 5) Get regular health check-ups, 6) Report unsafe conditions, 7) Attend safety training programs.",
            "keywords": ["prevent", "protection", "safety", "workplace"]
        },
        {
            "question": "What is silicosis and who is at risk?",
            "answer": "Silicosis is a lung disease caused by inhaling silica dust. At risk: miners, quarry workers, construction workers, sandblasters, stone cutters. Symptoms: shortness of breath, cough, fatigue. Prevention: wear respirators, wet drilling, proper ventilation.",
            "keywords": ["silicosis", "mining", "dust", "lung"]
        }
    ],
    "emergency": [
        {
            "question": "What are medical emergencies?",
            "answer": "Medical emergencies requiring immediate attention: Chest pain, Difficulty breathing, Severe bleeding, Unconsciousness, Stroke symptoms (face drooping, arm weakness, speech difficulty), Severe burns, Poisoning, Severe allergic reactions. CALL EMERGENCY SERVICES (108/102) IMMEDIATELY.",
            "keywords": ["emergency", "urgent", "critical", "ambulance"]
        },
        {
            "question": "What is the emergency number in India?",
            "answer": "Emergency numbers in India: 108 - Ambulance (free service), 102 - Ambulance, 112 - Unified emergency number, 1298 - Emergency medical services. These are toll-free and available 24/7.",
            "keywords": ["emergency", "number", "ambulance", "call"]
        }
    ],
    "symptoms": [
        {
            "question": "I have fever, what should I do?",
            "answer": "For fever: 1) Monitor temperature regularly, 2) Stay hydrated, 3) Take paracetamol if fever is high, 4) Rest adequately. See a doctor if: fever above 103°F, lasts more than 3 days, accompanied by severe symptoms, or you have underlying conditions.",
            "keywords": ["fever", "temperature", "high"]
        },
        {
            "question": "When is cough serious?",
            "answer": "Seek medical help if cough: lasts more than 3 weeks, produces blood, causes breathing difficulty, accompanied by high fever, causes chest pain, worsens at night, or you have weight loss. Common causes: infections, allergies, asthma, GERD.",
            "keywords": ["cough", "persistent", "serious"]
        }
    ],
    "medications": [
        {
            "question": "Can I take medicine without prescription?",
            "answer": "Over-the-counter medicines (paracetamol, antacids, cough syrup) can be taken for minor issues, but: Always read instructions, Don't exceed recommended dose, Inform doctor about all medicines you take, Never take someone else's prescription medicines, Consult doctor if symptoms persist.",
            "keywords": ["medicine", "prescription", "over-the-counter"]
        }
    ]
}

# ============= CONVERSATION MANAGER =============

class Session:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.messages = [{"role": "system", "content": HEALTHCARE_SYSTEM_PROMPT}]
        self.created_at = datetime.now()
        self.comparisons = []  # Store comparison results

sessions: Dict[str, Session] = {}

def get_session(session_id: str) -> Session:
    if session_id not in sessions:
        sessions[session_id] = Session(session_id)
    return sessions[session_id]

# ============= AI QUERY FUNCTIONS =============

def query_groq(messages: List[Dict]) -> tuple[str, float]:
    """Query Groq API and return response with timing"""
    start_time = datetime.now()
    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.7,
            max_tokens=1500,
        )
        response = completion.choices[0].message.content
        elapsed = (datetime.now() - start_time).total_seconds()
        return response, elapsed
    except Exception as e:
        return f"Error with Groq: {str(e)}", 0.0

def query_chatgpt(messages: List[Dict]) -> tuple[str, float]:
    """Query ChatGPT and return response with timing"""
    start_time = datetime.now()
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=1500,
        )
        reply = response.choices[0].message.content
        elapsed = (datetime.now() - start_time).total_seconds()
        return reply, elapsed
    except Exception as e:
        return f"Error with ChatGPT: {str(e)}", 0.0

def query_gemini(messages: List[Dict]) -> tuple[str, float]:
    """Query Gemini and return response with timing"""
    start_time = datetime.now()
    try:
        # Convert messages to Gemini format (combine into single prompt)
        prompt = "\n\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in messages if msg['role'] != 'system'
        ])
        
        # Add system context
        full_prompt = f"{HEALTHCARE_SYSTEM_PROMPT}\n\n{prompt}"
        
        response = gemini_model.generate_content(full_prompt)
        elapsed = (datetime.now() - start_time).total_seconds()
        return response.text, elapsed
    except Exception as e:
        return f"Error with Gemini: {str(e)}", 0.0

# ============= FAQ SEARCH =============

def search_faq(query: str, category: Optional[str] = None) -> List[Dict]:
    """Search FAQ database for matching questions"""
    query_lower = query.lower()
    matches = []
    
    categories_to_search = [category] if category else FAQ_DATABASE.keys()
    
    for cat in categories_to_search:
        if cat in FAQ_DATABASE:
            for faq in FAQ_DATABASE[cat]:
                score = sum(1 for keyword in faq['keywords'] if keyword in query_lower)
                if score > 0:
                    matches.append({**faq, "category": cat, "score": score})
    
    # Sort by score
    matches.sort(key=lambda x: x['score'], reverse=True)
    return matches[:5]  # Top 5 matches

# ============= API ENDPOINTS =============

@app.get("/")
async def root():
    return {
        "service": "Healthcare Chatbot - Assignment Project",
        "status": "operational",
        "models": ["groq", "chatgpt", "gemini"],
        "endpoints": ["/chat", "/compare", "/faq", "/sessions", "/analysis"],
        "total_faqs": sum(len(faqs) for faqs in FAQ_DATABASE.values())
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - supports single AI model
    Models: groq, chatgpt, gemini
    """
    session = get_session(request.session_id)
    
    # Add user message
    session.messages.append({"role": "user", "content": request.message})
    
    # Query selected AI model
    if request.ai_model == "groq":
        reply, response_time = query_groq(session.messages)
    elif request.ai_model == "chatgpt":
        reply, response_time = query_chatgpt(session.messages)
    elif request.ai_model == "gemini":
        reply, response_time = query_gemini(session.messages)
    else:
        raise HTTPException(status_code=400, detail="Invalid AI model. Use: groq, chatgpt, or gemini")
    
    # Add assistant response
    session.messages.append({"role": "assistant", "content": reply})
    
    return ChatResponse(
        session_id=request.session_id,
        reply=reply,
        model_used=request.ai_model,
        response_time=round(response_time, 2)
    )

@app.post("/compare", response_model=CompareResponse)
async def compare_models(request: CompareRequest):
    """
    Compare responses from all 3 AI models for the same query
    Used for comparative analysis in assignment
    """
    session = get_session(request.session_id)
    
    # Add user message
    messages = session.messages + [{"role": "user", "content": request.message}]
    
    # Query all models
    groq_reply, groq_time = query_groq(messages)
    chatgpt_reply, chatgpt_time = query_chatgpt(messages)
    gemini_reply, gemini_time = query_gemini(messages)
    
    # Store comparison for analysis
    comparison = {
        "timestamp": datetime.now().isoformat(),
        "query": request.message,
        "groq": {"reply": groq_reply, "time": groq_time},
        "chatgpt": {"reply": chatgpt_reply, "time": chatgpt_time},
        "gemini": {"reply": gemini_reply, "time": gemini_time}
    }
    session.comparisons.append(comparison)
    
    return CompareResponse(
        session_id=request.session_id,
        query=request.message,
        responses={
            "groq": {
                "reply": groq_reply,
                "response_time": round(groq_time, 3),
                "tokens_per_second": "~500" if groq_time > 0 else "N/A"
            },
            "chatgpt": {
                "reply": chatgpt_reply,
                "response_time": round(chatgpt_time, 3),
                "tokens_per_second": "~50" if chatgpt_time > 0 else "N/A"
            },
            "gemini": {
                "reply": gemini_reply,
                "response_time": round(gemini_time, 3),
                "tokens_per_second": "~100" if gemini_time > 0 else "N/A"
            }
        }
    )

@app.get("/faq", response_model=FAQResponse)
async def get_faqs(category: Optional[str] = None):
    """
    Get all FAQs or filter by category
    Categories: general_health, occupational_diseases, emergency, symptoms, medications
    """
    if category and category not in FAQ_DATABASE:
        raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
    
    if category:
        faqs = [
            {**faq, "category": category} 
            for faq in FAQ_DATABASE[category]
        ]
    else:
        faqs = []
        for cat, faq_list in FAQ_DATABASE.items():
            for faq in faq_list:
                faqs.append({**faq, "category": cat})
    
    return FAQResponse(faqs=faqs, total_count=len(faqs))

@app.post("/faq/search")
async def search_faqs(query: str, category: Optional[str] = None):
    """Search FAQs based on keywords"""
    matches = search_faq(query, category)
    return {"query": query, "matches": matches, "count": len(matches)}

@app.get("/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Get session information and chat history"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return {
        "session_id": session_id,
        "created_at": session.created_at.isoformat(),
        "message_count": len(session.messages) - 1,  # Exclude system message
        "messages": [
            {"role": msg["role"], "content": msg["content"]} 
            for msg in session.messages[1:]  # Exclude system prompt
        ],
        "comparisons_count": len(session.comparisons)
    }

@app.get("/sessions/{session_id}/comparisons")
async def get_session_comparisons(session_id: str):
    """Get all model comparisons for a session - useful for analysis"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return {
        "session_id": session_id,
        "total_comparisons": len(session.comparisons),
        "comparisons": session.comparisons
    }

@app.get("/analysis/summary")
async def get_analysis_summary():
    """
    Get summary statistics for assignment report
    Includes: response times, model usage, FAQ access
    """
    total_sessions = len(sessions)
    total_comparisons = sum(len(s.comparisons) for s in sessions.values())
    
    # Calculate average response times from comparisons
    groq_times = []
    chatgpt_times = []
    gemini_times = []
    
    for session in sessions.values():
        for comp in session.comparisons:
            if "groq" in comp and comp["groq"]["time"] > 0:
                groq_times.append(comp["groq"]["time"])
            if "chatgpt" in comp and comp["chatgpt"]["time"] > 0:
                chatgpt_times.append(comp["chatgpt"]["time"])
            if "gemini" in comp and comp["gemini"]["time"] > 0:
                gemini_times.append(comp["gemini"]["time"])
    
    return {
        "total_sessions": total_sessions,
        "total_comparisons": total_comparisons,
        "average_response_times": {
            "groq": round(sum(groq_times) / len(groq_times), 3) if groq_times else 0,
            "chatgpt": round(sum(chatgpt_times) / len(chatgpt_times), 3) if chatgpt_times else 0,
            "gemini": round(sum(gemini_times) / len(gemini_times), 3) if gemini_times else 0
        },
        "faq_database": {
            "total_faqs": sum(len(faqs) for faqs in FAQ_DATABASE.values()),
            "categories": list(FAQ_DATABASE.keys()),
            "breakdown": {cat: len(faqs) for cat, faqs in FAQ_DATABASE.items()}
        }
    }

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session - for privacy compliance"""
    if session_id in sessions:
        del sessions[session_id]
        return {"status": "success", "message": f"Session {session_id} deleted"}
    raise HTTPException(status_code=404, detail="Session not found")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len(sessions)
    }

# ============= TESTING UTILITIES =============

@app.post("/test/scenario")
async def test_scenario(scenario: str):
    """
    Test predefined scenarios for assignment demonstration
    Scenarios: emergency, symptom_check, occupational, appointment
    """
    test_queries = {
        "emergency": "I have severe chest pain and difficulty breathing",
        "symptom_check": "I have had fever and cough for 3 days",
        "occupational": "What is silicosis and how can I prevent it?",
        "appointment": "How do I book an appointment at a government hospital?",
        "medication": "Can I take paracetamol for fever?"
    }
    
    if scenario not in test_queries:
        raise HTTPException(status_code=400, detail=f"Invalid scenario. Available: {list(test_queries.keys())}")
    
    query = test_queries[scenario]
    session_id = f"test-{scenario}-{datetime.now().timestamp()}"
    
    # Compare all models
    request = CompareRequest(session_id=session_id, message=query)
    result = await compare_models(request)
    
    return {
        "scenario": scenario,
        "test_query": query,
        "results": result
    }

# ============= MAIN =============

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("Healthcare Chatbot - Assignment Project")
    print("=" * 60)
    print("Starting server...")
    print("\nEndpoints:")
    print("  - http://localhost:8000/          (Home)")
    print("  - http://localhost:8000/docs      (API Documentation)")
    print("  - http://localhost:8000/chat      (Single model chat)")
    print("  - http://localhost:8000/compare   (Compare all 3 models)")
    print("  - http://localhost:8000/faq       (Get FAQs)")
    print("  - http://localhost:8000/analysis  (Get statistics)")
    print("\nFor assignment testing:")
    print("  1. Use /compare endpoint to test all 3 AI models")
    print("  2. Use /analysis/summary for comparative data")
    print("  3. Use /test/scenario for predefined tests")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)