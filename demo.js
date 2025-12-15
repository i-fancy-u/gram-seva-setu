// demo.js - Demo page interactions

// Global variables
let currentUser = null;
let currentLanguage = 'hi';
let currentService = null;
let audioPlayer = null;

// ============ INITIALIZATION ============
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    initializeAudioPlayer();
});

function setupEventListeners() {
    // Enter key listeners
    const pinInput = document.getElementById('pin');
    if (pinInput) {
        pinInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                handleLogin();
            }
        });
    }
    
    const queryInput = document.getElementById('query-input');
    if (queryInput) {
        queryInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && e.ctrlKey) {
                submitQuery();
            }
        });
    }
}

function initializeAudioPlayer() {
    audioPlayer = document.getElementById('audio-player');
}

// ============ LOGIN FUNCTIONS ============
async function handleLogin() {
    const phone = document.getElementById('phone').value.trim();
    const pin = document.getElementById('pin').value.trim();
    const errorDiv = document.getElementById('login-error');
    
    // Hide previous errors
    if (errorDiv) {
        errorDiv.style.display = 'none';
    }
    
    // Validate inputs
    if (!phone || !pin) {
        showError('Please enter phone number and PIN');
        return;
    }
    
    if (phone.length !== 10) {
        showError('Phone number must be 10 digits');
        return;
    }
    
    if (pin.length !== 4) {
        showError('PIN must be 4 digits');
        return;
    }
    
    // Show loading state
    const loginBtn = document.querySelector('.btn-login');
    const originalText = loginBtn.innerHTML;
    loginBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Authenticating...';
    loginBtn.disabled = true;
    
    try {
        const response = await fetch('/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: `phone=${encodeURIComponent(phone)}&pin=${encodeURIComponent(pin)}`
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.user;
            currentLanguage = data.user.language || 'hi';
            
            // Hide login form, show query interface
            document.getElementById('login-form').style.display = 'none';
            document.getElementById('query-interface').classList.add('active');
            
            // Update welcome message
            const welcomeName = document.getElementById('welcome-name');
            if (welcomeName) {
                welcomeName.textContent = `Welcome ${data.user.name}!`;
            }
            
            // Set active language button
            selectLanguage(currentLanguage);
            
        } else {
            showError(data.error || 'Invalid phone number or PIN');
            loginBtn.innerHTML = originalText;
            loginBtn.disabled = false;
        }
        
    } catch (error) {
        console.error('Login error:', error);
        showError('Connection error. Please try again.');
        loginBtn.innerHTML = originalText;
        loginBtn.disabled = false;
    }
}

function showError(message) {
    const errorDiv = document.getElementById('login-error');
    if (errorDiv) {
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
    }
}

// ============ LANGUAGE SELECTION ============
function selectLanguage(lang) {
    currentLanguage = lang;
    
    // Update active button
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.getAttribute('data-lang') === lang) {
            btn.classList.add('active');
        }
    });
}

// ============ SERVICE SELECTION ============
function selectService(service) {
    currentService = service;
    
    const queryInput = document.getElementById('query-input');
    if (!queryInput) return;
    
    // Sample queries for each service
    const sampleQueries = {
        'pm_kisan': {
            'hi': 'Mera PM-KISAN status kya hai?',
            'en': 'What is my PM-KISAN status?',
            'mr': 'माझा PM-KISAN स्टेटस काय आहे?'
        },
        'land_records': {
            'hi': 'Meri zameen ka record dikhaao',
            'en': 'Show my land records',
            'mr': 'माझा जमीन रेकॉर्ड दाखवा'
        },
        'ration_card': {
            'hi': 'Ration card ka status',
            'en': 'Ration card status',
            'mr': 'रेशन कार्ड स्थिती'
        },
        'pension': {
            'hi': 'Meri pension kab aayegi?',
            'en': 'When will I get my pension?',
            'mr': 'माझे पेन्शन कधी येईल?'
        },
        'mgnrega': {
            'hi': 'MGNREGA ka kaam kab milega?',
            'en': 'When will I get MGNREGA work?',
            'mr': 'मनरेगा काम कधी मिळेल?'
        },
        'water_complaint': {
            'hi': 'Hamare gaon mein paani nahi aa raha',
            'en': 'No water supply in our village',
            'mr': 'आमच्या गावात पाणी येत नाही'
        }
    };
    
    const query = sampleQueries[service]?.[currentLanguage] || sampleQueries[service]?.['en'] || '';
    queryInput.value = query;
    queryInput.focus();
    
    // Scroll to query input
    queryInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// ============ SAMPLE QUERY USAGE ============
function useSampleQuery(query) {
    const queryInput = document.getElementById('query-input');
    if (queryInput) {
        queryInput.value = query;
        queryInput.focus();
    }
}

// ============ QUERY SUBMISSION ============
async function submitQuery() {
    const queryInput = document.getElementById('query-input');
    const query = queryInput?.value.trim();
    
    if (!query) {
        alert('Please enter a query');
        return;
    }
    
    // Get bandwidth mode
    const bandwidthMode = sessionStorage.getItem('bandwidthMode') || 'medium';
    
    // Show loading
    showLoading(true);
    hideResponse();
    
    try {
        const formData = new FormData();
        formData.append('query', query);
        formData.append('language', currentLanguage);
        formData.append('bandwidth_mode', bandwidthMode);
        
        if (currentService) {
            formData.append('service', currentService);
        }
        
        const response = await fetch('/query', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        showLoading(false);
        
        if (data.success) {
            displayResponse(data);
        } else {
            alert('Error: ' + (data.error || 'Query failed. Please try again.'));
        }
        
    } catch (error) {
        console.error('Query error:', error);
        showLoading(false);
        alert('Connection error. Please check your internet and try again.');
    }
}

// ============ LOADING STATE ============
function showLoading(show) {
    const loadingSpinner = document.getElementById('loading-spinner');
    const submitBtn = document.getElementById('submit-btn');
    
    if (loadingSpinner) {
        loadingSpinner.style.display = show ? 'block' : 'none';
    }
    
    if (submitBtn) {
        submitBtn.disabled = show;
        if (show) {
            submitBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Processing...';
        } else {
            submitBtn.innerHTML = '<i class="bi bi-send-fill"></i> Send Query';
        }
    }
}

// ============ RESPONSE DISPLAY ============
function displayResponse(data) {
    const responseArea = document.getElementById('response-area');
    const smsBody = document.getElementById('sms-body');
    const charCount = document.getElementById('char-count');
    
    if (!responseArea || !smsBody) return;
    
    // Get SMS text
    const smsText = data.response?.content?.sms_backup || data.response?.content?.text || 'Response received';
    
    // Update SMS display
    smsBody.textContent = smsText;
    
    if (charCount) {
        const charLength = smsText.length;
        charCount.textContent = `${charLength}/160`;
        
        // Color code based on length
        if (charLength > 160) {
            charCount.style.color = '#ef4444';
        } else if (charLength > 140) {
            charCount.style.color = '#f59e0b';
        } else {
            charCount.style.color = '#6b7280';
        }
    }
    
    // Update audio player
    if (data.audio_url && audioPlayer) {
        audioPlayer.src = data.audio_url;
    }
    
    // Update impact metrics
    updateMetrics(data);
    
    // Show response area
    responseArea.classList.add('show');
    
    // Scroll to response
    setTimeout(() => {
        responseArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

function hideResponse() {
    const responseArea = document.getElementById('response-area');
    if (responseArea) {
        responseArea.classList.remove('show');
    }
}

function updateMetrics(data) {
    const costSaved = document.getElementById('cost-saved');
    const timeSaved = document.getElementById('time-saved');
    
    if (costSaved) {
        costSaved.textContent = Math.round(data.cost_saved || 400);
    }
    
    if (timeSaved) {
        timeSaved.textContent = data.time_saved_hours || 3;
    }
}

// ============ AUDIO CONTROLS ============
function playAudio() {
    if (audioPlayer && audioPlayer.src) {
        audioPlayer.play().catch(error => {
            console.error('Audio play error:', error);
            alert('Could not play audio. Please check if audio file is available.');
        });
    }
}

function pauseAudio() {
    if (audioPlayer) {
        audioPlayer.pause();
    }
}

function stopAudio() {
    if (audioPlayer) {
        audioPlayer.pause();
        audioPlayer.currentTime = 0;
    }
}

// ============ UTILITY FUNCTIONS ============
function clearQuery() {
    const queryInput = document.getElementById('query-input');
    if (queryInput) {
        queryInput.value = '';
        queryInput.focus();
    }
}

function resetDemo() {
    if (confirm('Are you sure you want to reset the demo?')) {
        window.location.reload();
    }
}

// ============ KEYBOARD SHORTCUTS ============
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to submit
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const queryInput = document.getElementById('query-input');
        if (queryInput && queryInput === document.activeElement) {
            submitQuery();
        }
    }
    
    // Escape to clear query
    if (e.key === 'Escape') {
        clearQuery();
    }
});