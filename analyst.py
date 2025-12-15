import json
import radon.complexity as radon_cc
from radon.visitors import Function

def analyze_file(file_path, min_complexity=5):
    """
    Scans a file for functions with complexity > min_complexity.
    Returns a list of 'smelly' functions with their source code.
    """
    with open(file_path, "r") as f:
        code = f.read()

    # Get all function blocks and their complexity
    blocks = radon_cc.cc_visit(code)
    
    smelly_functions = []

    for block in blocks:
        # only care about Functions (not classes for now)
        if isinstance(block, Function):
            if block.complexity > min_complexity:
                # Extract the specific lines of code for this function
                # Radon gives us the start and end lines
                lines = code.splitlines()
                # Adjust for 0-based indexing vs 1-based line numbers
                func_source = "\n".join(lines[block.lineno - 1 : block.endline])
                
                function_data = {
                    "file_path": file_path,
                    "name": block.name,
                    "complexity": block.complexity,
                    "start_line": block.lineno,
                    "end_line": block.endline,
                    "source_code": func_source
                }
                smelly_functions.append(function_data)

    return smelly_functions

if __name__ == "__main__":
    # Test on our dummy file
    target_file = "legacy_code.py"
    results = analyze_file(target_file, min_complexity=5) # Low threshold for testing
    
    # Save to a JSON file (This is the input for your LLM Agent)
    with open("refactor_queue.json", "w") as f:
        json.dump(results, f, indent=4)
        
    print(f"Found {len(results)} complex functions.")
    print(f"Saved to refactor_queue.json")
