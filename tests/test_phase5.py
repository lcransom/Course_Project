import io
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app
from app.auth.auth_manager import AuthManager
from app.auth.models import User
from app.core.models import Exercise, WorkoutExercise
from app.equipment.models import Equipment
from app.muscle_group.models import MuscleGroup
from app.workout_session.models import WorkoutCardioEntry, WorkoutSession
from extensions import db


class PhaseFiveWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name, "fittrack-test.sqlite")
        self.photo_folder = Path(self.temp_dir.name, "photos")
        self.app = create_app(
            {
                "TESTING": True,
                "WTF_CSRF_ENABLED": False,
                "SECRET_KEY": "test-secret",
                "SQLALCHEMY_DATABASE_URI": f"sqlite:///{self.database_path}",
                "PROGRESS_PHOTO_FOLDER": str(self.photo_folder),
            }
        )
        with self.app.app_context():
            groups = {
                name: MuscleGroup(
                    name=name,
                    target_region="Test region",
                    description=f"{name} group",
                )
                for name in ("Chest", "Back", "Quadriceps")
            }
            equipment = Equipment(
                name="Barbell",
                category="Free weights",
                target_muscle_focus="Full body",
            )
            db.session.add_all([*groups.values(), equipment])
            db.session.flush()
            db.session.add_all(
                [
                    Exercise(
                        name="Bench press",
                        mechanic_type="Compound",
                        difficulty_level="Intermediate",
                        muscle_group=groups["Chest"],
                        equipment=equipment,
                    ),
                    Exercise(
                        name="Lat pulldown",
                        mechanic_type="Compound",
                        difficulty_level="Beginner",
                        muscle_group=groups["Back"],
                        equipment=equipment,
                    ),
                    Exercise(
                        name="Back squat",
                        mechanic_type="Compound",
                        difficulty_level="Intermediate",
                        muscle_group=groups["Quadriceps"],
                        equipment=equipment,
                    ),
                ]
            )
            db.session.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    @staticmethod
    def _register(client, username, email):
        return client.post(
            "/auth/register",
            data={
                "username": username,
                "email": email,
                "password": "secure-fittrack-password",
                "confirm_password": "secure-fittrack-password",
            },
        )

    @staticmethod
    def _create_workout(client, workout_type="Push"):
        return client.post(
            "/workouts/create",
            data={
                "workout_date": "2026-12-08",
                "workout_type": workout_type,
                "session_rating": "8",
                "notes": "Workout test",
            },
        )

    def test_authentication_password_hash_and_logout(self):
        response = self._register(self.client, "lifter", "lifter@example.com")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/workouts", response.location)

        with self.app.app_context():
            user = db.session.scalar(
                db.select(User).where(User.username == "lifter")
            )
            self.assertNotEqual(user.password_hash, "secure-fittrack-password")
            self.assertTrue(user.check_password("secure-fittrack-password"))
            self.assertEqual(user.role, "user")

        self.assertEqual(self.client.get("/workouts").status_code, 200)
        self.assertEqual(self.client.post("/auth/logout").status_code, 302)
        self.assertEqual(self.client.get("/workouts").status_code, 302)
        response = self.client.post(
            "/auth/login?next=https://outside.example/",
            data={
                "username": "lifter",
                "password": "secure-fittrack-password",
            },
        )
        self.assertEqual(response.location, "/workouts")

    def test_invalid_credentials_and_duplicate_account_are_user_friendly(self):
        response = self.client.post(
            "/auth/login",
            data={"username": "missing", "password": "wrong-password"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/auth/login", response.location)

        self._register(self.client, "lifter", "lifter@example.com")
        anonymous_client = self.app.test_client()
        response = self._register(
            anonymous_client, "lifter", "another@example.com"
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/auth/register", response.location)
        self.assertIn(
            b"already registered",
            anonymous_client.get(response.location).data,
        )

    def test_user_can_log_strength_and_cardio_entries(self):
        self._register(self.client, "lifter", "lifter@example.com")
        workout_response = self._create_workout(self.client)
        workout_url = workout_response.location
        self.assertEqual(workout_response.status_code, 302)

        response = self.client.post(
            f"{workout_url}/exercises",
            data={
                "exercise_id": "1",
                "sets_completed": "3",
                "reps_completed": "8",
                "weight_used": "45",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(b"3 sets", self.client.get(workout_url).data)

        with self.app.app_context():
            workout = db.session.scalar(db.select(WorkoutSession))
            entry = db.session.scalar(db.select(WorkoutExercise))
            entry_id = entry.workout_exercise_id
            self.assertEqual(workout.user.username, "lifter")
            self.assertEqual(entry.reps_completed, 8)
        self.assertEqual(
            self.client.post(
                f"{workout_url}/exercises/{entry_id}/edit",
                data={
                    "exercise_id": "1",
                    "sets_completed": "4",
                    "reps_completed": "10",
                    "weight_used": "47.5",
                },
            ).status_code,
            302,
        )
        self.assertIn(b"4 sets", self.client.get(workout_url).data)
        self.assertEqual(
            self.client.post(
                f"{workout_url}/exercises/{entry_id}/delete"
            ).status_code,
            302,
        )

        cardio_response = self._create_workout(self.client, "Cardio")
        cardio_url = cardio_response.location
        self.assertEqual(
            self.client.post(
                f"{cardio_url}/cardio",
                data={
                    "activity_name": "Treadmill run",
                    "duration_minutes": "30",
                    "distance_km": "4.2",
                    "notes": "Easy pace",
                },
            ).status_code,
            302,
        )
        self.assertIn(b"4.2 km", self.client.get(cardio_url).data)
        with self.app.app_context():
            entry = db.session.scalar(db.select(WorkoutCardioEntry))
            cardio_id = entry.cardio_entry_id
            self.assertEqual(entry.duration_minutes, 30)
        self.assertEqual(
            self.client.post(
                f"{cardio_url}/cardio/{cardio_id}/edit",
                data={
                    "activity_name": "Stationary bike",
                    "duration_minutes": "35",
                    "distance_km": "12.5",
                    "notes": "Steady effort",
                },
            ).status_code,
            302,
        )
        self.assertIn(b"35 min", self.client.get(cardio_url).data)
        self.assertEqual(
            self.client.post(f"{cardio_url}/cardio/{cardio_id}/delete").status_code,
            302,
        )

    def test_users_cannot_access_another_users_workout(self):
        self._register(self.client, "first", "first@example.com")
        workout_url = self._create_workout(self.client).location
        other_client = self.app.test_client()
        self._register(other_client, "second", "second@example.com")

        response = other_client.get(workout_url)
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"only access your own", response.data)
        self.assertEqual(
            other_client.post(f"{workout_url}/exercises").status_code, 403
        )

    def test_role_based_catalog_protection(self):
        self._register(self.client, "member", "member@example.com")
        self.assertEqual(self.client.get("/equipment").status_code, 200)
        self.assertEqual(self.client.get("/equipment/create").status_code, 403)
        self.assertEqual(self.client.get("/muscle-groups/1/edit").status_code, 403)

        with self.app.app_context():
            AuthManager.create_account(
                "admin", "admin@example.com", "secure-admin-password", role="admin"
            )
        admin_client = self.app.test_client()
        response = admin_client.post(
            "/auth/login",
            data={"username": "admin", "password": "secure-admin-password"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(admin_client.get("/equipment/create").status_code, 200)

    def test_admin_can_be_created_with_the_flask_cli(self):
        result = self.app.test_cli_runner().invoke(
            args=[
                "create-admin",
                "--username",
                "cli-admin",
                "--email",
                "cli-admin@example.com",
            ],
            input="secure-admin-password\nsecure-admin-password\n",
        )
        self.assertEqual(result.exit_code, 0, result.output)
        with self.app.app_context():
            user = db.session.scalar(
                db.select(User).where(User.username == "cli-admin")
            )
            self.assertTrue(user.is_admin)

    def test_existing_catalog_search_and_filter_still_work(self):
        response = self.client.get("/muscle-groups?search=Chest")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Chest", response.data)

        response = self.client.get(
            "/equipment?category=Free%20weights&sort_by=name&sort_order=asc"
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Barbell", response.data)

    def test_progress_photo_upload_is_private_to_its_owner(self):
        self._register(self.client, "owner", "owner@example.com")
        workout_url = self._create_workout(self.client).location
        photo_url = f"{workout_url}/photo"
        image = io.BytesIO(b"\xff\xd8\xff" + b"minimal-jpeg-fixture")
        response = self.client.post(
            photo_url,
            data={"photo": (image, "progress.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        photo_response = self.client.get(photo_url)
        self.assertEqual(photo_response.status_code, 200)
        photo_response.close()

        other_client = self.app.test_client()
        self._register(other_client, "visitor", "visitor@example.com")
        self.assertEqual(other_client.get(photo_url).status_code, 403)

        invalid = io.BytesIO(b"not-an-image")
        response = self.client.post(
            photo_url,
            data={"photo": (invalid, "progress.txt")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(b"Use a JPG", self.client.get(workout_url).data)

    def test_existing_phase_four_workout_data_is_migrated(self):
        legacy_database = Path(self.temp_dir.name, "legacy.sqlite")
        with sqlite3.connect(legacy_database) as connection:
            connection.execute(
                """
                CREATE TABLE workout_session (
                    workout_id INTEGER PRIMARY KEY,
                    workout_date DATE NOT NULL,
                    session_rating INTEGER NOT NULL,
                    notes TEXT,
                    photo_path VARCHAR(255)
                )
                """
            )
            connection.execute(
                "INSERT INTO workout_session "
                "(workout_id, workout_date, session_rating, notes) "
                "VALUES (25, '2026-10-01', 4, 'Legacy workout')"
            )
        app = create_app(
            {
                "TESTING": True,
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": f"sqlite:///{legacy_database}",
                "PROGRESS_PHOTO_FOLDER": str(self.photo_folder),
            }
        )
        client = app.test_client()
        self._register(client, "first-account", "first@example.com")
        self.assertEqual(client.get("/workouts/25/edit").status_code, 200)

        with app.app_context():
            workout = db.session.get(WorkoutSession, 25)
            self.assertEqual(workout.workout_type, "other")
            self.assertEqual(workout.notes, "Legacy workout")
            self.assertEqual(workout.user.username, "first-account")


if __name__ == "__main__":
    unittest.main()
