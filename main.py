import os
import glob
from typing import Dict, TypedDict, Optional
from langgraph.graph import StateGraph, END
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# Initialize LLM
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# Define State
class AgentState(TypedDict):
    files: Dict[str, str]
    bug_reports: Optional[Dict[str, str]]
    docs: Optional[Dict[str, str]]
    fixed_code: Optional[Dict[str, str]]

# Node 1: Code Reader
def read_code(state: AgentState):
    print("--- Reading Code ---")
    files = {}
    # Read files from src directory
    for f in glob.glob("src/**/*.py", recursive=True):
        with open(f, 'r') as file:
            files[f] = file.read()
    return {"files": files}

# Node 2: Bug Finder
def bug_finder(state: AgentState):
    print("--- Finding Bugs ---")
    bug_prompt = PromptTemplate(
        input_variables=["filename", "code"],
        template="""
        You are a senior software engineer. Review the following Python code `{filename}`.
        Identify potential bugs, bad practices, or optimizations.
        Code:
        ```python
        {code}
        ```
        Return a JSON with issues and suggestions.
        """
    )
    chain = LLMChain(llm=llm, prompt=bug_prompt)
    results = {}
    for fname, code in state["files"].items():
        print(f"Analyzing {fname} for bugs...")
        results[fname] = chain.run(filename=fname, code=code)
    return {"bug_reports": results}

# Node 3: Doc Generator
def doc_generator(state: AgentState):
    print("--- Generating Docs ---")
    doc_prompt = PromptTemplate(
        input_variables=["filename", "code"],
        template="""
        You are an AI technical writer. Generate clear, concise documentation for `{filename}`.
        Explain the purpose, main functions, and how this file fits into the larger system.
        Code:
        ```python
        {code}
        ```
        """
    )
    chain = LLMChain(llm=llm, prompt=doc_prompt)
    docs = {}
    for fname, code in state["files"].items():
        print(f"Generating docs for {fname}...")
        docs[fname] = chain.run(filename=fname, code=code)
    return {"docs": docs}

# Node 4: Auto Fix
def auto_fix(state: AgentState):
    print("--- Auto Fixing ---")
    fix_prompt = PromptTemplate(
        input_variables=["filename", "code", "issues"],
        template="""
        You are an AI developer assistant. Apply simple fixes to the following file `{filename}`
        based on the issues listed below. Keep the code functional.

        Issues:
        {issues}

        Code:
        ```python
        {code}
        ```
        Return the updated code.
        """
    )
    chain = LLMChain(llm=llm, prompt=fix_prompt)
    fixed = {}
    # Check if bug_reports exists
    if not state.get("bug_reports"):
        return {"fixed_code": {}}
        
    for fname, issues in state["bug_reports"].items():
        print(f"Fixing {fname}...")
        code = state["files"][fname]
        fixed[fname] = chain.run(filename=fname, code=code, issues=issues)
    return {"fixed_code": fixed}

# Define the Graph
workflow = StateGraph(AgentState)

workflow.add_node("reader", read_code)
workflow.add_node("bug_finder", bug_finder)
workflow.add_node("doc_gen", doc_generator)
workflow.add_node("auto_fix", auto_fix)

# Define edges
workflow.set_entry_point("reader")
workflow.add_edge("reader", "bug_finder")
workflow.add_edge("reader", "doc_gen")
workflow.add_edge("bug_finder", "auto_fix")
workflow.add_edge("doc_gen", END)
workflow.add_edge("auto_fix", END)

if __name__ == "__main__":
    app = workflow.compile()
    output = app.invoke({"files": {}, "bug_reports": {}, "docs": {}, "fixed_code": {}})

    print("\n--- Bug Reports ---\n")
    if output.get("bug_reports"):
        for fname, report in output["bug_reports"].items():
            print(f"File: {fname}\n{report}\n")

    print("\n--- Docs ---\n")
    if output.get("docs"):
        for fname, doc in output["docs"].items():
            print(f"File: {fname}\n{doc}\n")
    
    print("\n--- Fixed Code ---\n")
    if output.get("fixed_code"):
        for fname, code in output["fixed_code"].items():
             print(f"File: {fname}\n{code}\n")
