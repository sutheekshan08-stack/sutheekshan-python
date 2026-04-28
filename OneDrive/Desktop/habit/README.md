# Daily Habit Tracker

A full-stack Python Flask web application with user authentication to track daily habits and calculate performance scores.

## Features

- **User Authentication**: Register and login to manage personal habits securely.
- **Add and Manage Habits**: Create custom habits with descriptions.
- **Daily Tracking**: Mark habits as completed or incomplete for the current day with AJAX for smooth UX.
- **Performance Scores**: View daily completion percentage and overall average score.
- **Streak Tracking**: Monitor consecutive days of habit completion.
- **Performance History**: Review historical scores and progress over time.
- **Responsive Design**: Modern UI with Bootstrap, icons, and progress bars.
- **Flash Messages**: User-friendly notifications for actions and errors.

## Installation

1. Install Python 3.8 or higher.
2. Clone or download the project.
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

Run the Flask app:
```
python app.py
```

Open your browser and go to `http://127.0.0.1:5000/`

## Usage

- **Register/Login**: Create an account or log in to access your personal dashboard.
- **Home**: View habits, scores with progress bars, and streaks. Toggle completion with buttons.
- **Add Habit**: Create new habits.
- **History**: See past performance data with color-coded scores.
- Scores and streaks update automatically.

## Security

- Passwords are hashed using Werkzeug.
- CSRF protection enabled with Flask-WTF.
- User-specific data isolation.