import json
import os
import subprocess
from groq import Groq
import sys

# --- CONFIGURATION ---
API_KEY = os.environ.get("GROQ_API_KEY") 
client = Groq(api_key=API_KEY)

def extract_code(text):
    # Check for explicit python block
    marker_python = "```python"
    marker_generic = "```"
    
    if marker_python in text:
        # Split by ```
        content = text.split(marker_python)[1]
        # Split by ``` to remove the closing tag
        return content.split(marker_generic)[0].strip()
        
    if marker_generic in text:
        # Split by ```
        parts = text.split(marker_generic)
        if len(parts) >= 3:
            return parts.strip()[1]
            
    return text.strip()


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
        model="llama-3.1-8b-instant", # Or "llama-3.3-70b-versatile" if available
        temperature=0.0
    )
    
    return extract_code(chat_completion.choices[0].message.content)

def validate_refactor(original_file, backup_file):
    """Runs pytest to see if we broke anything"""
    print("Running regression tests...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"], 
        capture_output=True, 
        text=True
    )
    
    if result.returncode == 0:
        print("SUCCESS! Tests Passed. Refactoring accepted.")
        return True
    else:
        print("FAILURE! Tests Failed. Reverting changes.")
        print(result.stdout)
        print(result.stderr)
        # Revert
        os.replace(backup_file, original_file)
        return False

def main():
    queue_file = "refactor_queue.json"
    target_file = "legacy_code.py"
    backup_file = "legacy_code.py.bak"
    
    if not os.path.exists(queue_file):
        print("No queue found.")
        return

    with open(queue_file, "r") as f:
        queue = json.load(f)

    # Backup original code before touching it
    with open(target_file, "r") as f:
        original_content = f.read()
    with open(backup_file, "w") as f:
        f.write(original_content)

    for func in queue:
        # 1. Get new code from AI
        new_code = refactor_function(func)
        
        # 2. Inject it into the file (Primitive replace for demo)
        # In a real app, we'd use AST to replace strictly the function node
        # For now, we replace the string string-matched
        if func['source_code'] in original_content:
            modified_content = original_content.replace(func['source_code'], new_code)
            
            # Write new file
            with open(target_file, "w") as f:
                f.write(modified_content)
                
            # 3. Verify
            if not validate_refactor(target_file, backup_file):
                print("Refactoring skipped due to test failure.")
                # Restore original content for next iteration/exit
                with open(target_file, "w") as f:
                    f.write(original_content)
        else:
            print("Could not find original code block to replace.")

    # Clean up backup if successful (Optional, or keep it for safety)
    # os.remove(backup_file)

if __name__ == "__main__":
    main()
