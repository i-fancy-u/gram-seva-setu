# app.py
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import os
import time
import json
from config import Config
from models.user import User
from models.query_log import QueryLog
from services.query_handler import QueryHandler
from services.response_generator import ResponseGenerator
from services.translation import TranslationService
from services.voice_guide import VoiceGuide
from services.bandwidth_adapter import BandwidthAdapter
from utils.validators import validate_phone, validate_pin, validate_query_text, validate_language, validate_service
from utils.helpers import calculate_cost_savings, calculate_time_savings


app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY


query_handler = QueryHandler()
response_generator = ResponseGenerator()
translator = TranslationService()
voice_guide = VoiceGuide()
bandwidth_adapter = BandwidthAdapter()
query_log = QueryLog()


print("Pre-generating common audio files...")
voice_guide.pregenerate_common_audio()
print("Audio files ready!")



@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')


@app.route('/demo')
def demo():
    """Main demo interface"""
    
    if 'user_phone' not in session:
        return redirect(url_for('login'))
    
    user = User.get_user_by_phone(session['user_phone'])
    if not user:
        return redirect(url_for('login'))
    
    return render_template('demo.html', user=user.to_dict())


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User authentication"""
    if request.method == 'GET':
        return render_template('demo.html')
    
    
    phone = request.form.get('phone', '').strip()
    pin = request.form.get('pin', '').strip()
    
    
    is_valid_phone, cleaned_phone, phone_error = validate_phone(phone)
    if not is_valid_phone:
        return jsonify({'success': False, 'error': phone_error}), 400
    
    is_valid_pin, pin_error = validate_pin(pin)
    if not is_valid_pin:
        return jsonify({'success': False, 'error': pin_error}), 400
    
    
    user = User.authenticate(cleaned_phone, pin)
    
    if user:
        # Store in session
        session['user_phone'] = user.phone
        session['user_name'] = user.name
        session['user_language'] = user.language
        
        # Generate welcome message
        welcome_msg = translator.get_text('authentication.auth_success', user.language, name=user.name)
        
        return jsonify({
            'success': True,
            'message': welcome_msg,
            'user': user.to_dict()
        })
    else:
        error_msg = translator.get_text('authentication.auth_failed', 'en')
        return jsonify({'success': False, 'error': error_msg}), 401


@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/query', methods=['POST'])
def handle_query():
    """Main query handling endpoint"""
    start_time = time.time()
    
    
    if 'user_phone' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    
    # Get user
    user = User.get_user_by_phone(session['user_phone'])
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    
    # Get request data
    query_text = request.form.get('query', '').strip()
    language = request.form.get('language', user.language)
    bandwidth_mode = request.form.get('bandwidth_mode', 'medium')
    service = request.form.get('service', None)  # Optional: pre-selected service
    
    # Validate query
    is_valid_query, cleaned_query, query_error = validate_query_text(query_text)
    if not is_valid_query:
        return jsonify({'success': False, 'error': query_error}), 400
    
    # Parse query to identify service (if not pre-selected)
    if not service:
        parsed = query_handler.parse_query(cleaned_query, language)
        service = parsed['service']
        
        if not service:
            error_msg = translator.get_error_message('system_error', language)
            return jsonify({
                'success': False,
                'error': 'Could not understand query. Please select a service or rephrase.'
            }), 400
    
    # Handle grievance vs status check
    if query_handler.is_grievance(service):
        # File grievance
        grievance_details = query_handler.extract_grievance_details(cleaned_query)
        response_dict = response_generator.generate_grievance_response(
            user, grievance_details, language
        )
    else:
        
        response_dict = response_generator.generate_response(
            user, service, language, bandwidth_mode
        )
    
    # Calculate response time
    response_time_ms = int((time.time() - start_time) * 1000)
    
    # Log query
    query_id = query_log.add_query(
        phone=user.phone,
        name=user.name,
        service=service,
        query_text=cleaned_query,
        language=language,
        bandwidth_mode=bandwidth_mode,
        response_time_ms=response_time_ms,
        status='success' if response_dict['success'] else 'failed'
    )
    
    # Generate audio if needed
    audio_url = None
    if bandwidth_mode in ['high', 'medium'] and response_dict['success']:
        audio_file = voice_guide.generate_response_audio(
            response_dict['full_response'], language
        )
        audio_url = voice_guide.get_audio_url(audio_file)
    
    # Adapt response based on bandwidth
    adapted_response = bandwidth_adapter.adapt_response(response_dict, bandwidth_mode)
    
    # Prepare final response
    return jsonify({
        'success': response_dict['success'],
        'query_id': query_id,
        'service': service,
        'response': adapted_response,
        'audio_url': audio_url,
        'response_time_ms': response_time_ms,
        'cost_saved': 50 - 0.10,  # Kiosk cost - Our cost
        'time_saved_hours': 3
    })


@app.route('/dashboard')
def dashboard():
    """Admin dashboard"""
    # Get statistics
    stats = query_log.get_statistics()
    recent_queries = query_log.get_recent_queries(limit=20)
    
    # Calculate impact metrics
    total_queries = stats['total_queries']
    cost_savings = calculate_cost_savings(total_queries)
    time_savings = calculate_time_savings(total_queries)
    
    return render_template('dashboard.html',
                         stats=stats,
                         stats_json=json.dumps(stats), 
                         recent_queries=recent_queries,
                         cost_savings=cost_savings,
                         time_savings=time_savings)


@app.route('/comparison')
def comparison():
    """Kiosk vs Our System comparison page"""
    return render_template('comparison.html')


@app.route('/about')
def about():
    """About page - team info, architecture"""
    return render_template('about.html')


@app.route('/api/services')
def get_services():
    """Get list of available services"""
    language = request.args.get('language', 'en')
    
    services = []
    for service_key in Config.SERVICES.keys():
        services.append({
            'key': service_key,
            'name': translator.get_service_name(service_key, language),
            'description': Config.SERVICES[service_key]
        })
    
    return jsonify({'services': services})


@app.route('/api/sample-queries')
def get_sample_queries():
    """Get sample queries for a service"""
    service = request.args.get('service')
    
    if service:
        samples = query_handler.get_sample_queries(service)
    else:
        samples = query_handler.get_sample_queries()
    
    return jsonify({'samples': samples})


@app.route('/api/user-services')
def get_user_services():
    """Get services available to logged-in user"""
    if 'user_phone' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.get_user_by_phone(session['user_phone'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    language = request.args.get('language', user.language)
    
    services = []
    for service in user.services_enrolled:
        services.append({
            'key': service,
            'name': translator.get_service_name(service, language)
        })
    
    # Always add grievance option
    services.append({
        'key': 'water_complaint',
        'name': translator.get_service_name('water_complaint', language)
    })
    
    return jsonify({'services': services})


@app.route('/api/statistics')
def get_statistics():
    """Get real-time statistics"""
    stats = query_log.get_statistics()
    
    # Calculate additional metrics
    total_queries = stats['total_queries']
    cost_savings = calculate_cost_savings(total_queries)
    time_savings = calculate_time_savings(total_queries)
    
    return jsonify({
        'stats': stats,
        'cost_savings': cost_savings,
        'time_savings': time_savings
    })


@app.route('/api/bandwidth-detect')
def detect_bandwidth():
    """Detect and return bandwidth mode"""
    mode = bandwidth_adapter.detect_bandwidth_from_request(request)
    language = request.args.get('language', 'en')
    
    recommendation = bandwidth_adapter.get_bandwidth_recommendations(mode, language)
    features = bandwidth_adapter.get_mode_features(mode)
    
    return jsonify({
        'mode': mode,
        'recommendation': recommendation,
        'features': features
    })


@app.route('/audio/<path:filename>')
def serve_audio(filename):
    """Serve audio files"""
    audio_path = os.path.join(Config.AUDIO_DIR, 'responses', filename)
    
    if os.path.exists(audio_path):
        return send_file(audio_path, mimetype='audio/mpeg')
    else:
        return jsonify({'error': 'Audio file not found'}), 404


@app.route('/api/translate')
def translate_text():
    """Translate text to specified language"""
    text = request.args.get('text', '')
    from_lang = request.args.get('from', 'en')
    to_lang = request.args.get('to', 'hi')
    
    # This is a placeholder - you can enhance with actual translation
    # For now, just return the text
    return jsonify({
        'original': text,
        'translated': text,
        'from': from_lang,
        'to': to_lang
    })


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('index.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return jsonify({'error': 'Internal server error'}), 500


# ==================== UTILITY ROUTES (FOR DEMO) ====================

@app.route('/demo/reset', methods=['POST'])
def reset_demo():
    """Reset demo data (clear logs)"""
    query_log.clear_logs()
    return jsonify({'success': True, 'message': 'Demo data reset successfully'})


@app.route('/demo/populate', methods=['POST'])
def populate_demo_data():
    """Populate with sample queries for demo"""
    # Add some fake queries for dashboard demo
    sample_users = [
        ('9876543210', 'Ramesh Kumar', 'pm_kisan', 'hi'),
        ('9988776655', 'Sushila Devi', 'pension', 'hi'),
        ('8765432109', 'Suresh Patil', 'land_records', 'mr'),
    ]
    
    for phone, name, service, lang in sample_users:
        for i in range(3):  # 3 queries each
            query_log.add_query(
                phone=phone,
                name=name,
                service=service,
                query_text=f"Sample query {i+1}",
                language=lang,
                bandwidth_mode='medium',
                response_time_ms=200 + i*50,
                status='success'
            )
    
    return jsonify({'success': True, 'message': 'Demo data populated'})


# ==================== RUN APP ====================

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 GRAM SEVA SETU - Starting Server")
    print("=" * 50)
    print(f"📱 Demo Phone: {Config.DEMO_PHONE}")
    print(f"🔐 Demo PIN: {Config.DEMO_PIN}")
    print(f"🌐 Open: http://127.0.0.1:5001")
    print("=" * 50)
    
    app.run(host='127.0.0.1', port=5001, debug=True)