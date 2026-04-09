import pandas as pd
import numpy as np
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

def analyze_metric_trends(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    trends: Dict[str, Dict[str, float]] = {}
    for col in df.columns[1:]:
        values = df[col].astype(float).to_numpy()
        first_value = values[0]
        last_value = values[-1]
        pct_change = ((last_value - first_value) / abs(first_value) * 100) if first_value != 0 else 0.0
        avg_daily_change = float(np.mean(np.diff(values)))
        direction = 'increase' if last_value > first_value else 'decrease' if last_value < first_value else 'flat'
        trends[col] = {
            'direction': direction,
            'avg_daily_change': round(avg_daily_change, 4),
            'pct_change': round(pct_change, 2),
            'first_value': float(first_value),
            'last_value': float(last_value)
        }
    logger.info('Tool analyze_metric_trends completed: %s', {metric: data['direction'] for metric, data in trends.items()})
    return trends


def detect_anomalies(df: pd.DataFrame, threshold: float = 2.0) -> Dict[str, Dict[str, object]]:
    anomalies: Dict[str, Dict[str, object]] = {}
    for col in df.columns[1:]:
        values = df[col].astype(float).to_numpy()
        mean = np.mean(values)
        std = np.std(values)
        if std == 0:
            continue
        z_scores = (values - mean) / std
        anomaly_dates = df.loc[np.abs(z_scores) > threshold, 'date'].tolist()
        if anomaly_dates:
            anomalies[col] = {
                'dates': anomaly_dates,
                'count': len(anomaly_dates)
            }
    logger.info('Tool detect_anomalies completed: %s', {metric: meta['count'] for metric, meta in anomalies.items()})
    return anomalies


def compare_pre_post_launch(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    mid = len(df) // 2
    pre = df.iloc[:mid]
    post = df.iloc[mid:]
    comparison: Dict[str, Dict[str, float]] = {}
    for col in df.columns[1:]:
        pre_mean = float(pre[col].mean())
        post_mean = float(post[col].mean())
        delta_pct = ((post_mean - pre_mean) / abs(pre_mean) * 100) if pre_mean != 0 else 0.0
        comparison[col] = {
            'pre_launch': round(pre_mean, 4),
            'post_launch': round(post_mean, 4),
            'delta_pct': round(delta_pct, 2)
        }
    logger.info('Tool compare_pre_post_launch completed.')
    return comparison
