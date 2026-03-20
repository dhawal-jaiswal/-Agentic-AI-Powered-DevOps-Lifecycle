from flask import Flask, request, jsonify
import psutil
import logging
import random
import time
from datetime import datetime
import json
import os

# Import AI Agents
from src.ai_core.predictive_analytics import PredictiveAnalytics
from src.ai_core.incident_management import IncidentManager
from src.ai_core.anomaly_detection import AnomalyDetector
from src.ai_core.code_review import CodeReviewer
from src.ai_core.security_monitor import SecurityMonitor
from src.ai_core.user_support import UserSupport

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize AI Agents
predictive_analytics = PredictiveAnalytics()
incident_manager = IncidentManager()
anomaly_detector = AnomalyDetector()
code_reviewer = CodeReviewer()
security_monitor = SecurityMonitor()
user_support = UserSupport()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'agentic-ai-devops'
    })

@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Get system metrics"""
    metrics = {
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'network_connections': len(psutil.net_connections()),
        'timestamp': datetime.now().isoformat()
    }
    return jsonify(metrics)

@app.route('/predict/resource', methods=['POST'])
def predict_resource():
    """Predict resource utilization"""
    data = request.json
    prediction = predictive_analytics.predict_resource_usage(data)
    return jsonify(prediction)

@app.route('/analyze/anomaly', methods=['POST'])
def detect_anomaly():
    """Detect anomalies in metrics"""
    data = request.json
    anomalies = anomaly_detector.detect(data)
    return jsonify(anomalies)

@app.route('/security/scan', methods=['POST'])
def security_scan():
    """Perform security scan"""
    data = request.json
    threats = security_monitor.scan(data)
    return jsonify(threats)

@app.route('/support/chat', methods=['POST'])
def support_chat():
    """Handle user support queries"""
    query = request.json.get('query', '')
    response = user_support.handle_query(query)
    return jsonify({'response': response})

@app.route('/stress/cpu', methods=['POST'])
def stress_cpu():
    """CPU stress test endpoint"""
    duration = request.json.get('duration', 10)
    intensity = request.json.get('intensity', 50)
    
    result = predictive_analytics.run_cpu_stress(duration, intensity)
    return jsonify(result)

@app.route('/stress/memory', methods=['POST'])
def stress_memory():
    """Memory stress test endpoint"""
    size_mb = request.json.get('size_mb', 100)
    result = predictive_analytics.run_memory_stress(size_mb)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
