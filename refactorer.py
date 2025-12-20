import json
import os
import subprocess
from groq import Groq
import sys
from dotenv import load_dotenv

# Load env variables
load_dotenv()
API_KEY = os.environ.get("GROQ_API_KEY")
if not API_KEY:
    print("Error: GROQ_API_KEY not found in .env")
    sys.exit(1)

client = Groq(api_key=API_KEY)

def extract_code(text):
    """Robust code extractor"""
    # 1. Try to find standard markdown blocks
    if "```":
        text = text.split("```python")[1]
    elif "```":
        text = text.split("```")[1]
        
    # 2. Clean up trailing markdown
    if "```":
        text = text.split("```")[0]
        
    # 3. Clean up leading "python" word if it appears on the first line
    lines = text.strip().splitlines()
    if lines and lines[0].strip().lower() == "python":
        lines = lines[1:]
        
    return "\n".join(lines).strip()

def refactor_function(func_data):
    """Ask LLM to lower the complexity"""
    print(f"Refactoring {func_data['name']} (Current CC: {func_data['complexity']})...")
    
    prompt = f"""
    You are a Senior Python Architect.
    
    GOAL: Refactor this function to reduce Cyclomatic Complexity.
    
    RULES:
    1. BREAK IT DOWN: Extract logic into small helper functions.
    2. SIMPLIFY: Remove nested ifs. Use guard clauses or dictionaries.
    3. BEHAVIOR: MUST behave EXACTLY the same.
    4. OUTPUT: Return ONLY the full Python code (including helper functions).
    
    ORIGINAL CODE:
    {func_data['source_code']}
    """
    
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.1-8b-instant",
        temperature=0.0,
    )
    
    return extract_code(chat_completion.choices[0].message.content)

def validate_refactor(test_file):
    """Runs pytest on the specific test file"""
    print(f"Running tests on {test_file}...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", test_file], 
        capture_output=True, 
        text=True
    )
    
    if result.returncode == 0:
        print("SUCCESS! Tests Passed.")
        return True
    else:
        print("FAILURE! Tests Failed.")
        print(result.stdout)
        return False

def main():
    queue_file = "refactor_queue.json"
    source_file = "legacy_code.py"
    output_file = "refactored_code.py"
    
    if not os.path.exists(queue_file):
        print("No queue found.")
        return

    with open(queue_file, "r") as f:
        queue = json.load(f)

    # Read original content
    with open(source_file, "r") as f:
        original_content = f.read()
    
    # Start with a copy of the original content
    new_content = original_content

    for func in queue:
        # 1. Get new code from AI
        new_code = refactor_function(func)
        
        # 2. Replace in the NEW content string (not the file yet)
        if func['source_code'] in new_content:
            new_content = new_content.replace(func['source_code'], new_code)
        else:
            print(f"Could not find code block for {func['name']}")

    # 3. Save to NEW file
    with open(output_file, "w") as f:
        f.write(new_content)
    print(f"📄 Saved refactored code to: {output_file}")

   
if __name__ == "__main__":
    main()
