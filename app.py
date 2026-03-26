from flask import Flask, render_template_string
import time
import threading

app = Flask(__name__)

# HTML template with embedded CSS and JavaScript
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Interview Prep Hub</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 800px; margin: auto; background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        h2 { color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }
        .sector-buttons { display: flex; gap: 15px; justify-content: center; margin: 25px 0; }
        .sector-buttons a { text-decoration: none; background: #3498db; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; transition: 0.3s; }
        .sector-buttons a:hover { background: #2980b9; }
        .question-card { border: 1px solid #ddd; margin: 15px 0; padding: 15px; border-radius: 8px; background: #fafafa; }
        .question { font-weight: bold; cursor: pointer; color: #2c3e50; display: flex; justify-content: space-between; align-items: center; }
        .question:hover { color: #3498db; }
        .answer { display: none; margin-top: 12px; padding: 12px; background: #eef2f7; border-radius: 6px; color: #2c3e50; border-left: 4px solid #3498db; }
        .timer { font-size: 28px; text-align: center; margin: 20px 0; font-family: monospace; background: #2c3e50; color: white; padding: 10px; border-radius: 50px; width: fit-content; margin-left: auto; margin-right: auto; }
        button { background: #27ae60; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 16px; transition: 0.3s; margin: 5px; }
        button:hover { background: #2ecc71; }
        .reset-btn { background: #e67e22; }
        .reset-btn:hover { background: #f39c12; }
        .back { margin-top: 20px; display: inline-block; text-decoration: none; background: #7f8c8d; color: white; padding: 8px 16px; border-radius: 6px; }
        .back:hover { background: #95a5a6; }
        .footer { text-align: center; margin-top: 30px; font-size: 14px; color: #7f8c8d; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Interview Preparation Hub</h1>
        <div class="sector-buttons">
            <a href="/govt">🏛️ Government Sector</a>
            <a href="/private">💼 Private Sector</a>
        </div>

        {% if sector == 'govt' %}
            <h2>🏛️ Government Interview Questions</h2>
            <div class="timer">
                ⏱️ Mock Timer: <span id="timerDisplay">02:00</span>
                <button onclick="startTimer(120)">Start 2 Min</button>
                <button class="reset-btn" onclick="resetTimer()">Reset</button>
            </div>
            {% for q in questions %}
            <div class="question-card">
                <div class="question" onclick="toggleAnswer({{ loop.index0 }})">
                    {{ q.question }} <span>▼</span>
                </div>
                <div id="answer{{ loop.index0 }}" class="answer">
                    {{ q.answer }}
                </div>
            </div>
            {% endfor %}
            <a href="/" class="back">← Back to Home</a>
        {% elif sector == 'private' %}
            <h2>💼 Private Sector Interview Questions</h2>
            <div class="timer">
                ⏱️ Mock Timer: <span id="timerDisplay">02:00</span>
                <button onclick="startTimer(120)">Start 2 Min</button>
                <button class="reset-btn" onclick="resetTimer()">Reset</button>
            </div>
            {% for q in questions %}
            <div class="question-card">
                <div class="question" onclick="toggleAnswer({{ loop.index0 }})">
                    {{ q.question }} <span>▼</span>
                </div>
                <div id="answer{{ loop.index0 }}" class="answer">
                    {{ q.answer }}
                </div>
            </div>
            {% endfor %}
            <a href="/" class="back">← Back to Home</a>
        {% else %}
            <p style="text-align:center;">Select a sector above to start practicing.</p>
        {% endif %}
        <div class="footer">
            💡 Tip: Click on any question to reveal the answer. Use the timer to practice answering under pressure.
        </div>
    </div>

    <script>
        let timerInterval = null;
        let timeLeft = 120; // seconds

        function updateTimerDisplay() {
            let minutes = Math.floor(timeLeft / 60);
            let seconds = timeLeft % 60;
            document.getElementById('timerDisplay').innerText = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }

        function startTimer(seconds) {
            if (timerInterval) clearInterval(timerInterval);
            timeLeft = seconds;
            updateTimerDisplay();
            timerInterval = setInterval(() => {
                if (timeLeft <= 0) {
                    clearInterval(timerInterval);
                    alert("⏰ Time's up! Practice your answer again.");
                } else {
                    timeLeft--;
                    updateTimerDisplay();
                }
            }, 1000);
        }

        function resetTimer() {
            if (timerInterval) clearInterval(timerInterval);
            timeLeft = 120;
            updateTimerDisplay();
        }

        function toggleAnswer(index) {
            let ansDiv = document.getElementById('answer' + index);
            if (ansDiv.style.display === 'none' || ansDiv.style.display === '') {
                ansDiv.style.display = 'block';
            } else {
                ansDiv.style.display = 'none';
            }
        }
    </script>
</body>
</html>
'''

# Question banks
govt_questions = [
    {"question": "What is the difference between the Fundamental Rights and Directive Principles of State Policy?", 
     "answer": "Fundamental Rights are justiciable (enforceable by courts) and aim to establish political democracy, while Directive Principles are non-justiciable and aim to establish social and economic democracy. Both are complementary."},
    {"question": "What is the role of the Finance Commission in India?", 
     "answer": "The Finance Commission is constituted by the President every five years to recommend the distribution of tax revenues between the Centre and States, and among the States themselves."},
    {"question": "Explain the concept of 'Digital India' and its impact on governance.", 
     "answer": "Digital India is a flagship program to transform India into a digitally empowered society. It aims to provide digital infrastructure, e-governance, and digital literacy, reducing corruption and improving service delivery."}
]

private_questions = [
    {"question": "Tell me about yourself.", 
     "answer": "I am a [your role] with [X] years of experience in [industry]. I have a strong background in [skill] and have successfully delivered [project/achievement]. I am passionate about [area] and excited about this opportunity because [reason]."},
    {"question": "What are your strengths and weaknesses?", 
     "answer": "My strengths include [strength1], [strength2], and [strength3]. As for weaknesses, I sometimes [weakness], but I am actively working on improving by [action]."},
    {"question": "Why do you want to work for our company?", 
     "answer": "I admire your company's [value/innovation]. I believe my skills in [skill] align perfectly with your current projects, and I am excited to contribute to [specific goal]."}
]

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE, sector=None, questions=None)

@app.route('/govt')
def govt():
    return render_template_string(HTML_TEMPLATE, sector='govt', questions=govt_questions)

@app.route('/private')
def private():
    return render_template_string(HTML_TEMPLATE, sector='private', questions=private_questions)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

