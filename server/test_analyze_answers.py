"""
Simple test script for the answer analysis API
Usage: python test_analyze_answers.py
"""

import requests
import json

API_URL = "http://localhost:5000/analyze-answers"

def test_analyze_answers():
    """Test the answer analysis endpoint"""
    
    # Sample test data
    student_answers = [0, 1, 2, 0, 1]  # Student selected option indices
    correct_answers = [0, 1, 3, 0, 1]  # Correct option indices
    
    payload = {
        "student_answers": student_answers,
        "correct_answers": correct_answers
    }
    
    try:
        print("Sending request to analyze answers...")
        print(f"Student answers: {student_answers}")
        print(f"Correct answers: {correct_answers}")
        print()
        
        response = requests.post(API_URL, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Answer analysis completed successfully!")
            print("\n" + "="*60)
            print("ANALYSIS RESULTS")
            print("="*60)
            print(f"Correctness Score: {data['correctness_score']}%")
            print(f"Correct Answers: {data['correct_count']}/{data['total_questions']}")
            print()
            print("Strengths:")
            for strength in data['strengths']:
                print(f"  ✓ {strength}")
            print()
            print("Weak Areas:")
            for area in data['weak_areas']:
                print(f"  ⚠ {area}")
            print()
            print("Feedback:")
            print(f"  {data['feedback']}")
            print()
            print("Detailed Answer Analysis:")
            for analysis in data['answer_analysis']:
                status = "✓ Correct" if analysis['is_correct'] else "✗ Incorrect"
                print(f"  Q{analysis['question_number']}: Student={analysis['student_answer']}, "
                      f"Correct={analysis['correct_answer']} - {status}")
            print("="*60)
        else:
            print(f"\n❌ Error: {response.status_code}")
            error_data = response.json()
            print(f"Error message: {error_data.get('error', 'Unknown error')}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the Flask server.")
        print("Make sure the Flask server is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_edge_cases():
    """Test edge cases"""
    print("\n" + "="*60)
    print("Testing Edge Cases")
    print("="*60)
    
    # Test 1: Perfect score
    print("\nTest 1: Perfect Score")
    payload = {
        "student_answers": [0, 1, 2, 3, 0],
        "correct_answers": [0, 1, 2, 3, 0]
    }
    try:
        response = requests.post(API_URL, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"  Score: {data['correctness_score']}%")
            print(f"  Feedback: {data['feedback'][:80]}...")
    except Exception as e:
        print(f"  Error: {str(e)}")
    
    # Test 2: Zero score
    print("\nTest 2: Zero Score")
    payload = {
        "student_answers": [1, 2, 3, 0, 1],
        "correct_answers": [0, 1, 2, 3, 0]
    }
    try:
        response = requests.post(API_URL, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"  Score: {data['correctness_score']}%")
            print(f"  Feedback: {data['feedback'][:80]}...")
    except Exception as e:
        print(f"  Error: {str(e)}")

if __name__ == "__main__":
    test_analyze_answers()
    test_edge_cases()
