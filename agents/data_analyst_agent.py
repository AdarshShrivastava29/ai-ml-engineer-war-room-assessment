from typing import Dict, Any, List
import pandas as pd
from tools.metrics_tools import analyze_metric_trends, detect_anomalies, compare_pre_post_launch

class DataAnalystAgent:
    def analyze(self, metrics_df: pd.DataFrame) -> Dict[str, Any]:
        trends = analyze_metric_trends(metrics_df)
        anomalies = detect_anomalies(metrics_df)
        comparison = compare_pre_post_launch(metrics_df)

        improving_metrics, degrading_metrics = self.classify_trends(trends)
        trend_summary = self.build_trend_summary(improving_metrics, degrading_metrics)
        analysis = {
            'trends': trends,
            'improving_metrics': improving_metrics,
            'degrading_metrics': degrading_metrics,
            'anomalies': anomalies,
            'pre_post_comparison': comparison,
            'trend_summary': trend_summary,
            'positive_trend_count': len(improving_metrics),
            'negative_trend_count': len(degrading_metrics)
        }
        return analysis

    def classify_trends(self, trends):
        metric_directions = {
            'signup_conversion': 'higher_better',
            'dau_wau': 'higher_better',
            'retention_d1': 'higher_better',
            'retention_d7': 'higher_better',
            'crash_rate': 'lower_better',
            'api_latency': 'lower_better',
            'support_tickets': 'lower_better',
            'feature_adoption': 'higher_better',
            'payment_success': 'higher_better'
        }
        improving_metrics = []
        degrading_metrics = []

        for metric, details in trends.items():
            direction = metric_directions.get(metric, 'higher_better')
            change = details['pct_change']
            first_value = details['first_value']
            last_value = details['last_value']
            if direction == 'higher_better':
                if change >= 0:
                    improving_metrics.append({
                        'metric': metric,
                        'pct_change': round(change, 2),
                        'first_value': round(first_value, 4),
                        'last_value': round(last_value, 4),
                        'reason': f"{metric} improved from {first_value:.4f} to {last_value:.4f}, up {change:.2f}%"
                    })
                else:
                    degrading_metrics.append({
                        'metric': metric,
                        'pct_change': round(change, 2),
                        'first_value': round(first_value, 4),
                        'last_value': round(last_value, 4),
                        'reason': f"{metric} declined from {first_value:.4f} to {last_value:.4f}, down {abs(change):.2f}%"
                    })
            else:
                if change <= 0:
                    improving_metrics.append({
                        'metric': metric,
                        'pct_change': round(change, 2),
                        'first_value': round(first_value, 4),
                        'last_value': round(last_value, 4),
                        'reason': f"{metric} improved from {first_value:.4f} to {last_value:.4f}, down {abs(change):.2f}%"
                    })
                else:
                    degrading_metrics.append({
                        'metric': metric,
                        'pct_change': round(change, 2),
                        'first_value': round(first_value, 4),
                        'last_value': round(last_value, 4),
                        'reason': f"{metric} degraded from {first_value:.4f} to {last_value:.4f}, up {change:.2f}%"
                    })

        return improving_metrics, degrading_metrics

    def build_trend_summary(self, improving, degrading):
        if not improving and not degrading:
            return "No clear metric trends detected."
        summary_parts = []
        if improving:
            summary_parts.append(f"Improving metrics: {', '.join([item['metric'] for item in improving])}")
        if degrading:
            summary_parts.append(f"Degrading metrics: {', '.join([item['metric'] for item in degrading])}")
        return '. '.join(summary_parts) + '.'
