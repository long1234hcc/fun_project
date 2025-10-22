// Constants
const API_URL = "/api";

// DOM Elements
let gateSection;
let contentSection;
let responseSection;
let secretAnswerInput;
let unlockBtn;
let acceptBtn;
let rejectBtn;
let backgroundMusic;

// Initialize the application
function init() {
    // Get DOM elements
    gateSection = document.getElementById('gate-section');
    contentSection = document.getElementById('content-section');
    responseSection = document.getElementById('response-section');
    secretAnswerInput = document.getElementById('secret-answer');
    unlockBtn = document.getElementById('unlock-btn');
    acceptBtn = document.getElementById('accept-btn');
    rejectBtn = document.getElementById('reject-btn');
    backgroundMusic = document.getElementById('background-music');

    // Hide content and response sections initially
    contentSection.classList.add('hidden');
    responseSection.classList.add('hidden');

    // Add event listeners
    unlockBtn.addEventListener('click', checkAnswer);
    secretAnswerInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            checkAnswer();
        }
    });
    acceptBtn.addEventListener('click', () => submitResponse('yes'));
    rejectBtn.addEventListener('click', () => submitResponse('no'));
}

// Check if the answer is correct
async function checkAnswer() {
    const answer = secretAnswerInput.value.trim();
    
    if (!answer) {
        shakeInput();
        return;
    }

    try {
        const response = await fetch(`${API_URL}/check-answer`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ answer: answer })
        });

        const data = await response.json();

        if (data.correct === true) {
            // Answer is correct, show content
            gateSection.classList.add('hidden');
            contentSection.classList.remove('hidden');
            
            // Play background music
            if (backgroundMusic.src) {
                backgroundMusic.play();
            }

            // Notify backend that content has been viewed
            await setViewed();
        } else {
            // Answer is incorrect
            shakeInput();
            secretAnswerInput.value = '';
            secretAnswerInput.placeholder = 'Sai rồi! Thử lại...';
        }
    } catch (error) {
        console.error('Error checking answer:', error);
    }
}

// Notify backend that content has been viewed
async function setViewed() {
    try {
        await fetch(`${API_URL}/set-viewed`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
    } catch (error) {
        console.error('Error setting viewed status:', error);
    }
}

// Submit response (yes/no)
async function submitResponse(choice) {
    try {
        const response = await fetch(`${API_URL}/respond`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ choice: choice })
        });

        const data = await response.json();

        // Hide content section
        contentSection.classList.add('hidden');
        
        // Show response section with appropriate message
        responseSection.classList.remove('hidden');
        
        if (choice === 'yes') {
            responseSection.innerHTML = `
                <h1>Cảm ơn bạn! ❤️</h1>
                <p>Mình rất vui vì bạn đã đồng ý!</p>
                <div class="celebration">🎉 🥳 🎊</div>
            `;
        } else {
            responseSection.innerHTML = `
                <h1>Mình hiểu...</h1>
                <p>Cảm ơn bạn đã dành thời gian xem thư này.</p>
                <div class="sad-emoji">😔</div>
            `;
        }
    } catch (error) {
        console.error('Error submitting response:', error);
    }
}

// Shake effect for wrong answer
function shakeInput() {
    secretAnswerInput.classList.add('shake');
    setTimeout(() => {
        secretAnswerInput.classList.remove('shake');
    }, 500);
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', init);