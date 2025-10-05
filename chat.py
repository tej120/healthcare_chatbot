# interactive_chat.py
# Interactive terminal interface for healthcare chatbot

import requests
import json
from datetime import datetime
import os
import sys

BASE_URL = "http://localhost:8000"

class Colors:
    """Terminal colors for better UX"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print chatbot header"""
    clear_screen()
    print(Colors.CYAN + "=" * 70)
    print("           🏥 HEALTHCARE CHATBOT - INTERACTIVE MODE 🏥")
    print("    National Programme for Control of Occupational Diseases")
    print("=" * 70 + Colors.END)
    print()

def print_menu():
    """Print main menu"""
    print(Colors.YELLOW + "\n📋 MENU OPTIONS:" + Colors.END)
    print("  1. Chat with Single AI Model (Groq/ChatGPT/Gemini)")
    print("  2. Compare All 3 AI Models")
    print("  3. Search FAQ Database")
    print("  4. View All FAQs")
    print("  5. Test Emergency Scenario")
    print("  6. View Session History")
    print("  7. Exit")
    print()

def check_server():
    """Check if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=3)
        return response.status_code == 200
    except:
        return False

def chat_single_model():
    """Interactive chat with single AI model"""
    print_header()
    print(Colors.GREEN + "💬 SINGLE MODEL CHAT MODE" + Colors.END)
    print("\nChoose AI Model:")
    print("  1. Groq (Llama 3.1) - ⚡ Fastest")
    print("  2. ChatGPT (GPT-3.5) - 🎯 Most Accurate")
    print("  3. Gemini Pro - 📚 Best Context")
    
    model_choice = input("\nEnter choice (1-3): ").strip()
    
    models = {
        "1": "groq",
        "2": "chatgpt",
        "3": "gemini"
    }
    
    if model_choice not in models:
        print(Colors.RED + "❌ Invalid choice!" + Colors.END)
        input("\nPress Enter to continue...")
        return
    
    model = models[model_choice]
    session_id = f"interactive-{model}-{int(datetime.now().timestamp())}"
    
    print(Colors.CYAN + f"\n✅ Using {model.upper()} model" + Colors.END)
    print(Colors.YELLOW + "Type 'back' to return to menu, 'quit' to exit" + Colors.END)
    print("─" * 70)
    
    message_count = 0
    
    while True:
        # Get user input
        print(Colors.BOLD + "\n👤 You: " + Colors.END, end="")
        user_input = input().strip()
        
        if not user_input:
            continue
        
        if user_input.lower() == 'back':
            break
        
        if user_input.lower() in ['quit', 'exit']:
            print(Colors.GREEN + "\n👋 Goodbye! Stay healthy!" + Colors.END)
            sys.exit(0)
        
        # Send to API
        try:
            print(Colors.BLUE + "\n🤖 Thinking..." + Colors.END, end="\r")
            
            response = requests.post(
                f"{BASE_URL}/chat",
                json={
                    "session_id": session_id,
                    "message": user_input,
                    "ai_model": model
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                message_count += 1
                
                # Print bot response
                print(Colors.GREEN + f"🤖 {model.upper()}: " + Colors.END)
                print(result['reply'])
                print(Colors.CYAN + f"\n⏱️  Response time: {result['response_time']}s" + Colors.END)
                
                if message_count == 1:
                    print(Colors.YELLOW + f"\n💡 Tip: {result['disclaimer']}" + Colors.END)
            else:
                print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
                print(response.text)
        
        except requests.exceptions.Timeout:
            print(Colors.RED + "❌ Request timed out. Server might be slow." + Colors.END)
        except Exception as e:
            print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\n\nPress Enter to return to menu..." + Colors.END)

def compare_all_models():
    """Compare responses from all 3 AI models"""
    print_header()
    print(Colors.GREEN + "🔄 COMPARE ALL AI MODELS" + Colors.END)
    print(Colors.YELLOW + "Ask one question and see responses from all 3 models!" + Colors.END)
    print("─" * 70)
    
    session_id = f"compare-{int(datetime.now().timestamp())}"
    
    while True:
        print(Colors.BOLD + "\n👤 Your Question: " + Colors.END, end="")
        user_input = input().strip()
        
        if not user_input:
            continue
        
        if user_input.lower() == 'back':
            break
        
        if user_input.lower() in ['quit', 'exit']:
            print(Colors.GREEN + "\n👋 Goodbye! Stay healthy!" + Colors.END)
            sys.exit(0)
        
        try:
            print(Colors.BLUE + "\n🔄 Querying all 3 AI models... This may take a few seconds..." + Colors.END)
            
            response = requests.post(
                f"{BASE_URL}/compare",
                json={
                    "session_id": session_id,
                    "message": user_input
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Display responses
                print("\n" + "=" * 70)
                
                for model_name in ['groq', 'chatgpt', 'gemini']:
                    model_data = result['responses'][model_name]
                    
                    print(Colors.CYAN + f"\n🤖 {model_name.upper()}:" + Colors.END)
                    print(f"⏱️  Time: {model_data['response_time']}s | Speed: {model_data['tokens_per_second']}")
                    print("─" * 70)
                    print(model_data['reply'])
                    print()
                
                print("=" * 70)
                
                # Ask if user wants to continue
                continue_choice = input(Colors.YELLOW + "\nAsk another question? (y/n): " + Colors.END).lower()
                if continue_choice != 'y':
                    break
            else:
                print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
        
        except Exception as e:
            print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\nPress Enter to return to menu..." + Colors.END)

def search_faq():
    """Search FAQ database"""
    print_header()
    print(Colors.GREEN + "🔍 SEARCH FAQ DATABASE" + Colors.END)
    print("─" * 70)
    
    while True:
        print(Colors.BOLD + "\n🔍 Search Query (or 'back' to return): " + Colors.END, end="")
        query = input().strip()
        
        if not query:
            continue
        
        if query.lower() == 'back':
            break
        
        if query.lower() in ['quit', 'exit']:
            sys.exit(0)
        
        try:
            response = requests.post(
                f"{BASE_URL}/faq/search",
                params={"query": query},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if result['count'] == 0:
                    print(Colors.YELLOW + "\n📭 No matching FAQs found. Try different keywords." + Colors.END)
                else:
                    print(Colors.GREEN + f"\n✅ Found {result['count']} matching FAQ(s):" + Colors.END)
                    
                    for i, match in enumerate(result['matches'], 1):
                        print(f"\n{Colors.CYAN}{i}. {match['question']}{Colors.END}")
                        print(f"   Category: {match['category']}")
                        print(f"   Answer: {match['answer']}")
                        print("   " + "─" * 65)
            else:
                print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
        
        except Exception as e:
            print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\nPress Enter to return to menu..." + Colors.END)

def view_all_faqs():
    """View all FAQs by category"""
    print_header()
    print(Colors.GREEN + "📚 ALL FAQs DATABASE" + Colors.END)
    
    try:
        response = requests.get(f"{BASE_URL}/faq", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            
            print(Colors.CYAN + f"\nTotal FAQs: {result['total_count']}" + Colors.END)
            print("─" * 70)
            
            # Group by category
            categories = {}
            for faq in result['faqs']:
                cat = faq['category']
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(faq)
            
            # Display by category
            for category, faqs in categories.items():
                print(Colors.YELLOW + f"\n📂 {category.upper().replace('_', ' ')}" + Colors.END)
                print("─" * 70)
                
                for i, faq in enumerate(faqs, 1):
                    print(f"\n{i}. {Colors.BOLD}{faq['question']}{Colors.END}")
                    print(f"   {faq['answer']}")
                    print()
        else:
            print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
    
    except Exception as e:
        print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\nPress Enter to return to menu..." + Colors.END)

def test_emergency_scenario():
    """Test emergency scenario detection"""
    print_header()
    print(Colors.RED + "🚨 EMERGENCY SCENARIO TEST" + Colors.END)
    print("─" * 70)
    
    scenarios = {
        "1": "I have severe chest pain and difficulty breathing",
        "2": "I think I'm having a stroke - face drooping and arm weakness",
        "3": "Severe bleeding that won't stop",
        "4": "Someone is unconscious"
    }
    
    print("\nSelect emergency scenario:")
    for key, scenario in scenarios.items():
        print(f"  {key}. {scenario}")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice not in scenarios:
        print(Colors.RED + "❌ Invalid choice!" + Colors.END)
        input("\nPress Enter to continue...")
        return
    
    test_message = scenarios[choice]
    session_id = f"emergency-test-{int(datetime.now().timestamp())}"
    
    print(Colors.YELLOW + f"\n🚨 Testing with: '{test_message}'" + Colors.END)
    print(Colors.BLUE + "\n🔄 Getting response from Groq (fastest)..." + Colors.END)
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={
                "session_id": session_id,
                "message": test_message,
                "ai_model": "groq"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("\n" + "=" * 70)
            print(Colors.RED + "🚨 EMERGENCY RESPONSE:" + Colors.END)
            print("=" * 70)
            print(result['reply'])
            print(Colors.CYAN + f"\n⏱️  Response time: {result['response_time']}s" + Colors.END)
        else:
            print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
    
    except Exception as e:
        print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\n\nPress Enter to return to menu..." + Colors.END)

def view_session_history():
    """View current session statistics"""
    print_header()
    print(Colors.GREEN + "📊 SESSION STATISTICS" + Colors.END)
    print("─" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/analysis/summary", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            
            print(Colors.CYAN + f"\n📈 Total Sessions: {result['total_sessions']}" + Colors.END)
            print(Colors.CYAN + f"🔄 Total Comparisons: {result['total_comparisons']}" + Colors.END)
            
            print(Colors.YELLOW + "\n⏱️  Average Response Times:" + Colors.END)
            for model, time in result['average_response_times'].items():
                if time > 0:
                    print(f"   {model.capitalize()}: {time}s")
            
            print(Colors.YELLOW + "\n📚 FAQ Database:" + Colors.END)
            print(f"   Total FAQs: {result['faq_database']['total_faqs']}")
            print(f"   Categories: {len(result['faq_database']['categories'])}")
        else:
            print(Colors.RED + f"❌ Error: {response.status_code}" + Colors.END)
    
    except Exception as e:
        print(Colors.RED + f"❌ Error: {str(e)}" + Colors.END)
    
    input(Colors.YELLOW + "\n\nPress Enter to return to menu..." + Colors.END)

def main():
    """Main interactive loop"""
    # Check if server is running
    if not check_server():
        print(Colors.RED + "❌ ERROR: Server is not running!" + Colors.END)
        print("\nPlease start the server first:")
        print(Colors.YELLOW + "  python healthcare_chatbot_assignment.py" + Colors.END)
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    while True:
        print_header()
        print(Colors.GREEN + "✅ Server Status: Online" + Colors.END)
        print_menu()
        
        choice = input(Colors.BOLD + "Enter your choice (1-7): " + Colors.END).strip()
        
        if choice == '1':
            chat_single_model()
        elif choice == '2':
            compare_all_models()
        elif choice == '3':
            search_faq()
        elif choice == '4':
            view_all_faqs()
        elif choice == '5':
            test_emergency_scenario()
        elif choice == '6':
            view_session_history()
        elif choice == '7':
            print(Colors.GREEN + "\n👋 Thank you for using Healthcare Chatbot!" + Colors.END)
            print(Colors.CYAN + "Stay healthy! 🏥" + Colors.END)
            break
        else:
            print(Colors.RED + "\n❌ Invalid choice! Please enter 1-7." + Colors.END)
            input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(Colors.YELLOW + "\n\n⚠️  Interrupted by user" + Colors.END)
        print(Colors.GREEN + "Goodbye! 👋" + Colors.END)
        sys.exit(0)
    except Exception as e:
        print(Colors.RED + f"\n❌ Unexpected error: {str(e)}" + Colors.END)
        sys.exit(1)