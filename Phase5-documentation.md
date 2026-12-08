# FitTrack Phase 5 Documentation

## Application features

FitTrack now supports regular-user registration, login, and logout through Flask-Login. Passwords are hashed with Werkzeug scrypt. User IDs and roles are kept in the signed Flask session; session cookies are HTTP-only and same-site. Production deployments must set a strong `SECRET_KEY`.

Regular users can create and manage their own workout sessions. Each session has a date, type (Push, Pull, Legs, or Cardio), rating, and optional notes. Strength sessions support individual exercise entries with sets, reps completed, and weight. Cardio sessions support individual activities with duration, optional distance, and notes. Owners can edit and remove entries and upload one optional progress photo.

Workout records and photos are restricted to their owner. Administrators can view all workout sessions and manage shared equipment and muscle-group records. New public registrations always receive the regular-user role. An administrator account is created separately through the Flask CLI command documented in `README.md`.

## MVC and database design

- **Models:** `User`, `WorkoutSession`, `WorkoutExercise`, `WorkoutCardioEntry`, `Exercise`, `Equipment`, and `MuscleGroup` represent persisted application data.
- **Views:** Shared Jinja templates live under `app/templates` and the domain template folders. `base.html` supplies the common navigation, flash messages, and styling.
- **Controllers:** Authentication and workout controllers validate forms, coordinate requests, and return templates or redirects.
- **Managers:** Authentication and domain managers perform ORM reads/writes, enforce record ownership where needed, and roll back failed database transactions.
- **Routes:** Authentication, workout, equipment, and muscle-group URLs are registered with Flask Blueprints.

The startup migration adds the workout type and owner columns without dropping Phase 4 workout rows. The first account created in a database is assigned any legacy unowned sample sessions.

## Security and exception handling

Registration creates regular accounts only; admin creation is a separate CLI operation. Passwords are never stored in plaintext. Login-required routes protect workout access, manager ownership checks prevent cross-account access, and admin checks protect shared catalog changes. Flask-WTF CSRF protection applies to state-changing forms. Progress photos are signature-checked, limited to 4 MB, stored outside the public static directory, and served only after an ownership check. Authentication and authorization errors use centralized handlers with user-facing feedback.

## Verification

Focused automated tests are in `tests/test_phase5.py`. Run them from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover password hashing and login state, workout ownership, strength and cardio entry creation/editing/removal, photo upload and access control, admin-only catalog routes, and preserving existing Phase 4 workout data during migration. The existing list filtering, sorting, and search routes remain in place.

## Phase 4 retrospective

The Phase 4 feedback requested that manager exception handlers be placed at the bottom of their files and that the application have consistent navigation and professional styling. Those corrections are included in the Phase 4 baseline and retained in this submission.

- Points deducted in Phase 4: **[complete from grading feedback]**
- Retrospective review requested: **[complete in Canvas submission comments]**

## Team contributions

Complete this section with each member's actual contributions for the Phase 5 Discussion and final submission. Do not claim work that a member did not perform.

| Team member | Phase 5 contribution |
|---|---|
| [Name] | [Feature(s), files/layers, testing, and collaboration] |
| [Name] | [Feature(s), files/layers, testing, and collaboration] |
| [Name] | [Feature(s), files/layers, testing, and collaboration] |
