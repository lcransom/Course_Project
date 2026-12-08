# Authors: Levi Ransom, Roger Major, Rithik Saini

from flask_login import UserMixin

from extensions import bcrypt, db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(40), nullable=False, unique=True)
    email = db.Column(db.String(254), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")

    workout_sessions = db.relationship("WorkoutSession", back_populates="user")

    def get_id(self):
        return str(self.user_id)

    @property
    def is_admin(self):
        return self.role == "admin"

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        if not self.password_hash.startswith("$2"):
            return False
        return bcrypt.check_password_hash(self.password_hash, password)
