import numpy as np
from scipy import stats
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self, threshold=3):
        self.threshold = threshold
        self.baseline = {}
        self.anomaly_history = []
    
    def detect(self, metrics_data):
        """Detect anomalies in metrics"""
        anomalies = []
        
        # Check each metric type
        for metric_name, value in metrics_data.items():
            if metric_name in self.baseline:
                if self._is_anomaly(metric_name, value):
                    anomaly = self._create_anomaly_record(metric_name, value)
                    anomalies.append(anomaly)
                    self._respond_to_anomaly(anomaly)
            else:
                # Initialize baseline for new metric
                self.baseline[metric_name] = {
                    'values': [value],
                    'mean': value,
                    'std': 0
                }
        
        return {
            'anomalies_detected': anomalies,
            'count': len(anomalies),
            'timestamp': datetime.now().isoformat()
        }
    
    def _is_anomaly(self, metric_name, value):
        """Check if value is anomalous using Z-score"""
        baseline = self.baseline[metric_name]
        
        # Update rolling baseline
        baseline['values'].append(value)
        if len(baseline['values']) > 100:
            baseline['values'].pop(0)
        
        # Calculate Z-score
        mean = np.mean(baseline['values'])
        std = np.std(baseline['values'])
        
        if std > 0:
            z_score = abs(value - mean) / std
            return z_score > self.threshold
        
        return False
    
    def _create_anomaly_record(self, metric_name, value):
        """Create anomaly record"""
        baseline = self.baseline[metric_name]
        mean = np.mean(baseline['values'])
        std = np.std(baseline['values'])
        
        return {
            'metric': metric_name,
            'value': value,
            'expected_mean': float(mean),
            'expected_std': float(std),
            'severity': 'high' if abs(value - mean) > 5 * std else 'medium',
            'timestamp': datetime.now().isoformat()
        }
    
    def _respond_to_anomaly(self, anomaly):
        """Automated response to anomalies"""
        logger.warning(f"Anomaly detected: {anomaly}")
        
        # Store for later analysis
        self.anomaly_history.append(anomaly)
        
        # Trigger specific responses based on metric
        if anomaly['metric'] == 'cpu_percent' and anomaly['value'] > 90:
            self._trigger_cpu_mitigation()
        elif anomaly['metric'] == 'memory_percent' and anomaly['value'] > 95:
            self._trigger_memory_mitigation()
    
    def _trigger_cpu_mitigation(self):
        """Mitigate CPU anomalies"""
        logger.info("Triggering CPU mitigation...")
        # Implement CPU mitigation strategies
    
    def _trigger_memory_mitigation(self):
        """Mitigate memory anomalies"""
        logger.info("Triggering memory mitigation...")
        # Implement memory mitigation strategies
