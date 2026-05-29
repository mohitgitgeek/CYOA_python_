# CYOA_python
Grade 11 CS Python Project - Choose Your own Adventure.

## Full-stack app (frontend + backend + DB + ML)

- **Backend:** Flask (`backend/cyoa.py`) exposing a REST API to play the branching story.
- **Database:** SQLite via SQLAlchemy (`backend/cyoa.db`) records every session and every choice.
- **Machine Learning:** a scikit-learn **RandomForest** learns from completed playthroughs and recommends
  the choice most likely to lead to a winning ending (returned as `recommendation` and highlighted in the UI).
- **Frontend (two options):**
  - `backend/play.html` — a self-contained themed UI served by Flask at `/` that plays through the API
    (this exercises the DB + ML out of the box).
  - `frontend/` — a React (create-react-app) client. It runs fully client-side from `storyData.js`, and when
    `REACT_APP_API_BASE` points at the backend it also records choices to the DB and shows the AI's suggested choice.

### Run the backend

```sh
cd backend
pip install -r requirements.txt
python cyoa.py
# open http://localhost:5000  (play.html)
```

### Run the React frontend

```sh
cd frontend
npm install
# optional: set REACT_APP_API_BASE=http://localhost:5000 to connect to the backend
npm start
```

## GitHub Pages Deployment

This repository now includes a GitHub Actions workflow at `/tmp/workspace/mohitgitgeek/CYOA_python_/.github/workflows/deploy-pages.yml` that deploys the frontend to GitHub Pages on pushes to `main` or `master`.

To enable it in GitHub:
1. Go to **Settings → Pages**.
2. Under **Build and deployment**, choose **Source: GitHub Actions**.
3. Push to `main`/`master` or run the workflow manually from the **Actions** tab.

Published URL:
- `https://mohitgitgeek.github.io/CYOA_python_/`

Here is a step-by-step procedure to run the app from a user's perspective, including setting up both the backend and frontend.

### Step-by-Step Procedure

#### 1. Clone the Repository

First, clone the repository containing the project files.

```sh
git clone <repository-url>
cd adventure-game
```

#### 2. Set Up the Backend

1. **Navigate to the Backend Directory**:
   ```sh
   cd backend
   ```

2. **Create a Virtual Environment**:
   Create and activate a virtual environment.
   ```sh
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install Dependencies**:
   Install the required Python packages.
   ```sh
   pip install -r requirements.txt
   ```

4. **Run the Backend Server**:
   Start the Flask server.
   ```sh
   python cyoa.py
   ```

#### 3. Set Up the Frontend

1. **Navigate to the Frontend Directory**:
   Open a new terminal window and navigate to the frontend directory.
   ```sh
   cd frontend
   ```

2. **Install Node.js and npm**:
   Ensure you have Node.js and npm installed. You can download and install them from [nodejs.org](https://nodejs.org/).

3. **Install Dependencies**:
   Install the required npm packages.
   ```sh
   npm install
   ```

4. **Create an `.env` File**:
   Create an `.env` file in the root of the 

frontend

 directory with the following content:
   ```sh
   echo SKIP_PREFLIGHT_CHECK=true > .env
   ```

5. **Run the Frontend Application**:
   Start the React application.
   ```sh
   npm start
   ```

#### 4. Verify the Application

1. **Open the Application in a Browser**:
   Open your web browser and navigate to `http://localhost:3000`.

2. **Interact with the Game**:
   - You should see the initial game state with options to choose from.
   - Make choices and observe the game state updates.
   - If you encounter any issues, check the browser's console for errors and the terminal running the backend server for logs.
