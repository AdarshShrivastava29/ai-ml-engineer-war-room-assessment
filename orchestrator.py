import pandas as pd
import json
import logging
from typing import Dict, Any, List
from agents.pm_agent import PMAgent
from agents.data_analyst_agent import DataAnalystAgent
from agents.marketing_agent import MarketingAgent
from agents.risk_agent import RiskAgent

class Orchestrator:
    def __init__(self):
        self.pm_agent = PMAgent()
        self.data_agent = DataAnalystAgent()
        self.marketing_agent = MarketingAgent()
        self.risk_agent = RiskAgent()
        self.logger = logging.getLogger(__name__)

    def run_workflow(self) -> Dict[str, Any]:
        self.logger.info("Starting workflow")
        metrics_df = self.load_metrics('data/metrics.csv')
        feedback_data = self.load_json('data/feedback.json')
        release_notes = self.load_release_notes('data/release_notes.txt')
        self.logger.info("Data loaded: metrics rows=%d, feedback items=%d", len(metrics_df), len(feedback_data))

        self.logger.info("Starting PM Agent")
        pm_analysis = self.pm_agent.analyze(metrics_df, self.summarize_feedback(feedback_data), release_notes)
        self.logger.info("PM Agent analysis complete")
        self.logger.info("PM Agent output: %s", json.dumps(pm_analysis, indent=2))

        self.logger.info("Starting Data Analyst Agent")
        data_analysis = self.data_agent.analyze(metrics_df)
        self.logger.info("Data Analyst Agent analysis complete")
        self.logger.info("Data Analyst output: %s", json.dumps(data_analysis, indent=2))

        self.logger.info("Starting Marketing Agent")
        marketing_analysis = self.marketing_agent.analyze(feedback_data)
        self.logger.info("Marketing Agent analysis complete")
        self.logger.info("Marketing Agent output: %s", json.dumps(marketing_analysis, indent=2))

        self.logger.info("Starting Risk Agent")
        risk_analysis = self.risk_agent.analyze(pm_analysis, data_analysis, marketing_analysis)
        self.logger.info("Risk Agent analysis complete")
        self.logger.info("Risk Agent output: %s", json.dumps(risk_analysis, indent=2))

        decision = self.make_decision(pm_analysis, data_analysis, marketing_analysis, risk_analysis)
        self.logger.info("Final decision made: %s", decision['decision'])
        self.logger.info("Final decision payload: %s", json.dumps(decision, indent=2))
        return decision

    def load_metrics(self, path: str):
        return pd.read_csv(path)

    def load_json(self, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def load_release_notes(self, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()

    def summarize_feedback(self, feedback_data):
        from tools.feedback_tools import summarize_feedback_sentiment
        return summarize_feedback_sentiment(feedback_data)

    def make_decision(self, pm, data, marketing, risk) -> Dict[str, Any]:
        improving = data.get('improving_metrics', [])
        degrading = data.get('degrading_metrics', [])
        negative_sentiment = marketing.get('sentiment_distribution', {}).get('negative', 0)
        risk_signals = risk.get('risk_signals', [])

        roll_back_triggers = any(signal['severity'] == 'high' for signal in risk_signals)
        pause_triggers = len(degrading) >= len(improving) or negative_sentiment >= 30

        if roll_back_triggers and negative_sentiment >= 30:
            decision = "Roll Back"
        elif pause_triggers:
            decision = "Pause"
        else:
            decision = "Proceed"

        confidence_score, _ = self.calculate_confidence(improving, degrading, marketing, risk_signals)
        rationale = self.compose_rationale(improving, degrading, marketing, risk_signals)
        risk_register = self.build_risk_register(risk_signals)
        action_plan = self.build_action_plan(decision, improving, degrading, marketing)
        communication_plan = self.build_communication_plan(decision, marketing)
        what_would_increase_confidence = self.build_confidence_improvement(confidence_score)

        return {
            "decision": decision,
            "rationale": rationale,
            "risk_register": risk_register,
            "action_plan_24_48h": action_plan,
            "communication_plan": communication_plan,
            "confidence_score": round(confidence_score, 2),
            "what_would_increase_confidence": what_would_increase_confidence
        }

    def compose_rationale(self, improving, degrading, marketing, risk):
        elements: List[str] = []
        crash_info = next((item for item in degrading if item['metric'] == 'crash_rate'), None)
        latency_info = next((item for item in degrading if item['metric'] == 'api_latency'), None)
        payment_info = next((item for item in degrading if item['metric'] == 'payment_success'), None)
        growth_metrics = [item for item in improving if item['metric'] in {'signup_conversion', 'dau_wau', 'feature_adoption'}]

        if crash_info:
            elements.append(f"Crash rate increased by {abs(crash_info['pct_change'])}% to {crash_info['last_value']:.3f}")
        if latency_info:
            elements.append(f"API latency degraded by {abs(latency_info['pct_change'])}% to {latency_info['last_value']:.0f}ms")
        if payment_info:
            elements.append(f"Payment success fell by {abs(payment_info['pct_change'])}% to {payment_info['last_value']:.2f}")
        if growth_metrics:
            growth_text = ', '.join([f"{item['metric']} improved by {item['pct_change']}%" for item in growth_metrics])
            elements.append(f"Strong growth in {growth_text}")

        repeated_issues = [issue['issue'] for issue in marketing.get('top_repeated_issues', [])[:3]]
        if repeated_issues:
            elements.append(f"Repeated user complaints about {', '.join(repeated_issues)}")

        if not elements:
            return "The current dataset shows a mix of stability and adoption signals that require closer review."

        return '. '.join(elements) + '.'

    def calculate_confidence(self, improving, degrading, marketing, risk_signals):
        positive_count = len(improving)
        negative_count = len(degrading)
        sentiment = marketing.get('sentiment_distribution', {})
        pos_frac = sentiment.get('positive', 0) / 100
        neg_frac = sentiment.get('negative', 0) / 100
        risk_penalty = sum(0.18 if signal['severity'] == 'high' else 0.1 for signal in risk_signals)
        score = 0.5 + 0.05 * positive_count - 0.06 * negative_count + 0.22 * pos_frac - 0.2 * neg_frac - risk_penalty
        score = max(0.25, min(0.95, score))
        return score, {
            'positive_metrics': positive_count,
            'negative_metrics': negative_count,
            'positive_sentiment_pct': sentiment.get('positive', 0),
            'negative_sentiment_pct': sentiment.get('negative', 0),
            'risk_penalty': risk_penalty
        }

    def build_confidence_improvement(self, score: float) -> str:
        if score < 0.5:
            return "Add error-trace telemetry, segment churn risk by cohort, and collect targeted user feedback on payment and performance issues."
        if score < 0.7:
            return "Verify crash reproduction paths, add API latency sampling for peak hours, and collect additional post-launch feedback from impacted users."
        return "Confirm stability improvements in the next 24 hours and validate recovery with updated retention and support metrics."

    def build_risk_register(self, risk_signals):
        register: List[Dict[str, str]] = []
        for signal in risk_signals[:4]:
            register.append({
                'risk': signal['risk'],
                'mitigation': signal['recommendation'],
                'owner': signal['owner']
            })
        if not register:
            register.append({
                'risk': 'No immediate risk identified',
                'mitigation': 'Continue monitoring launch telemetry and feedback.',
                'owner': 'Operations'
            })
        return register

    def build_action_plan(self, decision, improving, degrading, marketing):
        plan: List[Dict[str, str]] = []
        if decision == 'Roll Back':
            plan.append({
                'action': 'Engineering coordinate rollback to the previous stable release and validate system health before restarting the rollout.',
                'owner': 'Engineering'
            })
            plan.append({
                'action': 'Data team validate post-rollback metrics and confirm crash rate and latency regressions are resolved.',
                'owner': 'Data'
            })
            plan.append({
                'action': 'Product team prepare internal stakeholder briefing and revise launch gates based on current risks.',
                'owner': 'Product'
            })
        else:
            if any(item['metric'] == 'crash_rate' for item in degrading):
                plan.append({
                    'action': 'Engineering triage crash logs, reproduce top failure paths, and deploy a patch within 24 hours.',
                    'owner': 'Engineering'
                })
            if any(item['metric'] == 'payment_success' for item in degrading):
                plan.append({
                    'action': 'Support and Product validate payment funnel issues, escalate to payments engineering, and prioritize fixes for failed checkout flows.',
                    'owner': 'Support'
                })
            plan.append({
                'action': 'Data team run a retention cohort analysis to confirm whether the recent engagement gains are sustainable.',
                'owner': 'Data'
            })
            plan.append({
                'action': 'Product team align on a revised launch roadmap and prioritized bug fixes for customer-facing stability issues.',
                'owner': 'Product'
            })
            if decision == 'Pause':
                plan.append({
                    'action': 'Engineering pause the next rollout wave and stabilize the current release while tracking regression metrics.',
                    'owner': 'Engineering'
                })
            else:
                plan.append({
                    'action': 'Now that signals are adequate, confirm expansion criteria and update stakeholders on the safe rollout plan.',
                    'owner': 'Product'
                })
        return plan

    def build_communication_plan(self, decision, marketing):
        internal: List[str] = []
        external: List[str] = []
        internal.append('Share a concise launch summary with Engineering, Product, Data, Support, and executive stakeholders.')
        internal.append('Highlight top risks, current telemetry, and the 24–48 hour stabilization plan in the war room briefing.')

        if decision == 'Roll Back':
            external.append('Notify affected users of a temporary rollback with a clear message that we are restoring stability.')
            external.append('Communicate the action plan to customer support and social teams so they can explain the rollback context directly.')
        elif decision == 'Pause':
            external.append('Inform users that the rollout is temporarily paused while we fix payment and performance issues.')
            external.append('Use in-app and email messaging to reassure users that we are prioritizing reliability.')
        else:
            external.append('Confirm continued rollout with customers and highlight any incremental improvements in availability and speed.')
            external.append('Share a short status update with stakeholders that the launch remains on track while monitoring critical metrics.')

        return {
            'internal': internal,
            'external': external
        }
