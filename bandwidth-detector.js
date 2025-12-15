// bandwidth-detector.js - Automatic network speed detection

class BandwidthDetector {
    constructor() {
        this.mode = 'medium'; // Default
        this.testImageUrl = '/static/images/test.jpg';
        this.testImageSize = 59; // KB
        this.init();
    }
    
    async init() {
        await this.detectBandwidth();
        this.applyMode();
        this.setupListeners();
        this.showBanner();
    }
    
    async detectBandwidth() {
        // Method 1: Try Network Information API (Chrome/Edge)
        if ('connection' in navigator) {
            const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
            
            if (connection && connection.effectiveType) {
                const effectiveType = connection.effectiveType;
                
                switch(effectiveType) {
                    case '4g':
                        this.mode = 'high';
                        break;
                    case '3g':
                        this.mode = 'medium';
                        break;
                    case '2g':
                    case 'slow-2g':
                        this.mode = 'low';
                        break;
                    default:
                        this.mode = 'medium';
                }
                
                console.log('Network detected:', effectiveType, '→', this.mode);
                return;
            }
        }
        
        // Method 2: Fallback speed test
        await this.speedTest();
    }
    
    async speedTest() {
        try {
            const startTime = Date.now();
            
            // Create test image with cache-busting
            const testImage = new Image();
            const imageUrl = this.testImageUrl + '?t=' + startTime;
            
            const loadPromise = new Promise((resolve, reject) => {
                testImage.onload = () => resolve();
                testImage.onerror = () => reject();
                testImage.src = imageUrl;
            });
            
            // Timeout after 10 seconds
            const timeoutPromise = new Promise((_, reject) => 
                setTimeout(() => reject('timeout'), 10000)
            );
            
            await Promise.race([loadPromise, timeoutPromise]);
            
            const duration = Date.now() - startTime;
            const speedKbps = (this.testImageSize * 8) / (duration / 1000);
            
            console.log('Speed test:', speedKbps.toFixed(0), 'Kbps');
            
            // Determine mode based on speed
            if (speedKbps > 1000) {
                this.mode = 'high';
            } else if (speedKbps > 200) {
                this.mode = 'medium';
            } else {
                this.mode = 'low';
            }
            
        } catch (error) {
            console.log('Speed test failed, using default mode');
            this.mode = 'medium';
        }
    }
    
    applyMode() {
        // Apply mode class to body
        document.body.classList.remove('mode-high', 'mode-medium', 'mode-low');
        document.body.classList.add('mode-' + this.mode);
        
        // Store in sessionStorage
        sessionStorage.setItem('bandwidthMode', this.mode);
        
        console.log('Applied bandwidth mode:', this.mode);
    }
    
    showBanner() {
        const banner = document.getElementById('network-banner');
        if (!banner) return;
        
        const messages = {
            'high': '✅ High-speed mode active',
            'medium': '📶 Medium-speed mode (optimized)',
            'low': '📱 Low-bandwidth mode (SMS-ready)'
        };
        
        banner.textContent = messages[this.mode];
        banner.className = 'network-banner show ' + this.mode;
        
        // Hide banner after 5 seconds
        setTimeout(() => {
            banner.classList.remove('show');
        }, 5000);
    }
    
    setupListeners() {
        // Listen for connection changes
        if ('connection' in navigator) {
            const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
            
            if (connection) {
                connection.addEventListener('change', async () => {
                    console.log('Connection changed, re-detecting...');
                    await this.detectBandwidth();
                    this.applyMode();
                    this.showBanner();
                });
            }
        }
        
        // Re-check periodically (every 60 seconds)
        setInterval(async () => {
            await this.detectBandwidth();
            const newMode = this.mode;
            const currentMode = sessionStorage.getItem('bandwidthMode');
            
            if (newMode !== currentMode) {
                this.applyMode();
                this.showBanner();
            }
        }, 60000);
    }
    
    getMode() {
        return this.mode;
    }
    
    forceMode(mode) {
        if (['high', 'medium', 'low'].includes(mode)) {
            this.mode = mode;
            this.applyMode();
            this.showBanner();
        }
    }
}

// Auto-initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.bandwidthDetector = new BandwidthDetector();
    });
} else {
    window.bandwidthDetector = new BandwidthDetector();
}

// Expose global function for manual mode switching (for demo)
function switchBandwidthMode(mode) {
    if (window.bandwidthDetector) {
        window.bandwidthDetector.forceMode(mode);
    }
}