# Study Notes Organizer

A web app to organize study notes into topics and subtopics, built with Flask and PostgreSQL.

## Features

- User login and logout
- Add, edit and delete topics
- Add, edit and delete subtopics under each topic
- Search topics
- Download notes as PDF
- Each user can access only their own notes

## Tech Stack

- **Backend:** Python, Flask
- **Database:** PostgreSQL (psycopg2)
- **Frontend:** HTML, CSS, JavaScript

## Setup

1. Clone the repository and open the project folder.

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create the database and tables:

   ```bash
   psql -U postgres -c "CREATE DATABASE study_notes_db;"
   psql -U postgres -d study_notes_db -f init_db.sql
   ```

5. Set the environment variables (for example, in a `.env` file):

   ```
   DATABASE_URL=postgresql://postgres:your_password@localhost:5432/study_notes_db
   SECRET_KEY=your_secret_key
   ```

6. Run the app:

   ```bash
   python app.py
   ```

7. Open http://127.0.0.1:5000 in your browser.

## Database Tables

| Table | Stores |
|---|---|
| `users` | Usernames and password hashes |
| `notes` | Topics belonging to each user |
| `subtopics` | Subtopics under each topic |