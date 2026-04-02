import os
import json
import time
import argparse
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai

# Load the search engine we built in Phase 2
from search_engine import SchemeSearchEngine

# Load the Eligibility Engine we built in Phase 4
from eligibility_engine import EligibilityEngine

# Load environment variables
load_dotenv()

class YojnaAssistant:
    def __init__(self):
        print("🤖 Initializing Yojna AI Assistant (Gemini Version)...")
        
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
            
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        
        self.search_engine = SchemeSearchEngine()
        self.eligibility_engine = EligibilityEngine()
        
    def format_evaluated_schemes(self, evaluated_schemes):
        """Formats the evaluated schemes (after Eligibility Check) for the LLM."""
        context = ""
        for i, eval_res in enumerate(evaluated_schemes, 1):
            scheme = eval_res['scheme_data']
            context += f"--- Scheme {i} ---\n"
            context += f"Name: {scheme.get('scheme_name', 'N/A')}\n"
            context += f"URL: {scheme.get('url', 'N/A')}\n"
            context += f"Description: {scheme.get('description', 'N/A')}\n"
            
            # Eligibility Engine Results
            context += f"Eligibility Status: {'ELIGIBLE' if eval_res['eligible'] else 'NOT ELIGIBLE'}\n"
            context += f"Matched Rules: {', '.join(eval_res['matched_rules']) if eval_res['matched_rules'] else 'None'}\n"
            context += f"Failed Rules: {', '.join(eval_res['failed_rules']) if eval_res['failed_rules'] else 'None'}\n"
            
            # Add benefits if available
            if 'benefits' in scheme and scheme['benefits']:
                bens = scheme['benefits']
                if isinstance(bens, list):
                    bens = ", ".join(bens[:3]) # Limit to top 3 for brevity
                context += f"Benefits: {bens}\n"
                
            # Add original eligibility if available
            if 'eligibility' in scheme and scheme['eligibility']:
                elig = scheme['eligibility']
                if isinstance(elig, list):
                    elig = ", ".join(elig[:3])
                context += f"Original Eligibility Criteria: {elig}\n"
                
            # Add application process if available
            if 'application_process' in scheme and scheme['application_process']:
                app = scheme['application_process']
                if isinstance(app, list):
                    app = ", ".join(app[:3])
                context += f"Application Process: {app}\n"
                
            context += "\n"
        return context

    def get_llm_response(self, user_query, user_profile, retrieved_context):
        """Calls Gemini API to generate a structured response based on the context."""
        
        prompt = f"""
You are Yojna AI, an assistant helping users find government schemes in India.

User Profile:
{json.dumps(user_profile, indent=2)}

User Query:
{user_query}

Evaluated Schemes:
{retrieved_context}

Instructions:
- Recommend top 3-5 schemes from the 'Evaluated Schemes' provided.
- Explain why each scheme is relevant to the user query AND user profile.
- If a scheme is 'NOT ELIGIBLE' based on the Evaluated Schemes data, clearly explain WHY (using the 'Failed Rules').
- If they are 'ELIGIBLE', mention the 'Matched Rules'.
- Summarize original eligibility and how to apply.
- Keep answer structured and simple.
- Do NOT hallucinate beyond given data.

Output Format (STRICT):
Top Recommendations:

1. [Scheme Name]
   - Eligibility Status: [Eligible / Not Eligible]
   - Why: [1 sentence explanation combining query relevance and profile match/mismatch]
   - Benefits: [Bullet points]
   - How to apply: [Brief summary]
   - Link: [URL]

2. [Scheme Name]
...
"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2, # Keep it factual
                )
            )
            return response.text
        except Exception as e:
            return f"❌ Error communicating with LLM: {str(e)}"

    def chat(self, user_query, user_profile=None):
        """Main pipeline: Query -> Search -> Eligibility Check -> LLM -> Response"""
        start_time = time.time()
        
        if not user_profile:
            user_profile = {} # Default empty profile
            
        print(f"\n🔍 Searching database for: '{user_query}'...")
        # Step 1: Retrieve top 5 schemes from FAISS
        query_vector = self.search_engine.model.encode([user_query], convert_to_numpy=True)
        import faiss
        faiss.normalize_L2(query_vector)
        D, I = self.search_engine.index.search(query_vector, 5) # Get top 5
        
        retrieved_schemes = []
        for idx in I[0]:
            if idx != -1:
                retrieved_schemes.append(self.search_engine.metadata[idx])
                
        if not retrieved_schemes:
            return "I couldn't find any relevant schemes in the database."
            
        # Step 2: Run Eligibility Engine
        print("⚖️ Running Eligibility Check against User Profile...")
        evaluated_schemes = self.eligibility_engine.filter_and_rank(user_profile, retrieved_schemes)
            
        # Step 3: Format context
        context_text = self.format_evaluated_schemes(evaluated_schemes)
        
        print("🧠 Generating response with Gemini...")
        # Step 4: Get LLM response
        answer = self.get_llm_response(user_query, user_profile, context_text)
        
        elapsed_time = time.time() - start_time
        print(f"\n⏱️ Response generated in {elapsed_time:.2f} seconds\n")
        
        return answer

def interactive_chat():
    try:
        assistant = YojnaAssistant()
    except ValueError as e:
        print(f"❌ {e}")
        print("Please create a .env file and add your GEMINI_API_KEY.")
        return
        
    print("\n" + "="*50)
    print("Welcome to YOJNA AI Assistant! 🇮🇳")
    print("Type 'quit' or 'exit' to stop.")
    print("="*50 + "\n")
    
    while True:
        try:
            query = input("\nYou: ")
            if query.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
            if not query.strip():
                continue
                
            response = assistant.chat(query)
            
            print("\n🤖 Yojna AI:\n")
            print(response)
            print("-" * 50)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

def run_tests():
    """Run automated tests on predefined queries."""
    try:
        assistant = YojnaAssistant()
    except ValueError as e:
        print(f"❌ {e}")
        return
        
    test_cases = [
        {
            "query": "scholarship for students",
            "profile": {
                "age": 20,
                "gender": "male",
                "category": "OBC",
                "income": 100000,
                "occupation": "student"
            }
        },
        {
            "query": "startup funding",
            "profile": {
                "age": 30,
                "gender": "female",
                "category": "General",
                "income": 500000,
                "occupation": "business"
            }
        },
        {
            "query": "loan for business",
            "profile": {
                "age": 45,
                "gender": "male",
                "category": "SC",
                "income": 200000,
                "occupation": "business"
            }
        }
    ]
    
    for case in test_cases:
        query = case["query"]
        profile = case["profile"]
        print(f"\n{'='*50}\nTesting Query: '{query}'")
        print(f"Profile: {json.dumps(profile)}")
        print('='*50)
        
        response = assistant.chat(query, user_profile=profile)
        print("\n🤖 Yojna AI:\n")
        print(response)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Yojna AI Chatbot (Gemini Version)")
    parser.add_argument("--test", action="store_true", help="Run automated test queries")
    args = parser.parse_args()
    
    if args.test:
        run_tests()
    else:
        interactive_chat()
