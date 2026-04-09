# War Room Multi-Agent System

## Project Overview

This project simulates a cross-functional "war room" during a product launch using a multi-agent AI system. The system analyzes metrics, feedback, and risk signals to generate a detailed launch decision, a prioritized action plan, and communication strategy.

The multi-agent system includes:
- **Product Manager Agent**: Defines success criteria, validates launch health, and assesses business impact.
- **Data Analyst Agent**: Reviews metric trends, flags anomalies, and identifies improving/degrading indicators.
- **Marketing/Comms Agent**: Extracts sentiment breakdown and repeated feedback themes.
- **Risk/Critic Agent**: Challenges launch assumptions and surfaces hidden risks.
- **Coordinator/Orchestrator**: Manages workflow, computes the final recommendation, and structures outputs.

## Setup Instructions

1. Clone or download the project.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure Python 3.7+ is installed.

## How to Run

Run the main script:
```bash
python main.py
```

This will:
- Load mock data from the `data/` directory.
- Execute the agent workflow.
- Output the decision to the console.
- Save the structured JSON output to `outputs/final_decision.json`.
- Log execution details to `logs/run_trace.log`.

## Decision Logic

The orchestrator combines structured outputs from all agents and decides based on:
- specific metric trends (crash rate, API latency, DAU, retention, payment success)
- feedback themes and sentiment distribution
- risk severity and mitigation needs

The decision is selected as:
- **Roll Back** when severe stability or payment risks are present with negative sentiment,
- **Pause** when launch signals are mixed and the system requires stabilization,
- **Proceed** when positive adoption gains outweigh manageable risks.

## Tools Used

- `tools/metrics_tools.py`
  - analyzes launch trend direction, percent changes, and anomalies
  - compares pre-launch and post-launch averages
- `tools/feedback_tools.py`
  - summarizes sentiment counts
  - extracts repeated issue themes from user feedback

## Traceability

Logs are recorded to `logs/run_trace.log` and include:
- agent start and completion markers
- tool execution summaries
- returned agent payloads
- final decision details and confidence scoring

This makes it easy to trace why the system chose a decision and how each agent contributed.

## Sample Output

Example structure saved in `outputs/final_decision.json`:
```json
{
  "decision": "Pause",
  "rationale": "Crash rate increased by 200.0% to 0.060 and API latency degraded by 30.0% to 190ms. Repeated user complaints about crash issues, payment failures, performance issues.",
  "risk_register": [
    {
      "risk": "Crash rate increase affecting user experience and retention.",
      "mitigation": "Engineering should analyze crash logs, patch top failure paths, and deploy a hotfix within 24 hours.",
      "owner": "Engineering"
    }
  ],
  "action_plan_24_48h": [
    {
      "action": "Engineering triage crash logs, reproduce top failure paths, and deploy a patch within 24 hours.",
      "owner": "Engineering"
    }
  ],
  "communication_plan": {
    "internal": [
      "Share a concise launch summary with Engineering, Product, Data, Support, and executive stakeholders."
    ],
    "external": [
      "Inform users that the rollout is temporarily paused while we fix payment and performance issues."
    ]
  },
  "confidence_score": 0.52,
  "what_would_increase_confidence": "Verify crash reproduction paths, add API latency sampling for peak hours, and collect additional post-launch feedback from impacted users."
}
```

## Output Location

- **Console Output**: Displays the final decision JSON.
- **JSON Output File**: `outputs/final_decision.json` - Contains the structured decision with rationale, risks, action plan, communication plan, and confidence.
- **Logs**: `logs/run_trace.log` - Detailed execution trace for audit and review.
