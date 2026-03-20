import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import joblib
import psutil
import subprocess
import logging
import time
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class PredictiveAnalytics:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def train_model(self, historical_data):
        """Train the prediction model with historical data"""
        try:
            X = np.array([[d['cpu'], d['memory'], d['disk'], d['network']] 
                         for d in historical_data])
            y = np.array([d['next_cpu'] for d in historical_data])
            
            X_scaled = self.scaler.fit_transform(X)
            self.model.fit(X_scaled, y)
            self.is_trained = True
            logger.info("Model trained successfully")
        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
    
    def predict_resource_usage(self, current_metrics):
        """Predict future resource usage"""
        try:
            features = np.array([[
                current_metrics.get('cpu', 0),
                current_metrics.get('memory', 0),
                current_metrics.get('disk', 0),
                current_metrics.get('network', 0)
            ]])
            
            if self.is_trained:
                features_scaled = self.scaler.transform(features)
                prediction = self.model.predict(features_scaled)[0]
            else:
                # Fallback to simple moving average
                prediction = self._simple_prediction(current_metrics)
            
            # Auto-scaling recommendation
            recommendation = self._generate_scaling_recommendation(prediction)
            
            return {
                'predicted_cpu': float(prediction),
                'confidence': 0.85 if self.is_trained else 0.60,
                'scaling_recommendation': recommendation,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return {'error': str(e)}
    
    def _simple_prediction(self, metrics):
        """Simple moving average prediction"""
        return (metrics.get('cpu', 0) * 1.1)  # 10% increase prediction
    
    def _generate_scaling_recommendation(self, predicted_cpu):
        """Generate auto-scaling recommendations"""
        if predicted_cpu > 80:
            return {'action': 'SCALE_UP', 'instances': 2, 'reason': 'High CPU predicted'}
        elif predicted_cpu < 20:
            return {'action': 'SCALE_DOWN', 'instances': 1, 'reason': 'Low CPU predicted'}
        else:
            return {'action': 'MAINTAIN', 'reason': 'Optimal utilization'}
    
    def run_cpu_stress(self, duration=10, intensity=50):
        """Run CPU stress test"""
        try:
            logger.info(f"Starting CPU stress test: {duration}s at {intensity}% intensity")
            
            # Start CPU stress
            process = subprocess.Popen([
                'stress-ng', '--cpu', '4',
                '--cpu-load', str(intensity),
                '--timeout', f'{duration}s'
            ])
            
            # Monitor during stress
            metrics = []
            start_time = time.time()
            while time.time() - start_time < duration:
                metrics.append({
                    'cpu': psutil.cpu_percent(interval=1),
                    'memory': psutil.virtual_memory().percent
                })
                time.sleep(1)
            
            process.wait()
            
            return {
                'status': 'completed',
                'duration': duration,
                'peak_cpu': max(m['cpu'] for m in metrics),
                'avg_cpu': sum(m['cpu'] for m in metrics) / len(metrics),
                'metrics': metrics
            }
        except Exception as e:
            logger.error(f"CPU stress test failed: {str(e)}")
            return {'error': str(e)}
    
    def run_memory_stress(self, size_mb=100):
        """Run memory stress test"""
        try:
            logger.info(f"Starting memory stress test: {size_mb}MB")
            
            # Allocate memory
            data = bytearray(size_mb * 1024 * 1024)
            
            # Monitor memory usage
            memory_info = psutil.virtual_memory()
            
            # Simulate memory operations
            for i in range(0, len(data), 4096):
                data[i] = i % 256
            
            # Clean up
            del data
            
            return {
                'status': 'completed',
                'allocated_mb': size_mb,
                'peak_memory_percent': memory_info.percent,
                'swap_used': psutil.swap_memory().used / (1024 * 1024)  # MB
            }
        except Exception as e:
            logger.error(f"Memory stress test failed: {str(e)}")
            return {'error': str(e)}
