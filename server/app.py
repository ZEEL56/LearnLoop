from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from openai import AzureOpenAI
import json
import sqlite3
from dotenv import load_dotenv

# Optional Azure AI Language imports - only import if available
try:
    from azure.core.credentials import AzureKeyCredential
    from azure.ai.textanalytics import TextAnalyticsClient
    AZURE_LANGUAGE_AVAILABLE = True
except ImportError:
    AZURE_LANGUAGE_AVAILABLE = False
    print("Warning: Azure AI Language service not available. Install azure-ai-textanalytics for enhanced features.")

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)

# Database setup
DB_NAME = 'quizzes.db'

def init_db():
    """Initialize the database with quizzes table"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_text TEXT NOT NULL,
            quiz_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database on startup
init_db()

def generate_quiz_with_azure_openai(lesson_text):
    """Generate 5 MCQs using Azure OpenAI Service"""
    try:
        # Get Azure OpenAI credentials from environment variables
        api_key = os.getenv('AZURE_OPENAI_API_KEY')
        endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview')
        deployment_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        
        if not api_key or not endpoint or not deployment_name:
            raise ValueError("Missing required Azure OpenAI environment variables: AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT_NAME")
        
        # Initialize Azure OpenAI client
        client = AzureOpenAI(
            api_key=api_key,
            api_version=api_version,
            azure_endpoint=endpoint
        )
        
        # Create prompt for generating MCQs
        prompt = f"""Generate exactly 5 multiple-choice questions based on the following lesson content.

Lesson Content:
{lesson_text}

Requirements:
- Generate exactly 5 multiple-choice questions
- Each question should have 4 options (A, B, C, D)
- Each question should have exactly one correct answer
- Questions should test understanding of key concepts from the lesson
- Return the response as a JSON array with the following structure:
[
  {{
    "question": "Question text here",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correctAnswer": 0
  }}
]

Note: correctAnswer is the index (0-3) of the correct option in the options array.

Return only valid JSON, no additional text."""

        # Call Azure OpenAI API
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are an educational assistant that generates high-quality multiple-choice questions from lesson content. Always return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        # Extract and parse the response
        content = response.choices[0].message.content.strip()
        
        # Try to extract JSON from the response (in case there's extra text)
        # Look for JSON array in the response
        start_idx = content.find('[')
        end_idx = content.rfind(']') + 1
        
        if start_idx == -1 or end_idx == 0:
            raise ValueError("No valid JSON array found in response")
        
        json_str = content[start_idx:end_idx]
        quiz_data = json.loads(json_str)
        
        # Validate that we have exactly 5 questions
        if not isinstance(quiz_data, list) or len(quiz_data) != 5:
            raise ValueError(f"Expected 5 questions, got {len(quiz_data) if isinstance(quiz_data, list) else 'invalid format'}")
        
        # Validate each question structure
        for i, question in enumerate(quiz_data):
            if not isinstance(question, dict):
                raise ValueError(f"Question {i+1} is not a valid object")
            if 'question' not in question or 'options' not in question or 'correctAnswer' not in question:
                raise ValueError(f"Question {i+1} is missing required fields")
            if not isinstance(question['options'], list) or len(question['options']) != 4:
                raise ValueError(f"Question {i+1} must have exactly 4 options")
            if not isinstance(question['correctAnswer'], int) or question['correctAnswer'] < 0 or question['correctAnswer'] > 3:
                raise ValueError(f"Question {i+1} has invalid correctAnswer index")
        
        return quiz_data
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {str(e)}")
    except Exception as e:
        raise Exception(f"Azure OpenAI API error: {str(e)}")

@app.route('/generate-quiz', methods=['POST'])
def generate_quiz():
    """Generate 5 MCQs from lesson content"""
    try:
        # Get lesson_text from request body
        data = request.get_json()
        
        if not data or 'lesson_text' not in data:
            return jsonify({'error': 'Missing required field: lesson_text'}), 400
        
        lesson_text = data['lesson_text']
        
        if not lesson_text or not isinstance(lesson_text, str) or len(lesson_text.strip()) == 0:
            return jsonify({'error': 'lesson_text must be a non-empty string'}), 400
        
        # Generate quiz using Azure OpenAI
        quiz_data = generate_quiz_with_azure_openai(lesson_text.strip())
        
        # Store quiz in database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO quizzes (lesson_text, quiz_data) VALUES (?, ?)',
            (lesson_text.strip(), json.dumps(quiz_data))
        )
        quiz_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Return JSON response
        return jsonify({
            'success': True,
            'quiz_id': quiz_id,
            'questions': quiz_data
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

def analyze_answers_with_azure_language(student_answers, correct_answers):
    """Analyze student answers using Azure AI Language service"""
    try:
        # Get Azure AI Language credentials from environment variables
        language_key = os.getenv('AZURE_LANGUAGE_API_KEY')
        language_endpoint = os.getenv('AZURE_LANGUAGE_ENDPOINT')
        
        # Calculate correctness score
        total_questions = len(correct_answers)
        if total_questions == 0:
            raise ValueError("correct_answers cannot be empty")
        
        correct_count = 0
        answer_analysis = []
        
        # Compare answers for correctness
        for i, (student_answer, correct_answer) in enumerate(zip(student_answers, correct_answers)):
            is_correct = student_answer == correct_answer
            if is_correct:
                correct_count += 1
            
            answer_analysis.append({
                'question_number': i + 1,
                'student_answer': student_answer,
                'correct_answer': correct_answer,
                'is_correct': is_correct
            })
        
        correctness_score = (correct_count / total_questions) * 100
        
        # Use Azure AI Language for deeper analysis if credentials are available
        strengths = []
        weak_areas = []
        feedback_text = ""
        
        if language_key and language_endpoint and AZURE_LANGUAGE_AVAILABLE:
            try:
                # Initialize Azure AI Language client
                credential = AzureKeyCredential(language_key)
                text_analytics_client = TextAnalyticsClient(
                    endpoint=language_endpoint,
                    credential=credential
                )
                
                # Extract key phrases from all student answers
                all_student_text = " ".join(str(answer) for answer in student_answers)
                
                # Extract key phrases to understand what concepts student mentioned
                if len(all_student_text.strip()) > 0:
                    documents = [all_student_text]
                    response = text_analytics_client.extract_key_phrases(documents=documents)
                    
                    if not response[0].is_error:
                        key_phrases = response[0].key_phrases
                        
                        # Generate strengths based on correct answers and key phrases
                        if correctness_score >= 80:
                            strengths.append("Strong understanding of core concepts")
                            if key_phrases:
                                strengths.append(f"Demonstrated knowledge of: {', '.join(key_phrases[:3])}")
                        elif correctness_score >= 60:
                            strengths.append("Good grasp of basic concepts")
                        else:
                            strengths.append("Attempted to answer all questions")
                        
                        # Identify weak areas
                        if correctness_score < 60:
                            weak_areas.append("Need to review fundamental concepts")
                            weak_areas.append("Focus on understanding key terminology")
                        elif correctness_score < 80:
                            weak_areas.append("Some areas need further practice")
                        
                        # Generate brief feedback
                        if correctness_score >= 80:
                            feedback_text = f"Excellent work! You scored {correctness_score:.1f}%. You have a strong understanding of the material. "
                            if key_phrases:
                                feedback_text += f"Your answers showed knowledge of key concepts like {', '.join(key_phrases[:2])}."
                        elif correctness_score >= 60:
                            feedback_text = f"Good effort! You scored {correctness_score:.1f}%. You're on the right track, but some areas need more practice. "
                            if key_phrases:
                                feedback_text += "Review the key concepts to improve your understanding."
                        else:
                            feedback_text = f"You scored {correctness_score:.1f}%. It looks like you need to review the lesson material. "
                            feedback_text += "Focus on understanding the core concepts before moving forward."
                    else:
                        raise Exception(response[0].error.message)
            except Exception as e:
                # If Azure Language service fails, use fallback feedback
                print(f"Azure Language service error (using fallback): {str(e)}")
                pass
        
        # Fallback feedback if Azure Language service is not configured or fails
        if not feedback_text:
            if correctness_score >= 80:
                strengths.append("Excellent performance")
                strengths.append("Strong conceptual understanding")
                feedback_text = f"Great job! You scored {correctness_score:.1f}%. You demonstrate a strong understanding of the material."
            elif correctness_score >= 60:
                strengths.append("Good attempt")
                weak_areas.append("Some concepts need reinforcement")
                feedback_text = f"Good effort! You scored {correctness_score:.1f}%. Review the incorrect answers to strengthen your understanding."
            else:
                weak_areas.append("Fundamental concepts need review")
                weak_areas.append("Consider revisiting the lesson materials")
                feedback_text = f"You scored {correctness_score:.1f}%. Review the lesson content and focus on understanding the key concepts."
        
        return {
            'correctness_score': round(correctness_score, 2),
            'total_questions': total_questions,
            'correct_count': correct_count,
            'strengths': strengths if strengths else ["Completed the quiz"],
            'weak_areas': weak_areas if weak_areas else [],
            'feedback': feedback_text,
            'answer_analysis': answer_analysis
        }
        
    except Exception as e:
        raise Exception(f"Azure AI Language analysis error: {str(e)}")

@app.route('/analyze-answers', methods=['POST'])
def analyze_answers():
    """Analyze student quiz answers and provide feedback"""
    try:
        # Get input from request body
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        student_answers = data.get('student_answers')
        correct_answers = data.get('correct_answers')
        
        # Validate input
        if student_answers is None or correct_answers is None:
            return jsonify({'error': 'Missing required fields: student_answers, correct_answers'}), 400
        
        if not isinstance(student_answers, list) or not isinstance(correct_answers, list):
            return jsonify({'error': 'student_answers and correct_answers must be arrays'}), 400
        
        if len(student_answers) != len(correct_answers):
            return jsonify({'error': 'student_answers and correct_answers must have the same length'}), 400
        
        if len(student_answers) == 0:
            return jsonify({'error': 'student_answers and correct_answers cannot be empty'}), 400
        
        # Analyze answers using Azure AI Language service
        analysis_result = analyze_answers_with_azure_language(student_answers, correct_answers)
        
        # Return JSON response
        return jsonify({
            'success': True,
            'correctness_score': analysis_result['correctness_score'],
            'total_questions': analysis_result['total_questions'],
            'correct_count': analysis_result['correct_count'],
            'strengths': analysis_result['strengths'],
            'weak_areas': analysis_result['weak_areas'],
            'feedback': analysis_result['feedback'],
            'answer_analysis': analysis_result['answer_analysis']
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
