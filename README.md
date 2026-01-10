# LearnLoop

LearnLoop is a focused, validation-first learning platform that transforms video-based education into an interactive loop: watch → understand → verify → level up.

## Tech Stack

- **Frontend**: React + Vite (JavaScript)
- **Styling**: Tailwind CSS
- **Routing**: react-router-dom
- **Backend**: Node.js + Express (Topics API), Python + Flask (Quiz Generation)
- **Database**: In-memory data (Topics), SQLite (Quizzes)
- **Auth**: Mock authentication using localStorage
- **Video hosting**: Google Drive embedded links
- **AI Services**: Azure OpenAI Service (for quiz generation), Azure AI Language Service (for answer analysis)

## Features

### Authentication
- Login page with Email, Password, and Role selector (Student/Admin)
- Mock authentication using localStorage
- Role-based routing and access control

### Student Dashboard
- View available DSA topics
- Watch Story Mode and Concept Mode videos (embedded from Google Drive)
- Take MCQ quizzes to verify understanding

### Admin Dashboard
- Add new topics with Google Drive video links
- Enable/disable topics
- Manage all course content

## Getting Started

### Prerequisites
- Node.js (v16 or higher)
- npm or yarn
- Python 3.8 or higher
- pip (Python package manager)
- Azure OpenAI Service account (for quiz generation)

### Installation

1. Install Node.js dependencies:
```bash
npm install
```

2. Install Python dependencies for Flask backend:
```bash
cd server
pip install -r requirements.txt
cd ..
```

3. Set up environment variables:
   - Copy `server/env.example` to `server/.env`
   - Fill in your Azure service credentials:
     - **Azure OpenAI Service** (for quiz generation):
       - `AZURE_OPENAI_API_KEY`: Your Azure OpenAI API key
       - `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI endpoint URL
       - `AZURE_OPENAI_DEPLOYMENT_NAME`: Your deployment name
       - `AZURE_OPENAI_API_VERSION`: API version (default: 2024-02-15-preview)
     - **Azure AI Language Service** (for answer analysis, optional):
       - `AZURE_LANGUAGE_API_KEY`: Your Azure Language API key
       - `AZURE_LANGUAGE_ENDPOINT`: Your Azure Language endpoint URL
       - Note: If not configured, the endpoint will use fallback feedback generation

4. Start the development servers:
   - **Option 1**: Run all servers:
     ```bash
     npm start
     # In another terminal:
     cd server && python app.py
     ```
   
   - **Option 2**: Run them separately:
     ```bash
     # Terminal 1 - Frontend (Vite)
     npm run dev
     
     # Terminal 2 - Backend (Express) for Topics API
     npm run server
     
     # Terminal 3 - Flask Backend (Quiz Generation)
     cd server
     python app.py
     ```

5. Open your browser and navigate to:
   - Frontend: http://localhost:3000
   - Express API (Topics): http://localhost:3001
   - Flask API (Quiz Generation): http://localhost:5000

## Usage

### Login
- Use any email and password (MVP demo mode)
- Select your role: Student or Admin
- You'll be redirected to the appropriate dashboard

### As a Student
1. View available topics on the dashboard
2. Click on a topic to start learning
3. Watch Story Mode and Concept Mode videos
4. Take the quiz to verify your understanding

### As an Admin
1. Click "+ Add Topic" to create a new topic
2. Enter topic name and Google Drive links for both videos
3. Enable/disable topics as needed
4. All changes are saved in backend memory

## API Endpoints

### Express API (Topics) - http://localhost:3001
- `GET /api/topics` - Fetch all topics
- `POST /api/topics` - Add new topic
- `PUT /api/topics/:id` - Enable/disable topic

### Flask API (Quiz Generation) - http://localhost:5000
- `POST /generate-quiz` - Generate 5 MCQs from lesson content
  - **Request Body:**
    ```json
    {
      "lesson_text": "Your lesson content here..."
    }
    ```
  - **Response:**
    ```json
    {
      "success": true,
      "quiz_id": 1,
      "questions": [
        {
          "question": "Question text here",
          "options": ["Option A", "Option B", "Option C", "Option D"],
          "correctAnswer": 0
        },
        ...
      ]
    }
    ```
  - **Error Response:**
    ```json
    {
      "error": "Error message here"
    }
    ```
- `POST /analyze-answers` - Analyze student quiz answers and provide feedback
  - **Request Body:**
    ```json
    {
      "student_answers": [0, 1, 2, 0, 1],
      "correct_answers": [0, 1, 3, 0, 1]
    }
    ```
  - **Response:**
    ```json
    {
      "success": true,
      "correctness_score": 80.0,
      "total_questions": 5,
      "correct_count": 4,
      "strengths": [
        "Strong understanding of core concepts",
        "Demonstrated knowledge of: arrays, complexity, data structures"
      ],
      "weak_areas": [
        "Some areas need further practice"
      ],
      "feedback": "Excellent work! You scored 80.0%. You have a strong understanding of the material. Your answers showed knowledge of key concepts like arrays, complexity.",
      "answer_analysis": [
        {
          "question_number": 1,
          "student_answer": 0,
          "correct_answer": 0,
          "is_correct": true
        },
        ...
      ]
    }
    ```
  - **Error Response:**
    ```json
    {
      "error": "Error message here"
    }
    ```
- `GET /health` - Health check endpoint

## Project Structure

```
learnloop/
├── src/
│   ├── components/
│   │   ├── Navbar.jsx
│   │   └── ProtectedRoute.jsx
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── StudentDashboard.jsx
│   │   ├── AdminDashboard.jsx
│   │   └── Topic.jsx
│   ├── utils/
│   │   └── auth.js
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── server/
│   ├── index.js          # Express server (Topics API)
│   ├── app.py            # Flask server (Quiz Generation API)
│   ├── requirements.txt  # Python dependencies
│   └── env.example       # Environment variables template
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## Notes

- This is an MVP demo version
- Topics data is stored in memory (Express backend)
- Generated quizzes are stored in SQLite database (`server/quizzes.db`)
- No real authentication - any credentials work
- Google Drive links should be in the format: `https://drive.google.com/file/d/FILE_ID/view?usp=sharing`
- The app automatically converts Google Drive links to embeddable format
- Quiz generation requires valid Azure OpenAI Service credentials configured in `server/.env`
- Answer analysis uses Azure AI Language Service if configured; otherwise uses fallback feedback generation

## License

MIT License - Copyright (c) 2026 ZEEL
