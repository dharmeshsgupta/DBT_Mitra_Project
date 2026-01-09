import google.generativeai as genai
import os

# Replace with your actual key if not using environment variables, 
# or ensure os.environ has it.
api_key = "AIzaSyCiB7CsHgrVHyHF8UDo5NIBABKudx4Mffs" 

genai.configure(api_key=api_key)

print("Listing available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")