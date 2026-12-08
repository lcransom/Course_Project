# FitTrack Workout Tracker

FitTrack is a Flask and SQLite application for managing muscle groups, gym equipment, and workout sessions. It uses Flask-SQLAlchemy ORM models, domain Blueprints, managers, controllers, WTForms, and Jinja templates.

## Requirements

- Python 3.10 or newer
- Packages listed in `requirements.txt`

## Setup and run

From the project root, create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows, activate it with `.venv\Scripts\activate`. Install the dependencies, set a private secret key, and start the application:

```bash
pip install -r requirements.txt
export SECRET_KEY="replace-this-with-a-long-random-value"
python app.py
```

On Windows PowerShell, set the key with `$env:SECRET_KEY="replace-this-with-a-long-random-value"`. Open the local address printed in the terminal. The application uses `instance/strength_training.db`, which includes sample data. Tables are created and the Phase 4 workout table is migrated without deleting its existing rows when the app starts.

### First administrator

New registrations receive the regular `user` role. Create an administrator from the project root using Flask's protected password prompt:

```bash
flask --app "app:create_app" create-admin
```

The administrator can maintain the equipment and muscle-group catalog. Account passwords are stored as Flask-Bcrypt hashes; the original password is never saved. Accounts created with the earlier scrypt scheme need a password reset or recreation before they can log in.

### Account access

- `/auth/register` — create a regular user account.
- `/auth/login` and `/auth/logout` — start or end the Flask-Login session; login offers an optional remember-me cookie.
- Workout sessions and their entries are private to the owner; administrators can view all sessions.
- Equipment and muscle-group lists remain available for browsing. Only administrators can create, edit, or delete catalog records.
- Workout routes require login. CSRF protection applies to forms and state-changing routes.

## Pages and features

- `/muscle-groups` — browse and search muscle groups; create, edit, and delete records.
- `/equipment` — browse, filter, sort, and limit equipment records; create, edit, and delete records.
- `/workouts` — view your workout history and start a Push, Pull, Legs, or Cardio session.
- `/workouts/<id>` — log, edit, and remove exercises or cardio activities; upload an optional progress photo.

Strength entries use the existing exercise catalog and store sets, reps completed, and weight in kilograms. Cardio entries store activity, duration, optional distance, and notes. Progress photos are limited to 4 MB, signature-checked JPG/PNG/WebP files stored outside the public static directory, and served only after the owner check succeeds.

Forms use Flask-WTF validation and CSRF protection. Managers perform SQLAlchemy operations and transaction rollbacks; controllers coordinate forms, authorization-aware operations, and user feedback. Missing records return a not-found response, while authentication, authorization, and database errors use centralized handlers. Equipment or muscle groups used by exercises cannot be deleted until their references are changed. Deleting a workout removes its strength entries, cardio entries, and photo.

### Equipment filtering

Filter equipment by category, select a sort field (`name`, `category`, or `target_muscle_focus`), choose ascending or descending order, and optionally set a positive result limit. For example:

```text
/equipment?category=Free%20weights&sort_by=name&sort_order=asc&limit=5
```

### Muscle group search

Search muscle group names, target regions, and descriptions with one or more words. Each search term must match at least one of those fields. For example:

```text
/muscle-groups?search=upper%20body
```

### Testing instructions

Register a regular account, log in, start a Push/Pull/Legs workout and add an exercise with sets, reps, and weight. Try a Cardio session with duration and distance, edit and remove entries, and upload a progress photo. Confirm a second account cannot open the first account's workout or photo. Confirm regular accounts cannot access catalog CRUD routes and an administrator can. Also check invalid form values, duplicate registration, invalid credentials, oversized or unsupported photos, filtering/sorting/searching, protected catalog deletion, and deletion of related workout entries.

## Database design

The database contains `users`, `muscle_group`, `equipment`, `exercise`, `workout_session`, `workout_exercise`, and `workout_cardio_entry`. Workout sessions reference their owner. Exercises reference a muscle group and equipment. Strength and cardio entries belong to a workout session; a strength entry also references an exercise.

## Project structure

```text
app/
  auth/                   User model, authentication manager/controller, auth tools, routes, forms, templates
  core/models.py          Exercise and WorkoutExercise models
  equipment/              Equipment model, manager, controller, routes, forms, templates
  muscle_group/           Muscle Group model, manager, controller, routes, forms, templates
  workout_session/        Workout and cardio models, manager, controller, routes, forms, templates
  static/                 Shared and domain-specific CSS stylesheets
  templates/              Shared base layout, home page, and error pages
database.py               SQLite configuration
extensions.py             Shared SQLAlchemy instance
app.py                    Application entry point
instance/
  strength_training.db    SQLite database with sample records
requirements.txt          Python dependencies
Phase5-documentation.docx Phase 5 requirement checklist
```

## Project phases

- **Phase 1:** Project proposal and relational database design.
- **Phase 2:** Flask application structure, ORM models, and database-backed list pages.
- **Phase 3:** Filtering, sorting, searching, and displaying related data.
- **Phase 4:** Create, update, and delete operations for Muscle Groups, Equipment, and Workout Sessions.

Phase 4 refinements add consistent navigation and responsive styling and place each domain manager's centralized exception handler after its CRUD methods. Phase 5 adds authentication, role-based catalog administration, per-user workout privacy, detailed strength/cardio logging, and private progress-photo uploads. See `Phase5-documentation.docx` for the completed Phase 5 requirement checklist.

## Submission packaging

For the Canvas ZIP, copy the project to a clean folder and remove `.git/`, `.venv/`, `.idea/`, `__pycache__/`, `*.pyc`, and other editor/build artifacts from that copy. Keep the source, `requirements.txt`, `README.md`, `Phase5-documentation.docx`, and `instance/strength_training.db`, then ZIP the entire cleaned project folder.
