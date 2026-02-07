from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import requests
import uuid
import os
import threading
import json
from datetime import datetime
import random
import time
from queue import Queue

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
CORS(app)

# Tool information
ADIXXTOOL_VERSION = "v2.1.0"
DEVELOPER = "AdixtPy"

class PayPalChecker:
    def __init__(self, use_proxy=False, proxy_list=None, threads=5):
        self.session = requests.Session()
        self.use_proxy = use_proxy
        self.proxy_list = proxy_list or []
        self.current_proxy = None
        self.threads = threads
        self.queue = Queue()
        self.hits = 0
        self.checked = 0
        self.errors = 0
        self.rate_limits = 0
        
        # Headers for PayPal API
        self.headers = {
            "authorization": "Basic QVY4aGRCQk04MHhsZ0tzRC1PYU9ReGVlSFhKbFpsYUN2WFdnVnB2VXFaTVRkVFh5OXBtZkVYdEUxbENxOg==",
            "content-type": "application/json",
            "paypal-client-metadata-id": str(uuid.uuid4()),
            "user-agent": "PayPal/922 (iPhone; iOS 15.3.1; Scale/3.00)"
        }
    
    def get_proxy(self):
        """Get next proxy from list"""
        if not self.proxy_list:
            return None
        if not hasattr(self, 'proxy_index'):
            self.proxy_index = 0
        proxy = self.proxy_list[self.proxy_index]
        self.proxy_index = (self.proxy_index + 1) % len(self.proxy_list)
        return proxy
    
    def check_email(self, email):
        """Check if email is linked to PayPal"""
        if "@" not in email:
            return {"status": "invalid", "email": email, "message": "Invalid email format"}
        
        payload = {
            "flowId": "Onboarding",
            "emailId": email,
            "firstPartyClientId": "d3aacf450dd6aa992cfba77067560733",
            "deviceInfo": {
                "device_identifier": str(uuid.uuid4()).upper(),
                "device_name": "iPhone",
                "device_type": "iOS"
            },
            "redirectUri": "urn:ietf:wg:oauth:2.0:oob"
        }
        
        proxies = None
        if self.use_proxy and self.proxy_list:
            proxy = self.get_proxy()
            proxies = {
                "http": proxy,
                "https": proxy
            }
            self.current_proxy = proxy
        
        try:
            response = self.session.post(
                "https://api-m.paypal.com/v1/mfsonboardingserv/user/verification/email",
                headers=self.headers,
                json=payload,
                proxies=proxies,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "Success":
                    return {
                        "status": "hit", 
                        "email": email, 
                        "message": "PayPal Account Linked!",
                        "details": data
                    }
                elif "RATE_LIMIT_REACHED" in response.text:
                    return {"status": "rate_limit", "email": email, "message": "Rate limit reached"}
                else:
                    return {"status": "not_linked", "email": email, "message": "Not linked to PayPal"}
            else:
                return {"status": "error", "email": email, "message": f"HTTP {response.status_code}"}
                
        except requests.exceptions.RequestException as e:
            return {"status": "error", "email": email, "message": str(e)}
        except Exception as e:
            return {"status": "error", "email": email, "message": str(e)}

checker = PayPalChecker()

# AI Chatbot responses
CHATBOT_RESPONSES = {
    "hello": "👋 Hello! I'm Adi, your AI assistant for ADI MAIL PayPal Checker. How can I help you?",
    "hi": "👋 Hi there! I'm Adi. Ask me anything about the PayPal checker tool!",
    "help": "Here's what I can help with:\n\n🔍 **Single Check**: Enter one email to verify\n📁 **Bulk Check**: Upload a text file with emails\n⚡ **Proxy Support**: Use proxies to avoid rate limits\n📊 **Real-time Results**: Live updates as checks happen\n💾 **Auto-save**: Hits are saved automatically\n\nType 'features', 'usage', or 'troubleshoot' for more info.",
    "features": "🌟 **Advanced Features**:\n\n• Multi-threading (up to 20 threads)\n• Proxy rotation support\n• Real-time progress tracking\n• Matrix rain animation background\n• Glowing UI effects\n• AI assistant (that's me!)\n• Export results\n• Session management\n• Responsive design",
    "usage": "📖 **How to Use**:\n\n1. **Single Check**: Enter email in the input box\n2. **Bulk Check**: Click 'Choose File' to upload .txt file\n3. **Set Threads**: Adjust thread count (1-20)\n4. **Use Proxies**: Load proxy list if needed\n5. **Start**: Click the check button\n6. **Results**: View hits in real-time",
    "troubleshoot": "🔧 **Troubleshooting**:\n\n• **Rate Limits**: Use proxies or reduce threads\n• **Errors**: Check email format and internet connection\n• **Slow**: Reduce thread count\n• **No Results**: Target emails may not have PayPal\n• **Proxy Issues**: Ensure proxy format is correct (ip:port)",
    "about": "🤖 **About ADI MAIL**:\n\nVersion: v2.1.0\nDeveloper: AdixtPy\nPurpose: PayPal account verification tool\nFeatures: Advanced checking with multi-threading\nWeb Version: Enhanced with glowing UI & AI assistant",
    "thanks": "You're welcome! 😊 Let me know if you need more help.",
    "bye": "Goodbye! 👋 Happy checking with ADI MAIL!",
    "default": "I'm not sure about that. Try asking about:\n• 'help' - Get general help\n• 'features' - See all features\n• 'usage' - How to use the tool\n• 'troubleshoot' - Fix common issues"
}

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html', 
                         version=ADIXXTOOL_VERSION, 
                         developer=DEVELOPER)

@app.route('/check_single', methods=['POST'])
def check_single():
    """Check single email"""
    data = request.json
    email = data.get('email', '').strip()
    
    if not email:
        return jsonify({'error': 'Email is required'}), 400
    
    result = checker.check_email(email)
    
    # Update counters
    checker.checked += 1
    if result['status'] == 'hit':
        checker.hits += 1
        # Save hit to file
        with open('paypal_hits.txt', 'a') as f:
            f.write(f"{email}\n")
    elif result['status'] == 'error':
        checker.errors += 1
    elif result['status'] == 'rate_limit':
        checker.rate_limits += 1
    
    return jsonify({
        'result': result,
        'stats': {
            'checked': checker.checked,
            'hits': checker.hits,
            'errors': checker.errors,
            'rate_limits': checker.rate_limits
        }
    })

@app.route('/check_bulk', methods=['POST'])
def check_bulk():
    """Check multiple emails"""
    data = request.json
    emails = data.get('emails', [])
    threads = data.get('threads', 5)
    
    if not emails:
        return jsonify({'error': 'No emails provided'}), 400
    
    # Set thread count
    checker.threads = min(max(1, threads), 20)
    
    # Start checking in background
    socketio.start_background_task(check_bulk_async, emails)
    
    return jsonify({
        'message': f'Started checking {len(emails)} emails with {checker.threads} threads',
        'total': len(emails)
    })

def check_bulk_async(emails):
    """Async bulk checking with WebSocket updates"""
    for email in emails:
        result = checker.check_email(email)
        
        checker.checked += 1
        if result['status'] == 'hit':
            checker.hits += 1
            # Save hit to file
            with open('paypal_hits.txt', 'a') as f:
                f.write(f"{email}\n")
        elif result['status'] == 'error':
            checker.errors += 1
        elif result['status'] == 'rate_limit':
            checker.rate_limits += 1
        
        # Send update via WebSocket
        socketio.emit('check_update', {
            'result': result,
            'stats': {
                'checked': checker.checked,
                'hits': checker.hits,
                'errors': checker.errors,
                'rate_limits': checker.rate_limits
            },
            'progress': (checker.checked / len(emails)) * 100
        })
        
        # Small delay to avoid rate limits
        time.sleep(0.1)

@app.route('/load_proxies', methods=['POST'])
def load_proxies():
    """Load proxy list"""
    data = request.json
    proxies = data.get('proxies', [])
    
    checker.proxy_list = [p.strip() for p in proxies if p.strip()]
    checker.use_proxy = bool(checker.proxy_list)
    
    return jsonify({
        'message': f'Loaded {len(checker.proxy_list)} proxies',
        'count': len(checker.proxy_list),
        'use_proxy': checker.use_proxy
    })

@app.route('/get_stats', methods=['GET'])
def get_stats():
    """Get current statistics"""
    return jsonify({
        'checked': checker.checked,
        'hits': checker.hits,
        'errors': checker.errors,
        'rate_limits': checker.rate_limits,
        'use_proxy': checker.use_proxy,
        'proxy_count': len(checker.proxy_list),
        'threads': checker.threads
    })

@app.route('/reset_stats', methods=['POST'])
def reset_stats():
    """Reset statistics"""
    checker.checked = 0
    checker.hits = 0
    checker.errors = 0
    checker.rate_limits = 0
    return jsonify({'message': 'Statistics reset'})

@app.route('/chat', methods=['POST'])
def chat():
    """AI Chatbot endpoint"""
    data = request.json
    message = data.get('message', '').lower().strip()
    
    # Find best response
    response = CHATBOT_RESPONSES.get('default')
    for key in CHATBOT_RESPONSES:
        if key in message:
            response = CHATBOT_RESPONSES[key]
            break
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().strftime('%H:%M:%S')
    })

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'message': 'Connected to ADI MAIL checker'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)