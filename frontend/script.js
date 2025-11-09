// ===================================
// Navigation & Smooth Scrolling
// ===================================
document.addEventListener('DOMContentLoaded', function() {
    // Smooth scroll for navigation links
    const navLinks = document.querySelectorAll('.nav-links a, .hero-buttons a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                targetSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
                
                // Update active nav link
                document.querySelectorAll('.nav-links a').forEach(l => l.classList.remove('active'));
                if (this.classList.contains('nav-links')) {
                    this.classList.add('active');
                }
            }
        });
    });

    // Highlight active section on scroll
    window.addEventListener('scroll', function() {
        let current = '';
        const sections = document.querySelectorAll('section[id]');
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (scrollY >= (sectionTop - 200)) {
                current = section.getAttribute('id');
            }
        });

        document.querySelectorAll('.nav-links a').forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}`) {
                link.classList.add('active');
            }
        });
    });

    // Mobile menu toggle
    const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
    const navLinksContainer = document.querySelector('.nav-links');
    
    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', function() {
            navLinksContainer.classList.toggle('active');
        });
    }
});

// ===================================
// File Upload & Audio Handling
// ===================================
const uploadBox = document.getElementById('uploadBox');
const fileInput = document.getElementById('fileInput');
const audioPlayer = document.getElementById('audioPlayer');
const audioElement = document.getElementById('audioElement');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsSection = document.getElementById('resultsSection');
const loading = document.getElementById('loading');
const resultsCards = document.getElementById('resultsCards');

let uploadedFile = null;

// Click to upload
uploadBox.addEventListener('click', () => {
    fileInput.click();
});

// Drag and drop
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.style.borderColor = 'var(--primary-color)';
    uploadBox.style.background = 'rgba(99, 102, 241, 0.1)';
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.style.borderColor = 'rgba(255, 255, 255, 0.2)';
    uploadBox.style.background = 'rgba(255, 255, 255, 0.05)';
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.style.borderColor = 'rgba(255, 255, 255, 0.2)';
    uploadBox.style.background = 'rgba(255, 255, 255, 0.05)';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileUpload(files[0]);
    }
});

// File input change
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileUpload(e.target.files[0]);
    }
});

function handleFileUpload(file) {
    // Validate file type
    const validTypes = ['audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/ogg'];
    if (!validTypes.includes(file.type) && !file.name.match(/\.(wav|mp3|ogg)$/i)) {
        alert('Please upload a valid audio file (WAV, MP3, or OGG)');
        return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        alert('File size must be less than 10MB');
        return;
    }

    uploadedFile = file;
    
    // Show audio player
    uploadBox.style.display = 'none';
    audioPlayer.style.display = 'block';
    
    // Load audio
    const audioURL = URL.createObjectURL(file);
    audioElement.src = audioURL;
    
    // Show results section
    resultsSection.style.display = 'block';
    resultsCards.style.display = 'none';
    loading.style.display = 'none';
}

// ===================================
// Analyze Audio
// ===================================
analyzeBtn.addEventListener('click', async () => {
    if (!uploadedFile) {
        alert('Please upload an audio file first');
        return;
    }

    // Show loading with status
    loading.style.display = 'block';
    resultsCards.style.display = 'none';
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

    // Call real API
    const response = await analyzeSoundAPI(uploadedFile);
    
    if (response && response.predictions) {
        displayResults(response.predictions);
        loading.style.display = 'none';
        resultsCards.style.display = 'block';
        analyzeBtn.disabled = false;
        analyzeBtn.innerHTML = '<i class="fas fa-chart-line"></i> Analyze Sound';
    } else {
        loading.style.display = 'none';
        analyzeBtn.disabled = false;
        analyzeBtn.innerHTML = '<i class="fas fa-chart-line"></i> Analyze Sound';
        alert('Failed to analyze audio. Please check if the backend server is running.');
    }
});

function getDemoPredictions() {
    // Demo data - in production, this would come from your backend API
    const soundClasses = [
        'dog_bark', 'rain', 'car_horn', 'clock_tick', 'footsteps',
        'keyboard', 'laughing', 'guitar', 'helicopter', 'thunder'
    ];
    
    const randomClass = soundClasses[Math.floor(Math.random() * soundClasses.length)];
    const rfConfidence = 0.75 + Math.random() * 0.2;
    const nnConfidence = 0.78 + Math.random() * 0.18;
    
    return {
        randomForest: {
            class: randomClass,
            confidence: rfConfidence
        },
        svm: {
            class: randomClass,
            confidence: null // SVM doesn't provide confidence by default
        },
        neuralNetwork: {
            class: randomClass,
            confidence: nnConfidence
        }
    };
}

function displayResults(predictions) {
    console.log('📊 Displaying results:', predictions);
    
    // Random Forest - Show threat and sound
    const rfResult = predictions.randomForest;
    
    if (!rfResult || !rfResult.threat || !rfResult.sound) {
        console.error('❌ RF result missing data:', rfResult);
        document.getElementById('rf-class').textContent = 'Error: Missing data';
        return;
    }
    
    // Check model consensus
    const svmResult = predictions.svm;
    const modelsAgree = rfResult.is_harmful === svmResult.is_harmful;
    
    // Add consensus indicator to RF display
    const consensusIcon = modelsAgree ? '✓ ' : '⚠️ ';
    const rfDisplay = `${consensusIcon}${rfResult.threat}<br><small style="opacity: 0.8;">Sound: ${rfResult.sound}</small>`;
    document.getElementById('rf-class').innerHTML = rfDisplay;
    document.getElementById('rf-confidence').style.width = `${(rfResult.confidence || 0) * 100}%`;
    document.getElementById('rf-percentage').textContent = `${((rfResult.confidence || 0) * 100).toFixed(1)}%`;
    
    // Color code based on threat
    const rfCard = document.getElementById('rf-class').closest('.result-card');
    if (rfResult.is_harmful) {
        rfCard.style.borderLeft = '4px solid #e74c3c';
        rfCard.style.backgroundColor = 'rgba(231, 76, 60, 0.05)';
    } else {
        rfCard.style.borderLeft = '4px solid #2ecc71';
        rfCard.style.backgroundColor = 'rgba(46, 204, 113, 0.05)';
    }

    // SVM - Show threat and sound
    
    if (!svmResult || !svmResult.threat || !svmResult.sound) {
        console.error('❌ SVM result missing data:', svmResult);
        document.getElementById('svm-class').textContent = 'Error: Missing data';
        return;
    }
    
    // Add consensus indicator to SVM display
    const svmDisplay = `${consensusIcon}${svmResult.threat}<br><small style="opacity: 0.8;">Sound: ${svmResult.sound}</small>`;
    document.getElementById('svm-class').innerHTML = svmDisplay;
    
    if (svmResult.confidence) {
        document.getElementById('svm-confidence').style.width = `${svmResult.confidence * 100}%`;
        document.getElementById('svm-percentage').textContent = `${(svmResult.confidence * 100).toFixed(1)}%`;
    } else {
        document.getElementById('svm-confidence').style.width = '0%';
        document.getElementById('svm-percentage').textContent = 'N/A';
    }
    
    // Color code based on threat
    const svmCard = document.getElementById('svm-class').closest('.result-card');
    if (svmResult.is_harmful) {
        svmCard.style.borderLeft = '4px solid #e74c3c';
        svmCard.style.backgroundColor = 'rgba(231, 76, 60, 0.05)';
    } else {
        svmCard.style.borderLeft = '4px solid #2ecc71';
        svmCard.style.backgroundColor = 'rgba(46, 204, 113, 0.05)';
    }

    // Show/hide consensus alert
    const consensusAlert = document.getElementById('consensus-alert');
    const consensusAdvice = document.getElementById('consensus-advice');
    
    if (!modelsAgree) {
        consensusAlert.style.display = 'block';
        // Determine which model is more confident
        const rfConf = rfResult.confidence || 0;
        const svmConf = svmResult.confidence || 0;
        
        if (Math.abs(rfConf - svmConf) < 0.1) {
            consensusAdvice.textContent = 'Both models have similar confidence. Consider manual verification.';
        } else if (rfConf > svmConf) {
            consensusAdvice.textContent = `Random Forest is more confident (${(rfConf * 100).toFixed(1)}% vs ${(svmConf * 100).toFixed(1)}%).`;
        } else {
            consensusAdvice.textContent = `SVM is more confident (${(svmConf * 100).toFixed(1)}% vs ${(rfConf * 100).toFixed(1)}%).`;
        }
    } else {
        consensusAlert.style.display = 'none';
    }

    // Draw waveform
    drawWaveform();
}

function formatClassName(className) {
    return className
        .split('_')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
}

// ===================================
// Waveform Visualization
// ===================================
function drawWaveform() {
    const waveformSection = document.getElementById('waveform');
    const canvas = document.getElementById('waveformCanvas');
    
    if (!canvas) return;
    
    waveformSection.style.display = 'block';
    
    const ctx = canvas.getContext('2d');
    canvas.width = canvas.offsetWidth;
    canvas.height = 150;
    
    // Create gradient
    const gradient = ctx.createLinearGradient(0, 0, canvas.width, 0);
    gradient.addColorStop(0, '#6366f1');
    gradient.addColorStop(1, '#8b5cf6');
    
    // Draw random waveform (in production, use actual audio data)
    ctx.beginPath();
    ctx.strokeStyle = gradient;
    ctx.lineWidth = 2;
    
    const points = 100;
    const step = canvas.width / points;
    
    for (let i = 0; i < points; i++) {
        const x = i * step;
        const y = canvas.height / 2 + Math.sin(i * 0.3) * Math.random() * 40;
        
        if (i === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    }
    
    ctx.stroke();
}

// ===================================
// Contact Form
// ===================================
const contactForm = document.getElementById('contactForm');

if (contactForm) {
    contactForm.addEventListener('submit', (e) => {
        e.preventDefault();
        
        // Show success message
        alert('Thank you for your message! We will get back to you soon.');
        contactForm.reset();
    });
}

// ===================================
// Animations on Scroll
// ===================================
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -100px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe feature cards
document.querySelectorAll('.feature-card').forEach(card => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(30px)';
    card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(card);
});

// ===================================
// API Integration (For Production)
// ===================================

/**
 * In production, replace getDemoPredictions() with actual API calls
 * Example implementation:
 */

async function analyzeSoundAPI(audioFile) {
    console.log('🔄 Calling API with file:', audioFile.name);
    const formData = new FormData();
    formData.append('audio', audioFile);
    
    try {
        console.log('📡 Sending request to http://127.0.0.1:5000/api/predict');
        const response = await fetch('http://127.0.0.1:5000/api/predict', {
            method: 'POST',
            body: formData
        });
        
        console.log('📥 Response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ API Error:', errorText);
            throw new Error('Prediction failed: ' + response.status);
        }
        
        const data = await response.json();
        console.log('✅ Received predictions:', data);
        return data;
    } catch (error) {
        console.error('❌ Error:', error);
        alert('Failed to analyze audio. Error: ' + error.message + '\n\nMake sure Flask server is running on port 5000.');
        return null;
    }
}

// Uncomment to use actual API instead of demo:
/*
analyzeBtn.addEventListener('click', async () => {
    if (!uploadedFile) {
        alert('Please upload an audio file first');
        return;
    }

    loading.style.display = 'block';
    resultsCards.style.display = 'none';

    const predictions = await analyzeSoundAPI(uploadedFile);
    
    if (predictions) {
        displayResults(predictions);
        loading.style.display = 'none';
        resultsCards.style.display = 'block';
    } else {
        loading.style.display = 'none';
    }
});
*/

// ===================================
// Utility Functions
// ===================================

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Add loading state to button
function setButtonLoading(button, isLoading) {
    if (isLoading) {
        button.disabled = true;
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    } else {
        button.disabled = false;
        button.innerHTML = '<i class="fas fa-robot"></i> Analyze Sound';
    }
}

console.log('🎵 SoundAI Frontend Loaded Successfully!');