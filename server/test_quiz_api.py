"""
Simple test script for the quiz generation API
Usage: python test_quiz_api.py
"""

import requests
import json

API_URL = "http://localhost:5000/generate-quiz"

def test_generate_quiz():
    """Test the quiz generation endpoint"""
    
    # Sample lesson text
    lesson_text = """
    Arrays are fundamental data structures in computer science. An array is a collection 
    of elements stored in contiguous memory locations. Elements can be accessed using their 
    index, with the first element at index 0. Arrays have a fixed size once created, and 
    accessing elements by index has O(1) time complexity. Common operations include insertion, 
    deletion, and searching, each with different time complexities depending on the operation.
    """
    
    payload = {
        "lesson_text": lesson_text
    }
    
    try:
        print("Sending request to generate quiz...")
        response = requests.post(API_URL, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Quiz generated successfully!")
            print(f"Quiz ID: {data['quiz_id']}")
            print(f"\nNumber of questions: {len(data['questions'])}")
            print("\n" + "="*50)
            
            for i, question in enumerate(data['questions'], 1):
                print(f"\nQuestion {i}:")
                print(f"  {question['question']}")
                print("\n  Options:")
                for j, option in enumerate(question['options']):
                    marker = "✓" if j == question['correctAnswer'] else " "
                    print(f"    {marker} {chr(65+j)}. {option}")
                print()
            print("="*50)
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(response.json())
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the Flask server.")
        print("Make sure the Flask server is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_generate_quiz()
