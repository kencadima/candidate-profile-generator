# PRD: GitHub Email Lookup Tool

## Overview

A simple web tool that retrieves publicly available email addresses from GitHub profiles. Built for the recruitment team to quickly find candidate contact information.

**Aesthetic:** Windows 98 / early internet vibes

---

## Features

### Core Functionality
- Accept GitHub username (e.g., `johndoe`) OR full URL (e.g., `https://github.com/johndoe`)
- Look up email from GitHub public profile
- Look up email from user's recent commit history
- Display results in a retro Windows 98 interface

### Security
- GitHub API token stored in `.env` file (never exposed to browser)
- `.gitignore` prevents token from being committed to version control

---

## Technical Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3 + Flask |
| Frontend | HTML + CSS (Windows 98 theme) |
| API | GitHub REST API |
| Environment | python-dotenv |

---

## File Structure

```
candidate-profile-generator/
├── app.py                 # Flask server + GitHub API logic
├── .env                   # GitHub token (user creates this)
├── .env.example           # Template showing required variables
├── .gitignore             # Excludes .env and Python cache
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Windows 98 styled interface
└── PRD-github-email-lookup.md  # This document
```

---

## Build Steps

### Step 1: Create Project Structure
- Create the `candidate-profile-generator` folder
- Create `templates` subfolder for HTML files

### Step 2: Create Configuration Files
- **requirements.txt** - List Python dependencies:
  - flask
  - python-dotenv
  - requests
- **.gitignore** - Exclude sensitive/unnecessary files:
  - .env
  - __pycache__
  - *.pyc
- **.env.example** - Template for environment variables

### Step 3: Build the Backend (app.py)
1. Load environment variables from `.env`
2. Create Flask app with one page route (`/`)
3. Create API endpoint (`/lookup`) that:
   - Receives GitHub username or URL from frontend
   - Parses input to extract username
   - Calls GitHub API to get user profile (check for public email)
   - Calls GitHub API to get user's recent commits (extract emails)
   - Returns found email(s) as JSON
4. Handle errors gracefully (user not found, rate limited, etc.)

### Step 4: Build the Frontend (templates/index.html)
1. Create HTML structure:
   - Title bar (Windows 98 style)
   - Input field for GitHub username/URL
   - "Lookup" button
   - Results display area
2. Add Windows 98 CSS styling:
   - Gray (#c0c0c0) background
   - Beveled/3D borders on buttons and inputs
   - System fonts (Arial, MS Sans Serif)
   - Chunky 2px borders
   - Classic window title bar (blue gradient)
3. Add JavaScript:
   - Capture form submission
   - Send request to `/lookup` endpoint
   - Display results or error messages

### Step 5: User Setup
User will need to:
1. Create `.env` file with their GitHub token
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `python app.py`
4. Open browser to `http://localhost:5000`

---

## API Endpoints

### GET `/`
- Returns the main HTML page

### POST `/lookup`
- **Request body:** `{ "input": "username or github URL" }`
- **Success response:** `{ "username": "...", "emails": ["..."] }`
- **Error response:** `{ "error": "error message" }`

---

## GitHub API Calls Used

1. **Get User Profile**
   - Endpoint: `GET https://api.github.com/users/{username}`
   - Returns public email if user has set one

2. **Get User's Public Events**
   - Endpoint: `GET https://api.github.com/users/{username}/events/public`
   - Contains commit data with author emails

---

## Error Handling

| Scenario | User Message |
|----------|--------------|
| User not found | "GitHub user not found. Check the username and try again." |
| No email found | "No public email found for this user." |
| Rate limited | "GitHub API rate limit reached. Try again later." |
| Invalid input | "Please enter a valid GitHub username or URL." |
| Network error | "Could not connect to GitHub. Check your internet connection." |

---

## Future Enhancements (Other Tools)

This is the first tool in the Candidate Profile Generator. Potential future tools:
- LinkedIn profile lookup
- Resume/CV parser
- Skills extraction
- Candidate notes/tagging
- Profile export (PDF/JSON)

---

## Success Criteria

- [ ] User can enter a GitHub username and see their public email
- [ ] User can enter a full GitHub URL and see their public email
- [ ] Interface looks authentically Windows 98
- [ ] Token stays secure in .env file
- [ ] Clear error messages when something goes wrong
