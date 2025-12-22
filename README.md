Safe Refactor
=============

**SafeRefactor** is an agentic framework designed to automate the reduction of technical debt in legacy Python codebases while strictly preserving behavioral correctness. It addresses the "hallucination" challenge in LLM-based coding agents by implementing a **Test-Driven Verification Loop** that locks in behavior before any code modification occurs.

  ## Research Problem
Large Language Models (LLMs) are capable of refactoring complex code but often introduce subtle regression bugs (e.g., incorrect boundary logic, missing edge case handling). In critical software systems, "mostly correct" is not acceptable.

**SafeRefactor solves this by reversing the standard workflow:**
1.  **Analyze** complexity first.
2.  **Generate Tests** for the legacy code to capture its current behavior (bugs and all).
3.  **Refactor** only after a behavioral baseline is established.
4.  **Verify** the new code against the generated baseline.

## The Pipeline

1.  **Static Analysis (The Analyst):**
    *   Scans the repository using Abstract Syntax Trees (AST) via `radon`.
    *   Identifies functions with high Cyclomatic Complexity (CC > 10).
    *   Queues them for refactoring.

2.  **Behavioral Locking (The QA Agent):**
    *   Uses **Llama 3** (via Groq) to generate a comprehensive `pytest` suite for the specific function.
    *   Ensures the test suite passes on the *original* code before proceeding.

3.  **Automated Refactoring (The Architect):**
    *   Prompts the LLM to apply specific refactoring patterns (Guard Clauses, Method Extraction, Dictionary Dispatch).
    *   Strictly instructed to preserve logic for edge cases (e.g., negative values, inactive flags).

4.  **Verification & Self-Correction:**
    *   Runs the generated test suite against the *refactored* code.
    *   **Pass:** The refactored code is saved.
    *   **Fail:** The system automatically **reverts** the changes to prevent regression.

## Empirical Results (Experimental)

Tested on a high-complexity data processing algorithm (`process_data`):

| Metric | Legacy Code | Refactored Code | Improvement |
| :--- | :--- | :--- | :--- |
| **Cyclomatic Complexity** | 9 | 3 | **-66%** |
| **Cognitive Complexity** | High | Low | **Significant** |
| **Test Pass Rate** | N/A | 100% | **Verified** |

> *During development, the 8B model frequently attempted to simplify logic incorrectly (e.g., removing negative value clamping). The SafeRefactor harness successfully detected 100% of these regressions and prevented the merge.*

## Installation & Usage

### Prerequisites
*   Python 3.10+
*   Groq API Key 
### Setup
1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/SafeRefactor.git
    cd SafeRefactor
    ```

2.  **Install dependencies:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```
    *(Note: If `requirements.txt` is missing, install: `pip install groq radon pytest python-dotenv`)*

3.  **Configure API Key:**
    Create a `.env` file in the root directory:
    ```text
    GROQ_API_KEY=gsk_your_actual_api_key_here
    ```

### Running the Pipeline

**Step 1: Detect Complex Code**
Scan `legacy_code.py` (or target file) for functions with high complexity.
```bash
python analyst.py
```
*Output: Generates `refactor_queue.json`*

**Step 2: Generate Safety Tests**
Create a regression test suite for the identified functions.
```bash
python agent.py
```
*Output: Creates `tests/test_<function>.py`*

**Step 3: Refactor & Verify**
Attempt to refactor the code and automatically verify it.
```bash
python refactorer.py
```
*Output: Generates `refactored_code.py` (if successful) or reverts changes (if failed).*

## Future Work
*   Implement **Chain-of-Thought (CoT)** prompting to improve the reasoning capabilities of smaller 8B models.
*   Add a **Self-Repair Loop** where the agent analyzes the `pytest` error output to fix its own code iteratively.
*   Expand analysis metrics to include **Halstead Metrics** and **Maintainability Index**.

## License
MIT License. Open for research and educational use.
