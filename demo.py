from Agents.agents import *
from State_Builder_modules.run_state_history import window
from Ingest_modules.main_ingest import *

#to run the main_ingest.py file(store the hard_coded states in data folder)
main()

health_report = health_llm_agent(window)
print("\n---Health_Agents_report----\n")
print(health_report["raw_response"])

orbit_report = orbit_llm_agent(window)
print("\n---Orbit_Agents_report----\n")
print(orbit_report["raw_response"])

ops_report = ops_synthesis_agent([
    health_report["raw_response"],
    orbit_report["raw_response"]
])
print("\n---Ops_Synthesis_Agents_report----\n")
print(ops_report["raw_response"])

mission_guidelines = generate_mission_guidelines(ops_report["raw_response"])
print("\n---Mission_Guidelines_Agents_report----\n")
print(mission_guidelines["raw_response"])

predictive_foresight = predictive_foresight_agent(window, ops_report["raw_response"])
print("\n---Predictive_Foresight_Agents_report----\n")
print(predictive_foresight["raw_response"])

explainability = explainability_agent(window, mission_guidelines["raw_response"], predictive_foresight["raw_response"])
print("\n---Explainability_Agents_report----\n")
print(explainability["raw_response"])
