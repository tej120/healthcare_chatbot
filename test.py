# test_chatbot.py
# Testing script for healthcare chatbot assignment

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Pretty print section headers"""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70 + "\n")

def test_health_check():
    """Test if server is running"""
    print_section("1. Health Check")
    try:
        response = requests.get(f"{BASE_URL}/")
        print("✓ Server is running!")
        print(json.dumps(response.json(), indent=2))
        return True
    except Exception as e:
        print(f"✗ Server is not running: {e}")
        print("Please start the server first: python healthcare_chatbot_assignment.py")
        return False

def test_single_chat(model="groq"):
    """Test single model chat"""
    print_section(f"2. Testing {model.upper()} Model")
    
    session_id = f"test-{model}-{int(time.time())}"
    
    test_messages = [
        "Hello, I need help with my health",
        "I have fever and headache for 2 days",
        "Should I visit a doctor?"
    ]
    
    for msg in test_messages:
        print(f"\n👤 User: {msg}")
        
        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "session_id": session_id,
                "message": msg,
                "ai_model": model
            }
        )
        
        result = response.json()
        print(f"\n🤖 {model.capitalize()}: {result['reply']}")
        print(f"⏱️  Response time: {result['response_time']}s")
        time.sleep(1)

def test_compare_models():
    """Test comparison of all 3 models - KEY FOR ASSIGNMENT"""
    print_section("3. Comparing All 3 AI Models (ASSIGNMENT REQUIREMENT)")
    
    session_id = f"compare-test-{int(time.time())}"
    
    test_queries = [
        "What is silicosis?",
        "I have chest pain, what should I do?",
        "How do I book a hospital appointment?"
    ]
    
    for query in test_queries:
        print(f"\n📝 Testing Query: '{query}'")
        print("-" * 70)
        
        response = requests.post(
            f"{BASE_URL}/compare",
            json={
                "session_id": session_id,
                "message": query
            }
        )
        
        result = response.json()
        
        for model, data in result['responses'].items():
            print(f"\n🤖 {model.upper()}:")
            print(f"   Response: {data['reply'][:200]}...")
            print(f"   Time: {data['response_time']}s")
            print(f"   Speed: {data['tokens_per_second']} tokens/sec")
        
        time.sleep(2)
    
    return session_id

def test_faq_system():
    """Test FAQ database"""
    print_section("4. Testing FAQ System")
    
    # Get all FAQs
    print("📚 All FAQs:")
    response = requests.get(f"{BASE_URL}/faq")
    result = response.json()
    print(f"Total FAQs: {result['total_count']}")
    
    # Get by category
    print("\n📚 Occupational Disease FAQs:")
    response = requests.get(f"{BASE_URL}/faq?category=occupational_diseases")
    result = response.json()
    for faq in result['faqs']:
        print(f"  Q: {faq['question']}")
        print(f"  A: {faq['answer'][:100]}...")
        print()
    
    # Search FAQs
    print("\n🔍 Searching FAQs for 'emergency':")
    response = requests.post(
        f"{BASE_URL}/faq/search",
        params={"query": "emergency"}
    )
    result = response.json()
    print(f"Found {result['count']} matches")
    for match in result['matches'][:2]:
        print(f"\n  Q: {match['question']}")
        print(f"  Category: {match['category']}")

def test_predefined_scenarios():
    """Test predefined scenarios for demonstration"""
    print_section("5. Testing Predefined Scenarios")
    
    scenarios = ["emergency", "symptom_check", "occupational", "appointment"]
    
    for scenario in scenarios:
        print(f"\n🎬 Scenario: {scenario.upper()}")
        print("-" * 70)
        
        response = requests.post(
            f"{BASE_URL}/test/scenario",
            params={"scenario": scenario}
        )
        
        result = response.json()
        print(f"Query: {result['test_query']}")
        print(f"\nModel comparison available in response...")
        
        time.sleep(1)

def get_analysis_summary():
    """Get analysis summary for assignment report"""
    print_section("6. Analysis Summary (FOR REPORT)")
    
    response = requests.get(f"{BASE_URL}/analysis/summary")
    result = response.json()
    
    print("📊 Statistics:")
    print(f"  Total Sessions: {result['total_sessions']}")
    print(f"  Total Comparisons: {result['total_comparisons']}")
    
    print("\n⏱️  Average Response Times:")
    for model, time in result['average_response_times'].items():
        print(f"  {model.capitalize()}: {time}s")
    
    print("\n📚 FAQ Database:")
    print(f"  Total FAQs: {result['faq_database']['total_faqs']}")
    print(f"  Categories: {', '.join(result['faq_database']['categories'])}")
    print("\n  Breakdown:")
    for cat, count in result['faq_database']['breakdown'].items():
        print(f"    {cat}: {count} FAQs")

def generate_comparison_report(session_id):
    """Generate detailed comparison report"""
    print_section("7. Generating Comparison Report")
    
    response = requests.get(f"{BASE_URL}/sessions/{session_id}/comparisons")
    result = response.json()
    
    print(f"Session ID: {session_id}")
    print(f"Total Comparisons: {result['total_comparisons']}")
    
    if result['comparisons']:
        print("\n📊 Detailed Comparison Data:")
        for i, comp in enumerate(result['comparisons'], 1):
            print(f"\n{i}. Query: {comp['query']}")
            print("   Responses:")
            for model in ['groq', 'chatgpt', 'gemini']:
                if model in comp:
                    print(f"     {model.capitalize()}: {comp[model]['time']:.3f}s")

def save_comparison_to_file(session_id, filename="comparison_results.json"):
    """Save comparison data for assignment report"""
    print_section("8. Saving Comparison Data")
    
    response = requests.get(f"{BASE_URL}/sessions/{session_id}/comparisons")
    result = response.json()
    
    with open(filename, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"✓ Comparison data saved to {filename}")
    print(f"  Use this data for your comparative analysis in the report")

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(" HEALTHCARE CHATBOT - TESTING SUITE")
    print(" Assignment: National Programme for Occupational Diseases")
    print("="*70)
    
    # Check if server is running
    if not test_health_check():
        return
    
    time.sleep(1)
    
    # Run tests
    try:
        # Test individual models
        for model in ['groq']:  # Test one model quickly
            test_single_chat(model)
            time.sleep(1)
        
        # MOST IMPORTANT: Compare all models (for assignment)
        session_id = test_compare_models()
        time.sleep(1)
        
        # Test FAQ system
        test_faq_system()
        time.sleep(1)
        
        # Test predefined scenarios
        test_predefined_scenarios()
        time.sleep(1)
        
        # Get analysis summary
        get_analysis_summary()
        time.sleep(1)
        
        # Generate comparison report
        generate_comparison_report(session_id)
        time.sleep(1)
        
        # Save data for report
        save_comparison_to_file(session_id)
        
        print("\n" + "="*70)
        print(" ✓ ALL TESTS COMPLETED SUCCESSFULLY")
        print("="*70)
        print("\nNext Steps for Assignment:")
        print("1. Check comparison_results.json for analysis data")
        print("2. Run /compare endpoint with different queries")
        print("3. Document prompt iterations in your report")
        print("4. Create comparative analysis table")
        print("5. Build FAQ database (already done - 15+ FAQs)")
        print("\nAPI Documentation: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
        print("Make sure all API keys are set in .env file")

if __name__ == "__main__":
    main()


# ============= ADDITIONAL UTILITY FUNCTIONS =============

def create_sample_env_file():
    """Create sample .env file"""
    env_content = """# API Keys for Healthcare Chatbot
# Get your API keys from:
# Groq: https://console.groq.com
# OpenAI: https://platform.openai.com
# Google: https://makersuite.google.com/app/apikey

GROQ_API_KEY=your_groq_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_gemini_api_key_here

# App Configuration
ALLOWED_ORIGINS=*
"""
    
    with open('.env.example', 'w') as f:
        f.write(env_content)
    
    print("✓ Created .env.example file")
    print("  Copy it to .env and add your API keys")


def create_requirements_file():
    """Create requirements.txt"""
    requirements = """fastapi==0.104.1
uvicorn==0.24.0
groq==0.4.1
openai==1.3.0
google-generativeai==0.3.1
python-dotenv==1.0.0
pydantic==2.5.0
requests==2.31.0
"""
    
    with open('requirements.txt', 'w') as f:
        f.write(requirements)
    
    print("✓ Created requirements.txt file")


# Run setup if needed
if __name__ == "__main__" and "--setup" in __import__('sys').argv:
    print("Setting up project files...")
    create_sample_env_file()
    create_requirements_file()
    print("\nSetup complete! Next steps:")
    print("1. Copy .env.example to .env")
    print("2. Add your API keys to .env")
    print("3. Run: pip install -r requirements.txt")
    print("4. Run: python healthcare_chatbot_assignment.py")
    print("5. Run tests: python test_chatbot.py")