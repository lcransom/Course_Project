# FitTrack Workout Tracker

FitTrack is a Flask and SQLite application for tracking workout sessions, gym equipment, muscle groups, and their related exercises. It uses Flask-SQLAlchemy ORM models, domain Blueprints, route modules, managers, controllers, WTForms, and Jinja templates.

## Phase 1: Project proposal and database design

The team proposed FitTrack as a way for students, gym-goers, and people who train independently to keep workout records and progress information organized. The proposal described the problem of workout notes, exercise details, and progress photos being scattered across different places. It outlined a Flask and SQLite application and planned a dashboard, exercise catalog, workout logger, and workout history.

The Phase 1 database design has five related tables: `muscle_group`, `equipment`, `exercise`, `workout_session`, and `workout_exercise`. Exercises connect to a muscle group and equipment. `workout_exercise` connects workout sessions and exercises and stores sets, reps, and weight. The project includes an ER diagram and sample data; the Phase 1 documentation reports 54 records across the five tables.

## Phase 2: Flask application and MVC structure

Phase 2 built the initial application using Flask, Flask-SQLAlchemy, and the SQLite database. It organized the app into domain packages and added models, managers, controller classes, Blueprints, separate route modules, templates, and domain-specific exceptions. The application displays muscle groups, equipment, and workout sessions on separate pages. Database read errors are rolled back and handled centrally with user-friendly error feedback. The project includes `requirements.txt`, the Phase 1 proposal, and Phase 2 documentation.

## Requirements

- Python 3.10 or newer
- Packages listed in `requirements.txt`

## Run the application

1. From the project root, create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, activate it with `.venv\Scripts\activate`.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```
3. Start the application from the project root:

   ```bash
   python app.py
   ```
4. Open the local address printed in the terminal. The home page links to the application's list pages.

The application uses `instance/strength_training.db`. The included database contains sample records. The application will create any missing tables when it starts and will not remove existing data.

## Pages

- `/muscle-groups` — muscle group records
- `/equipment` — equipment records
- `/workouts` — workout session records

## Create, update, and delete

The Muscle Groups and Equipment pages support creating, editing, and deleting records. Their forms use Flask-WTF validation and CSRF protection. Successful changes display a confirmation message, and missing records are handled with a not-found response.

- **Muscle Groups:** Use the create, edit, and delete links on `/muscle-groups`. A delete confirmation page is shown before the POST request removes a record.
- **Equipment:** Use **Add New Equipment** or the Edit/Delete links on `/equipment`. A confirmation page is shown before deletion. Equipment assigned to one or more exercises cannot be deleted; the page explains that the exercise references must be removed or changed first.
- **Workout Sessions:** The current `/workouts` page displays session records. Workout Session create, edit, and delete features are not yet present in this project copy.

Create, update, and delete operations use SQLAlchemy ORM methods in the domain manager. Database failures trigger rollback and are handled through the application's custom error handling.

### Equipment filtering and sorting

The Equipment page form submits filter and sort choices as URL query parameters. For example:

```text
/equipment?category=Free%20weights&sort_by=name&sort_order=asc&limit=5
```

`category` is optional. `sort_by` can be `name`, `category`, or `target_muscle_focus`; `sort_order` can be `asc` or `desc`; and `limit` must be a positive whole number. Invalid sort choices or limits display a validation message.

### Muscle group search

Search muscle group names, target regions, and descriptions with one or more words. All search terms must match, although each term may match a different field. For example:

```text
/muscle-groups?search=upper%20body
```

## Project structure

```text
app/
  core/models.py          Exercise and WorkoutExercise models
  equipment/              equipment model, manager, controller, routes, forms, and templates
  muscle_group/           muscle group model, manager, controller, routes, forms, and templates
  workout_session/        workout session model, manager, controller, routes, and template
  static/                 shared CSS stylesheets
  templates/              home and shared error pages
database.py               SQLite connection setup
extensions.py             shared SQLAlchemy instance
app.py                    application entry point
instance/
  strength_training.db    SQLite database with sample records
requirements.txt          pinned Python dependencies
```

## Database tables

The five SQLAlchemy models map to `muscle_group`, `equipment`, `exercise`, `workout_session`, and `workout_exercise`. `MuscleGroup` and `Equipment` are in their respective domain packages, `WorkoutSession` is in the workout-session package, and the shared `Exercise` and `WorkoutExercise` models are in `app/core/models.py`. ORM relationships connect muscle groups to exercises, equipment to exercises, and workout sessions to their exercises. The `workout_exercise` association table stores sets, reps, and weight.

## Phase 3: Advanced queries and related data

Phase 3 builds on the existing FitTrack application by adding search, filtering, sorting, result limits, and related-data displays.

- **Equipment filtering, sorting, and limits:** On `/equipment`, users can filter equipment by category, sort by name, category, or target muscle focus in ascending or descending order, and set a maximum number of results. The controller validates that a result limit is a positive whole number.
- **Multi-term muscle group search:** On `/muscle-groups`, users can search muscle group names, target regions, and descriptions. Every entered term must match, while each term may match any of those three fields. The page includes search, clear, and no-results feedback.
- **Related exercises and equipment:** The Muscle Groups page displays exercises associated with each muscle group, including mechanic type, difficulty level, and equipment name and category. It accesses the SQLAlchemy relationships from MuscleGroup to Exercise and from Exercise to Equipment. Muscle groups without exercises display a message.
- **Workout sessions:** The `/workouts` page displays sessions by date, rating, and notes, with the newest sessions first.
- **Error handling:** Database query errors are rolled back and handled by the application's central error handler, which displays a user-friendly error page.

These updates extend the Phase 1 database design and Phase 2 Flask application structure. Search and relationship loading are implemented in `app/muscle_group/muscle_group_manager.py`; the Muscle Groups page displays related exercises and equipment through ORM relationship attributes. Styles for the Muscle Groups page are served from `app/static/muscle_group.css`. Domain-specific data exceptions are handled by the central application error handler in `app/__init__.py`.

## Phase 4: Altering data

Phase 4 adds form-based create, update, and delete operations for the Muscle Group and Equipment domains.

- **Muscle Groups:** Create and edit forms validate required fields. The manager adds, updates, fetches, and deletes records with SQLAlchemy ORM operations. Deletion uses a confirmation page and POST request.
- **Equipment:** Create and edit forms validate required fields and model length limits. The manager uses ORM operations for create, fetch, update, and delete. Existing category filtering, sorting, and result limits remain available.
- **Exception handling:** Managers roll back failed database operations, missing records receive not-found responses, and Equipment deletion is prevented when an Exercise still references that equipment. User-facing flash messages describe validation failures and prevented deletes.
- **Workout Sessions:** CRUD is not yet implemented in this project copy; the domain currently provides its list page.

When Workout Session CRUD is integrated, update this section to document its form fields, relationships, and deletion behavior.
