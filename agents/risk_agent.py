from typing import Dict, Any, List

class RiskAgent:
    def analyze(self, pm_analysis, data_analysis, marketing_analysis) -> Dict[str, Any]:
        risk_signals: List[Dict[str, Any]] = []
        degrading_metrics = data_analysis.get('degrading_metrics', [])
        top_issues = [item['issue'] for item in marketing_analysis.get('top_repeated_issues', [])]
        sentiment = marketing_analysis.get('sentiment_distribution', {})

        crash_signal = next((item for item in degrading_metrics if item['metric'] == 'crash_rate'), None)
        if crash_signal and crash_signal['pct_change'] > 50:
            risk_signals.append({
                'risk': 'Crash rate increase affecting user experience and retention.',
                'severity': 'high',
                'recommendation': 'Engineering should analyze crash logs, patch top failure paths, and deploy a hotfix within 24 hours.',
                'owner': 'Engineering'
            })

        latency_signal = next((item for item in degrading_metrics if item['metric'] == 'api_latency'), None)
        if latency_signal and latency_signal['pct_change'] > 10:
            risk_signals.append({
                'risk': 'API latency degradation impacting conversion and session quality.',
                'severity': 'medium',
                'recommendation': 'Engineering should trace slow endpoints and optimize peak-hour API performance.',
                'owner': 'Engineering'
            })

        if any('Payment' in issue or 'payment' in issue.lower() for issue in top_issues):
            risk_signals.append({
                'risk': 'Payment failures may erode trust and reduce revenue from new users.',
                'severity': 'high',
                'recommendation': 'Support and Product should escalate payment issue diagnostics and secure a fix with the payments team.',
                'owner': 'Support'
            })

        if sentiment.get('negative', 0) >= 30:
            risk_signals.append({
                'risk': 'Negative sentiment may slow adoption if not addressed quickly.',
                'severity': 'medium',
                'recommendation': 'Marketing should coordinate messaging and surface key complaints to the product team.',
                'owner': 'Marketing'
            })

        challenge_assumptions = [
            'Assuming adoption will continue despite the current crash and payment issues.',
            'Assuming current performance problems are isolated and not systemic.'
        ]
        hidden_risks = [
            'A sustained crash rate spike could increase churn among new users.',
            'Payment failures may cause higher drop-off in the checkout funnel than metrics alone reveal.'
        ]

        return {
            'risk_signals': risk_signals,
            'challenge_assumptions': challenge_assumptions,
            'hidden_risks': hidden_risks
        }
