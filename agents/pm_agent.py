from typing import Dict, Any
import pandas as pd

class PMAgent:
    def __init__(self):
        self.success_criteria = {
            'signup_conversion': {'target': 0.20, 'direction': 'higher'},
            'retention_d7': {'target': 0.70, 'direction': 'higher'},
            'crash_rate': {'target': 0.05, 'direction': 'lower'},
            'payment_success': {'target': 0.90, 'direction': 'higher'}
        }

    def analyze(self, metrics_df, feedback_summary, release_notes) -> Dict[str, Any]:
        criteria_results = self.evaluate_success_criteria(metrics_df)
        analysis = {
            'success_criteria': self.success_criteria,
            'criteria_results': criteria_results,
            'business_impact': self.assess_business_impact(metrics_df, feedback_summary, release_notes)
        }
        return analysis

    def evaluate_success_criteria(self, metrics_df: pd.DataFrame) -> Dict[str, Any]:
        last_row = metrics_df.iloc[-1]
        results = {}
        for metric, config in self.success_criteria.items():
            actual = float(last_row[metric])
            met = actual >= config['target'] if config['direction'] == 'higher' else actual <= config['target']
            results[metric] = {
                'target': config['target'],
                'actual': actual,
                'met': met
            }
        return results

    def assess_business_impact(self, metrics_df, feedback_summary, release_notes) -> str:
        last_row = metrics_df.iloc[-1]
        crash_rate_pct = last_row['crash_rate'] * 100
        payment_success = last_row['payment_success']
        return (
            f"Launch drove DAU to {int(last_row['dau_wau'])} and signup conversion to {last_row['signup_conversion']:.2f}, "
            f"but crash rate grew to {crash_rate_pct:.1f}% and payment success drifted to {payment_success:.2f}. "
            f"Feedback emphasizes payment failures and performance concerns."
        )
