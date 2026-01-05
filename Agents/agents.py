
from clients.llm_client import *
from App_Constants.constants import *
from dotenv import load_dotenv
load_dotenv()

#Health Agent
def health_llm_agent(state_window):
    derived = state_window["derived_metrics"]
    flags = state_window["flags"]

    prompt = f"""
                You are a spacecraft health monitoring agent.

                Recent derived metrics:
                {derived}

                Recent flags:
                {flags}

                Task:
                1. Assess spacecraft health.
                2. Identify operational risks.
                3. Provide mission-style recommendations.
                4. Do NOT generate spacecraft commands.

                Respond in structured text with:
                Assessment (two sentence max)
                Risk Level (two sentence max)
                Recommendations (two sentence max)
                Confidence (two sentence max)
                """

    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Health LLM Agent",
        "raw_response": response
    }

#Orbit & Attitude Agent
def orbit_llm_agent(state_window):
    states = state_window["states"]

    prompt = f"""
            You are an orbit and attitude analysis agent.

            Recent spacecraft states:
            {states}

            Task:
            1. Assess orbit and attitude stability.
            2. Identify degradation or uncertainty.
            3. Suggest operational follow-ups.
            4. Do NOT propose maneuvers or commands.

            Respond with:
            Assessment (two sentence max)
            Risk Level (two sentence max)
            Recommendations (two sentence max)
            Confidence (two sentence max)
            """

    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Orbit & Attitude LLM Agent",
        "raw_response": response
    }

#Operations_Synthesis Agent
def ops_synthesis_agent(agent_outputs):
    prompt = f"""
                You are a mission operations advisor.

                Subsystem agent reports:
                {agent_outputs}

                Task:
                1. Synthesize overall mission guidance.
                2. Resolve conflicting recommendations.
                3. Produce human-readable ops guidance.
                4. Do NOT issue commands.

                Respond with:
                Assessment (two sentence max)
                Risk Level (two sentence max)
                Recommendations (two sentence max)
                Confidence (two sentence max)
                """

    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Operations Synthesis Agent",
        "raw_response": response
    }


def generate_mission_guidelines(ops_synthesis_text):
    prompt = f"""
You are a Mission Operations Planning Advisor.

You are provided with a detailed mission operations assessment produced by
subsystem and operations analysis teams.

INPUT (Mission Operations Assessment):
-------------------------------------
{ops_synthesis_text}
-------------------------------------

TASK:
Convert the assessment into HUMAN-EXECUTABLE, REVIEW-READY mission guidance.

STRICT RULES:
- DO NOT generate spacecraft commands.
- DO NOT include command syntax, parameters, or execution steps.
- Use advisory language only (Recommend, Consider, Evaluate, Monitor).
- Assume a human flight controller will review and implement decisions.
- Guidance must be suitable for an official Mission Ops Planning Note.

OUTPUT FORMAT:(Each section should be two sentence max)
Return guidance with the following sections clearly labeled as:

1. Operational Context 
2. Decision Assumptions
3. Preconditions for Any Action
4. Recommended Operational Guidelines
5. Explicit Non-Actions
6. Constraints and Safety Boundaries
7. Review and Approval Requirement
8. Confidence Statement
"""


    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Mission Guidelines Agent",
        "raw_response": response
    }


def predictive_foresight_agent(state_window, ops_synthesis_text):
    prompt = f"""
You are a Mission Predictive Analysis Agent.

INPUTS:
1. Recent spacecraft state window (time-ordered):
{state_window}

2. Mission operations assessment:
{ops_synthesis_text}

TASK:
Provide a narrative predictive analysis for the NEXT 1–3 ORBITS.

RULES:
- Do NOT simulate physics.
- Do NOT generate commands.
- Use conditional language ("if trend continues").
- Focus on operational risk and preparedness.

OUTPUT SECTIONS:
1. Prediction Horizon (two sentence max)
2. Expected State Evolution (two sentence max)
3. Potential Risk Scenarios (two sentence max)
4. Early Warning Indicators (two sentence max)
5. Recommended Operational Posture (two sentence max)
"""


    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Predictive Foresight Agent",
        "raw_response": response
    }


def explainability_agent(
    state_window,
    ops_guidelines_text,
    prediction_text
):
    prompt = f"""
You are a Mission Explainability & Certification Agent.

INPUTS:
1. Recent spacecraft state history:
{state_window}

2. Mission command guidelines:
{ops_guidelines_text}

3. Predictive foresight analysis:
{prediction_text}

TASK:
Explain WHY the recommendations exist and WHAT evidence supports them.

RULES:
- Do NOT add new recommendations.
- Do NOT infer unknown data.
- Explicitly state assumptions and limitations.
- Emphasize human accountability.

OUTPUT SECTIONS:
1. Explanation Summary
2. Evidence-to-Guideline Mapping
3. Assumptions and Uncertainties
4. Known Limitations
5. Human Accountability Statement
"""


    message = client_claude.messages.create(
    model=os.getenv("CLAUDE_MODEL_45"),
    max_tokens=sonnet_max_tokens_1,
    thinking={
      "type": "enabled",
      "budget_tokens": sonnet_budget_tokens},
    messages= [
        {
            "role": "user",
            "content": prompt
        }
    ])  
    
    response = message.content[1].text
    return {
        "agent": "Explainability Agent",
        "raw_response": response
    }