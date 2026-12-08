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

On Windows, activate it with `.venv\Scripts\activate`. Install the dependencies and start the application:

```bash
pip install -r requirements.txt
python app.py
```

Open the local address printed in the terminal. The application uses `instance/strength_training.db`, which is included with sample data. Missing database tables are created when the app starts.

## Pages and features

- `/muscle-groups` — browse and search muscle groups; create, edit, and delete records.
- `/equipment` — browse, filter, sort, and limit equipment records; create, edit, and delete records.
- `/workouts` — browse workout sessions; create, edit, and delete records.

All three domains use Flask-WTF forms with validation and CSRF protection. Create, update, and delete operations use SQLAlchemy ORM methods. Missing records return a not-found response, and database failures are rolled back and handled with user-friendly errors. Equipment or muscle groups used by exercises cannot be deleted until their exercise references are changed. Deleting a workout session also deletes its related `WorkoutExercise` rows in the same transaction.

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

### Manual verification

Run the app and visit each of the three pages. For each domain, try creating, editing, and deleting a test record. Also check invalid required fields, invalid workout dates and ratings, nonexistent record IDs, protected deletion of muscle groups/equipment used by exercises, and removal of related workout-exercise rows when deleting a workout.

## Database design

The database contains five related tables: `muscle_group`, `equipment`, `exercise`, `workout_session`, and `workout_exercise`. Exercises reference a muscle group and equipment. `workout_exercise` associates exercises with workout sessions and stores sets, reps, and weight.

## Project structure

```text
app/
  core/models.py          Exercise and WorkoutExercise models
  equipment/              Equipment model, manager, controller, routes, forms, templates
  muscle_group/           Muscle Group model, manager, controller, routes, forms, templates
  workout_session/        Workout Session model, manager, controller, routes, forms, templates
  static/                 Shared and domain-specific CSS stylesheets
  templates/              Shared base layout, home page, and error pages
database.py               SQLite configuration
extensions.py             Shared SQLAlchemy instance
app.py                    Application entry point
instance/
  strength_training.db    SQLite database with sample records
requirements.txt          Python dependencies
```

## Project phases

- **Phase 1:** Project proposal and relational database design.
- **Phase 2:** Flask application structure, ORM models, and database-backed list pages.
- **Phase 3:** Filtering, sorting, searching, and displaying related data.
- **Phase 4:** Create, update, and delete operations for Muscle Groups, Equipment, and Workout Sessions.

The Phase 4 refinement adds consistent navigation and responsive styling across the application, and places each domain manager's centralized exception handler after its CRUD methods.
