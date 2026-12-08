# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 10/29/26
# File: extensions.py
# Description: define extensions
from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# This database object is shared by the app and model files.
db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
