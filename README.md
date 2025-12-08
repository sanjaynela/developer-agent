# Developer Agent 🤖

This project implements an intelligent **Developer Agent** that automates code review, bug fixing, and documentation generation. It reads your codebase, identifies issues, proposes fixes, and writes documentation using Large Language Models (LLMs).

## 🚀 How It Works

The agent operates as a structured workflow (a graph) where data flows between specialized "nodes":

1.  **Reader Node**: Scans the `src/` directory and reads all Python files.
2.  **Bug Finder Node**: Analyzes each file to find potential bugs, bad practices, or missing optimizations.
3.  **Doc Generator Node**: Concurrently generates technical documentation for the code.
4.  **Auto Fix Node**: Takes the bug reports and attempts to automatically generate fixed code.

## 🛠️ Technologies Used

### LangChain 🦜🔗
**LangChain** provides the fundamental building blocks for working with LLMs. In this project, it is used for:
*   **Prompt Templates**: Defining the specific instructions sent to the LLM (e.g., "You are a senior engineer...").
*   **LLM Chains**: Connecting the prompt to the model (Llama 3 via Groq) to execute the request.

### LangGraph 🕸️
**LangGraph** is a library for building stateful, multi-actor applications with LLMs. It is used here to **orchestrate** the workflow.
*   **Why LangGraph?** Unlike a linear chain, LangGraph allows us to define a **complex flow** with branching and parallel execution.
*   **The Graph**: We define a `StateGraph` where each step (Node) passes a shared `AgentState` dictionary to the next step.
    *   The **Reader** passes file contents to both **Bug Finder** and **Doc Gen**.
    *   **Bug Finder** passes issues to **Auto Fix**.

## 🏃‍♂️ How to Run

1.  **Prerequisites**:
    *   Python 3.9+
    *   A Groq API Key (get one at [console.groq.com](https://console.groq.com))

2.  **Installation**:
    ```bash
    # Clone the repo
    git clone <your-repo-url>
    cd developer-agent

    # Create virtual environment
    python3 -m venv venv
    source venv/bin/activate

    # Install dependencies
    pip install -r requirements.txt
    ```

3.  **Setup**:
    *   Create a `.env` file in the root directory.
    *   Add your API Key: `GROQ_API_KEY=your_key_here`

4.  **Usage**:
    *   Place your Python files in the `src/` directory.
    *   Run the agent:
        ```bash
        python main.py
        ```
    *   View the output in the console (Bug Reports, Documentation, and Fixed Code).

## 📂 Project Structure

*   **`main.py`**: The core application logic containing the LangGraph definition and node functions.
*   **`src/`**: Directory where you place the python code you want the agent to analyze.
*   **`requirements.txt`**: List of Python dependencies.
*   **`.env`**: Configuration file for API keys (not committed to git).

## 📝 Code Overview (`main.py`)

### Nodes (Functions)

*   **`read_code(state)`**:
    *   **Purpose**: Reads all `.py` files from the `src/` folder.
    *   **Input**: Current state.
    *   **Output**: Updates `files` in the state.

*   **`bug_finder(state)`**:
    *   **Purpose**: specific LLM call to identify bugs in the code.
    *   **Input**: `files` from state.
    *   **Output**: Updates `bug_reports` with JSON-formatted issues.

*   **`doc_generator(state)`**:
    *   **Purpose**: Runs in parallel with bug finding. Generates markdown documentation.
    *   **Input**: `files` from state.
    *   **Output**: Updates `docs`.

*   **`auto_fix(state)`**:
    *   **Purpose**: Uses the bug reports to rewrite the code with fixes applied.
    *   **Input**: `files` and `bug_reports`.
    *   **Output**: Updates `fixed_code`.

### Graph Setup

*   **`AgentState`**: A TypedDict defining the shared memory structure (`files`, `bug_reports`, `docs`, `fixed_code`).
*   **`workflow = StateGraph(AgentState)`**: Initializes the graph.
*   **`workflow.add_node(...)`**: Registers the python functions as nodes.
*   **`workflow.add_edge(...)`**: Defines the flow (e.g., `reader` -> `bug_finder`).

### Understanding the Graph Code

 The `workflow` definition in `main.py` is the "blueprint" of the agent. Here is how it works:

 1.  **`workflow = StateGraph(AgentState)`**: Creates the graph and binds it to `AgentState`, ensuring all nodes share the same memory structure.
 2.  **`workflow.add_node(...)`**: Registers Python functions (like `read_code`) as official nodes in the graph.
 3.  **`workflow.set_entry_point("reader")`**: Tells the agent to start execution at the `reader` node.
 4.  **`workflow.add_edge("reader", ...)`**: Defines the traffic flow.
     *   **Parallel Execution**: We draw edges from `reader` to both `bug_finder` and `doc_gen`, causing them to run at the same time.
 5.  **`workflow.add_edge(..., END)`**: Marks the completion of a branch. When the flow hits `END`, that part of the job is done.
