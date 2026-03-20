import logging
import json
from datetime import datetime
import requests
import subprocess

logger = logging.getLogger(__name__)

class IncidentManager:
    def __init__(self):
        self.incidents = []
        self.resolution_protocols = {
            'high_cpu': self._handle_high_cpu,
            'memory_leak': self._handle_memory_leak,
            'disk_full': self._handle_disk_full,
            'service_down': self._handle_service_down,
            'security_breach': self._handle_security_breach
        }
    
    def detect_and_respond(self, logs, metrics):
        """Detect incidents and execute response protocols"""
        incidents_detected = []
        
        # Analyze logs for anomalies
        for log in logs[-100:]:  # Last 100 log entries
            if 'ERROR' in log or 'Exception' in log:
                incident = self._classify_incident(log, metrics)
                if incident:
                    incidents_detected.append(incident)
        
        # Respond to each incident
        responses = []
        for incident in incidents_detected:
            response = self._execute_protocol(incident)
            responses.append(response)
        
        return {
            'incidents_detected': incidents_detected,
            'responses': responses,
            'timestamp': datetime.now().isoformat()
        }
    
    def _classify_incident(self, log, metrics):
        """Classify the type of incident"""
        log_lower = log.lower()
        
        if 'cpu' in log_lower and metrics.get('cpu', 0) > 90:
            return {'type': 'high_cpu', 'severity': 'high', 'details': log}
        elif 'memory' in log_lower and 'outofmemory' in log_lower:
            return {'type': 'memory_leak', 'severity': 'critical', 'details': log}
        elif 'disk' in log_lower or 'space' in log_lower:
            return {'type': 'disk_full', 'severity': 'medium', 'details': log}
        elif 'connection' in log_lower or 'timeout' in log_lower:
            return {'type': 'service_down', 'severity': 'critical', 'details': log}
        elif 'security' in log_lower or 'unauthorized' in log_lower:
            return {'type': 'security_breach', 'severity': 'critical', 'details': log}
        
        return None
    
    def _execute_protocol(self, incident):
        """Execute resolution protocol based on incident type"""
        protocol = self.resolution_protocols.get(incident['type'])
        if protocol:
            return protocol(incident)
        return {'status': 'unknown_incident', 'incident': incident}
    
    def _handle_high_cpu(self, incident):
        """Handle high CPU incident"""
        try:
            # Identify high CPU processes
            result = subprocess.run(['ps', 'aux', '--sort=-%cpu'], 
                                  capture_output=True, text=True)
            
            # Kill top CPU consumer if needed
            lines = result.stdout.strip().split('\n')[1:3]
            for line in lines:
                parts = line.split()
                if len(parts) > 10 and float(parts[2]) > 50:
                    pid = parts[1]
                    subprocess.run(['kill', '-9', pid])
                    return {
                        'action': 'terminated_process',
                        'pid': pid,
                        'incident': incident
                    }
            
            return {'action': 'monitoring_only', 'incident': incident}
        except Exception as e:
            return {'error': str(e), 'incident': incident}
    
    def _handle_memory_leak(self, incident):
        """Handle memory leak incident"""
        try:
            # Restart the service
            subprocess.run(['systemctl', 'restart', 'agentic-ai-service'])
            return {'action': 'restarted_service', 'incident': incident}
        except Exception as e:
            return {'error': str(e), 'incident': incident}
    
    def _handle_disk_full(self, incident):
        """Handle disk full incident"""
        try:
            # Clean up old logs
            subprocess.run(['find', '/var/log', '-name', '*.log', '-mtime', '+7', '-delete'])
            return {'action': 'cleaned_old_logs', 'incident': incident}
        except Exception as e:
            return {'error': str(e), 'incident': incident}
    
    def _handle_service_down(self, incident):
        """Handle service down incident"""
        try:
            # Restart service and check
            subprocess.run(['systemctl', 'restart', 'agentic-ai-service'])
            time.sleep(5)
            status = subprocess.run(['systemctl', 'is-active', 'agentic-ai-service'],
                                   capture_output=True, text=True)
            
            if status.stdout.strip() == 'active':
                return {'action': 'service_restored', 'incident': incident}
            else:
                return {'action': 'escalated_to_human', 'incident': incident}
        except Exception as e:
            return {'error': str(e), 'incident': incident}
    
    def _handle_security_breach(self, incident):
        """Handle security breach incident"""
        try:
            # Block suspicious IP
            ip = self._extract_ip(incident['details'])
            if ip:
                subprocess.run(['iptables', '-A', 'INPUT', '-s', ip, '-j', 'DROP'])
                
            # Alert security team
            self._send_alert(incident)
            
            return {'action': 'blocked_ip_and_alerted', 'ip': ip, 'incident': incident}
        except Exception as e:
            return {'error': str(e), 'incident': incident}
    
    def _extract_ip(self, text):
        """Extract IP address from text"""
        import re
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        match = re.search(ip_pattern, text)
        return match.group(0) if match else None
    
    def _send_alert(self, incident):
        """Send alert to security team"""
        # Implement alerting (email, Slack, PagerDuty)
        logger.critical(f"SECURITY ALERT: {json.dumps(incident)}")
