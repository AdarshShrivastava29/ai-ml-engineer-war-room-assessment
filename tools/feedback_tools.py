import logging
from typing import Dict, List
from collections import Counter

logger = logging.getLogger(__name__)

def summarize_feedback_sentiment(feedback_data: List[Dict]) -> Dict[str, int]:
    sentiments = [item.get('sentiment') for item in feedback_data]
    counts = Counter(sentiments)
    logger.info('Tool summarize_feedback_sentiment: %s', dict(counts))
    return dict(counts)


def extract_common_issues(feedback_data: List[Dict]) -> Counter:
    issue_tags = []
    for item in feedback_data:
        text = item.get('feedback', '').lower()
        if 'crash' in text:
            issue_tags.append('Crash issues')
        elif 'slow' in text or 'latency' in text or 'degraded' in text:
            issue_tags.append('Performance issues')
        elif 'payment' in text or 'checkout' in text:
            issue_tags.append('Payment failures')
        elif 'support' in text:
            issue_tags.append('Support escalation')
        elif 'signup' in text:
            issue_tags.append('Signup friction')
        else:
            issue_tags.append('General dissatisfaction')
    counts = Counter(issue_tags)
    logger.info('Tool extract_common_issues: %s', dict(counts))
    return counts
