"""Exercise bcrypt login without application credentials or a server database."""

import unittest

import bcrypt
from flask import Flask
from flask_security import RoleMixin, Security, SQLAlchemyUserDatastore, UserMixin
from flask_security.utils import get_hmac
from flask_sqlalchemy import SQLAlchemy


class PasswordBackendTest(unittest.TestCase):
    def test_login_with_existing_bcrypt_password(self):
        app = Flask(__name__)
        app.config.update(
            TESTING=True,
            SECRET_KEY="test-only-key",
            SECURITY_PASSWORD_SALT="test-only-salt",
            SECURITY_PASSWORD_HASH="bcrypt",
            SQLALCHEMY_DATABASE_URI="sqlite://",
            WTF_CSRF_ENABLED=False,
        )
        db = SQLAlchemy(app)
        roles_users = db.Table(
            "roles_users",
            db.Column("user_id", db.Integer, db.ForeignKey("user.id")),
            db.Column("role_id", db.Integer, db.ForeignKey("role.id")),
        )

        class Role(db.Model, RoleMixin):
            id = db.Column(db.Integer, primary_key=True)
            name = db.Column(db.String(80), unique=True)

        class User(db.Model, UserMixin):
            id = db.Column(db.Integer, primary_key=True)
            email = db.Column(db.String(255), unique=True)
            password = db.Column(db.String(255))
            active = db.Column(db.Boolean)
            fs_uniquifier = db.Column(db.String(64), unique=True)
            roles = db.relationship(Role, secondary=roles_users)

        datastore = SQLAlchemyUserDatastore(db, User, Role)
        Security(app, datastore)

        with app.app_context():
            db.create_all()
            password = "test-only-password"
            # Seed an existing hash independently of Passlib's hashing path.
            stored_hash = bcrypt.hashpw(
                get_hmac(password)[:72], bcrypt.gensalt(rounds=4)
            ).decode("ascii")
            datastore.create_user(
                email="test@example.com", password=stored_hash, active=True
            )
            db.session.commit()

        with app.test_client() as client:
            rejected = client.post(
                "/login",
                data={"email": "test@example.com", "password": "wrong-password"},
            )
            self.assertEqual(rejected.status_code, 200)
            with client.session_transaction() as session:
                self.assertNotIn("_user_id", session)

            accepted = client.post(
                "/login", data={"email": "test@example.com", "password": password}
            )
            self.assertEqual(accepted.status_code, 302)
            with client.session_transaction() as session:
                self.assertIn("_user_id", session)


if __name__ == "__main__":
    unittest.main()
