from typing import Dict, Any, List
from collections import Counter
from tools.feedback_tools import summarize_feedback_sentiment, extract_common_issues

class MarketingAgent:
    def analyze(self, feedback_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        sentiment_summary = summarize_feedback_sentiment(feedback_data)
        issue_counts = extract_common_issues(feedback_data)
        total_feedback = sum(sentiment_summary.values()) or 1
        sentiment_distribution = {
            'positive': round(sentiment_summary.get('positive', 0) / total_feedback * 100),
            'neutral': round(sentiment_summary.get('neutral', 0) / total_feedback * 100),
            'negative': round(sentiment_summary.get('negative', 0) / total_feedback * 100)
        }
        top_issues = [{'issue': issue, 'count': count} for issue, count in issue_counts.most_common()]

        analysis = {
            'sentiment_summary': sentiment_summary,
            'sentiment_distribution': sentiment_distribution,
            'top_repeated_issues': top_issues,
            'overall_sentiment': self.overall_sentiment(sentiment_distribution)
        }
        return analysis

    def overall_sentiment(self, distribution: Dict[str, int]) -> str:
        positive = distribution.get('positive', 0)
        negative = distribution.get('negative', 0)
        if positive > negative + 20:
            return 'Mostly positive'
        if negative > positive + 10:
            return 'Mostly negative'
        return 'Mixed'
