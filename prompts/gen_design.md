# REQUEST: System Architecture for Deep Research Agent

**Role:** You are a Principal Software Architect specializing in LLM Agentic Workflows.
**Task:** Design the architecture, sub-agent flows, and tool schemas for a Deep Research System based on the requirements below.

## 1. System Mission & Scope
*   **Core Objective:** research through given document either in chunk or single document to 
*   **Definition of "Deep":** [e.g., "The system must not just read the first Google page. It must click links, read PDFs, cross-reference data, and perform a recursive loop until it has sufficient evidence."]
*   **Target User:** [e.g., "Investment Analysts," "Academic Researchers," or "General Public."]

## 2. The "Anthropic Skills" Integration
*I require the system to utilize the tools defined in the `anthropics/skills` repository. Please integrate the following specifically:*

*   **Computer Use (Browser/GUI):** [e.g., "Yes, use a headless browser to navigate complex sites," OR "No, stick to HTTP APIs/Curl."]
*   **Bash Tool:** [e.g., "Yes, the agent should be able to write and execute Python scripts to analyze data or scrape websites."]
*   **Text Editor:** [e.g., "Yes, the agent should maintain a 'Notes.md' file that it progressively updates using the edit tool."]

## 3. Agent Topology (The "Team")
*   **Orchestration Style:** [e.g., "A 'Planner' agent manages a queue of tasks," OR "A cyclical graph where a 'Researcher' and 'Reviewer' loop until satisfied."]
*   **Required Sub-Agents:**
    1. [Agent Name, e.g., Primary Researcher]: [Responsibility]
    2. [Agent Name, e.g., Code Executor]: [Responsibility]
    3. [Agent Name, e.g., The Editor]: [Responsibility]

## 4. Workflows & State
*   **The Iteration Loop:** [Describe how the system decides to stop searching. e.g., "Stop when 5 unique sources are found," or "Stop when the Critic Agent gives a score of 9/10."]
*   **Memory Handling:** [e.g., "Pass the full context history," OR "Summarize previous steps into a 'State' object to save tokens."]

## 5. Output Format
*   **Final Deliverable:** [e.g., "A single Markdown file," "A zip file containing code and a report," or "A JSON object."]

## 6. Specific Constraints
*   [e.g., "Must cite every claim with a URL."]
*   [e.g., "If the Bash tool fails twice, switch to browser-based search."]