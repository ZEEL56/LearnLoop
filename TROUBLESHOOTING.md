# Troubleshooting Guide - LearnLoop Website Issues

## Quick Fixes

### Issue 1: Website Not Loading

**Problem**: The frontend isn't loading or showing errors.

**Solution**:
1. **Install Node.js dependencies** (if not already installed):
   ```bash
   npm install
   ```

2. **Start the Express server** (required for frontend):
   ```bash
   npm run server
   ```
   This should start the Express server on http://localhost:3001

3. **Start the frontend** (in a separate terminal):
   ```bash
   npm run dev
   ```
   This should start Vite dev server on http://localhost:3000

4. **Or use the combined command**:
   ```bash
   npm start
   ```
   This starts both frontend and Express backend together.

### Issue 2: Flask App Won't Start

**Problem**: Flask app crashes with import errors.

**Solution**:
The Flask app has been updated to handle missing Azure dependencies gracefully. If you still see errors:

1. **Install Python dependencies**:
   ```bash
   cd server
   pip install -r requirements.txt
   ```

2. **Optional: Install Azure AI Language packages** (for enhanced answer analysis):
   ```bash
   pip install azure-ai-textanalytics azure-core
   ```
   Note: The app will work without these - it just uses fallback feedback generation.

3. **Start Flask server** (if needed for quiz generation):
   ```bash
   cd server
   python app.py
   ```
   This starts Flask on http://localhost:5000

### Issue 3: API Connection Errors

**Problem**: Frontend shows "Error fetching topics" or connection errors.

**Solution**:
1. Verify Express server is running on port 3001:
   ```bash
   # Check if port 3001 is in use
   netstat -ano | findstr :3001
   ```

2. Check browser console for CORS errors
3. Ensure Express server has CORS enabled (it should by default)

### Issue 4: Missing Dependencies

**Problem**: Import errors or "module not found" errors.

**Solution**:
1. **Node.js dependencies**:
   ```bash
   npm install
   ```

2. **Python dependencies**:
   ```bash
   cd server
   pip install -r requirements.txt
   ```

### Issue 5: Azure Service Configuration (Optional)

**Problem**: Quiz generation or answer analysis not working.

**Solution**:
1. Create `server/.env` file (copy from `server/env.example`)
2. Fill in Azure OpenAI credentials (required for quiz generation):
   ```
   AZURE_OPENAI_API_KEY=your-key-here
   AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
   AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment-name
   ```

3. Fill in Azure Language credentials (optional, for enhanced answer analysis):
   ```
   AZURE_LANGUAGE_API_KEY=your-key-here
   AZURE_LANGUAGE_ENDPOINT=https://your-endpoint.cognitiveservices.azure.com/
   ```

## Common Port Conflicts

If you get "port already in use" errors:

- **Port 3000** (Frontend): Change in `vite.config.js`
- **Port 3001** (Express): Change in `server/index.js`
- **Port 5000** (Flask): Change via `PORT` environment variable or in `server/app.py`

## Verification Checklist

- [ ] Node.js installed (`node --version`)
- [ ] npm dependencies installed (`npm install` run successfully)
- [ ] Python installed (`python --version`)
- [ ] Python dependencies installed (`pip install -r server/requirements.txt`)
- [ ] Express server running (`npm run server` or `npm start`)
- [ ] Frontend running (`npm run dev` or `npm start`)
- [ ] Browser can access http://localhost:3000
- [ ] Express API responds at http://localhost:3001/api/topics
- [ ] (Optional) Flask API responds at http://localhost:5000/health

## Still Having Issues?

1. Check browser console for JavaScript errors (F12 → Console)
2. Check terminal/console for server errors
3. Verify all environment variables are set correctly
4. Try clearing browser cache
5. Check firewall/antivirus isn't blocking localhost connections
