import logging
import hashlib
import re
from datetime import datetime
import subprocess

logger = logging.getLogger(__name__)

class SecurityMonitor:
    def __init__(self):
        self.known_threats = self._load_threat_database()
        self.blocked_ips = set()
        self.suspicious_patterns = [
            r'(\bSELECT.*FROM.*\b)',
            r'(\bUNION.*SELECT\b)',
            r'(\bDROP\s+TABLE\b)',
            r'(\bDELETE\s+FROM\b)',
            r'(\.\./\.\./)',  # Directory traversal
            r'(\bwget\s+http)',  # Remote file inclusion
            r'(\bcurl\s+http)',
            r'(\beval\s*\(.*\))'  # Code injection
        ]
    
    def scan(self, data):
        """Scan for security threats"""
        threats = []
        
        # Check for SQL injection
        if self._check_sql_injection(data):
            threats.append(self._create_threat('SQL_INJECTION', 'high', data))
        
        # Check for XSS
        if self._check_xss(data):
            threats.append(self._create_threat('XSS', 'medium', data))
        
        # Check for suspicious IPs
        if 'ip' in data:
            if self._check_suspicious_ip(data['ip']):
                threats.append(self._create_threat('SUSPICIOUS_IP', 'high', data))
        
        # File integrity check
        if 'file_hash' in data:
            if self._check_file_integrity(data['file_hash']):
                threats.append(self._create_threat('FILE_TAMPERING', 'critical', data))
        
        # Auto-respond to threats
        for threat in threats:
            self._auto_respond(threat)
        
        return {
            'threats_detected': threats,
            'count': len(threats),
            'timestamp': datetime.now().isoformat()
        }
    
    def _check_sql_injection(self, data):
        """Check for SQL injection patterns"""
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str):
                    for pattern in self.suspicious_patterns[:3]:
                        if re.search(pattern, value, re.IGNORECASE):
                            return True
        return False
    
    def _check_xss(self, data):
        """Check for XSS patterns"""
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str):
                    if re.search(r'<script>.*</script>', value, re.IGNORECASE):
                        return True
                    if re.search(r'javascript:', value, re.IGNORECASE):
                        return True
        return False
    
    def _check_suspicious_ip(self, ip):
        """Check if IP is in threat database"""
        return ip in self.known_threats or ip in self.blocked_ips
    
    def _check_file_integrity(self, file_hash):
        """Check if file hash matches known good hash"""
        # Implement file integrity monitoring
        return False
    
    def _auto_respond(self, threat):
        """Automated response to security threats"""
        if threat['severity'] == 'critical':
            # Block IP immediately
            if 'ip' in threat.get('data', {}):
                ip = threat['data']['ip']
                self._block_ip(ip)
        
        elif threat['severity'] == 'high':
            # Rate limit the source
            if 'ip' in threat.get('data', {}):
                self._rate_limit_ip(threat['data']['ip'])
        
        # Log threat
        logger.warning(f"Security threat detected: {threat}")
        
        # Send alert
        self._send_security_alert(threat)
    
    def _block_ip(self, ip):
        """Block IP using iptables"""
        try:
            subprocess.run(['iptables', '-A', 'INPUT', '-s', ip, '-j', 'DROP'])
            self.blocked_ips.add(ip)
            logger.info(f"Blocked IP: {ip}")
        except Exception as e:
            logger.error(f"Failed to block IP {ip}: {str(e)}")
    
    def _rate_limit_ip(self, ip):
        """Rate limit IP using iptables"""
        try:
            subprocess.run([
                'iptables', '-A', 'INPUT', '-s', ip,
                '-m', 'limit', '--limit', '10/minute',
                '-j', 'ACCEPT'
            ])
            logger.info(f"Rate limited IP: {ip}")
        except Exception as e:
            logger.error(f"Failed to rate limit IP {ip}: {str(e)}")
    
    def _send_security_alert(self, threat):
        """Send security alert"""
        # Implement alerting (email, Slack, etc.)
        pass
    
    def _load_threat_database(self):
        """Load known threats database"""
        # Implement threat database loading
        return set()
    
    def _create_threat(self, threat_type, severity, data):
        """Create threat record"""
        return {
            'type': threat_type,
            'severity': severity,
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
