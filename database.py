# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 10/29/26
# File: database.py
# Description: Initialize the database

from extensions import db
from sqlalchemy import inspect


def initialize_database(app):
    # Flask resolves this relative SQLite path inside the instance folder.
    app.config.setdefault("SQLALCHEMY_DATABASE_URI", "sqlite:///strength_training.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Connect the database object to the Flask app.
    db.init_app(app)


# Add Phase 5 columns without dropping existing Phase 4 records.
def migrate_existing_schema():
    inspector = inspect(db.engine)
    if "workout_session" not in inspector.get_table_names():
        return

    workout_columns = {
        column["name"] for column in inspector.get_columns("workout_session")
    }
    additions = {
        "workout_type": "VARCHAR(20) NOT NULL DEFAULT 'other'",
        "user_id": "INTEGER REFERENCES users(user_id)",
    }
    with db.engine.begin() as connection:
        for column_name, definition in additions.items():
            if column_name not in workout_columns:
                connection.exec_driver_sql(
                    f"ALTER TABLE workout_session ADD COLUMN {column_name} {definition}"
                )
