import json
import os
import re
from groq import Groq

# --- CONFIGURATION ---
API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=API_KEY)

def clean_llm_output(text):
    """
    LLMs often chat ("Here is the code:"). We need to extract JUST the Python code.
    """
    # Look for code between `````` blocks
    pattern = r"``````"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    # Fallback: if no markdown blocks, return the whole text but warn
    return text.strip()

def generate_test_for_function(func_data):
    """
    Prompts Llama 3 to write a pytest for a specific function.
    """
    function_name = func_data['name']
    source_code = func_data['source_code']
    
    print(f"Agent is generating tests for: {function_name}...")

    prompt = f"""
    You are an expert QA Engineer. I will give you a Python function that is messy.
    
    YOUR GOAL: Write a `pytest` unit test for it.
    
    CRITICAL RULES:
    1. Read the code logic CAREFULLY.
    2. If the code says `if item['value'] > 10`, then a value of 10 goes to the ELSE block.
    3. CALCULATE EXPECTED RESULTS MANUALLY based on the code provided.
    4. Do not guess. Trace the execution.
    5. Output ONLY Python code.
    
    THE FUNCTION TO TEST:
    {source_code}
    """

    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "You are a strict coding assistant that outputs only Python code."},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.1-8b-instant",
        temperature=0.1, # Low temperature for more deterministic/precise code
    )

    raw_response = chat_completion.choices[0].message.content
    return clean_llm_output(raw_response)

def main():
    # 1. Load the Queue
    queue_file = "refactor_queue.json"
    if not os.path.exists(queue_file):
        print(f"Error: {queue_file} not found. Run analyst.py first.")
        return

    with open(queue_file, "r") as f:
        queue = json.load(f)

    # 2. Create tests folder if it doesn't exist
    if not os.path.exists("tests"):
        os.makedirs("tests")
        # Create an empty __init__.py so pytest can find modules
        open("tests/__init__.py", "w").close()

    # 3. Process the queue
    for func_data in queue:
        test_code = generate_test_for_function(func_data)
        
        # Save the test file
        test_filename = f"tests/test_{func_data['name']}.py"
        with open(test_filename, "w") as f:
            f.write(test_code)
            
        print(f"Generated test suite: {test_filename}")

if __name__ == "__main__":
    main()
