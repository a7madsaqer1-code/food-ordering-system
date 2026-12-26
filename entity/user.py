"""
user.py
-------
Entity class User: a registered Customer or Restaurant Manager.
Table: users
"""

from entity.database import getConnection


class User:
    """Represents one registered user of the system."""

    ROLE_CUSTOMER = "Customer"
    ROLE_MANAGER = "Restaurant Manager"

    def __init__(self, userId, fullName, email, passwordHash, salt, role):
        self.userId = userId
        self.fullName = fullName
        self.email = email
        self.passwordHash = passwordHash
        self.salt = salt
        self.role = role

    @staticmethod
    def fromRow(row):
        """Build a User object from a database row."""
        return User(row["user_id"], row["full_name"], row["email"],
                    row["password_hash"], row["salt"], row["role"])

    @staticmethod
    def findUserByEmail(email):
        """Return the User with this email, or None if no user has it.

        Used by AuthController in the User Login sequence (step 5).
        """
        connection = getConnection()
        try:
            row = connection.execute(
                "SELECT * FROM users WHERE email = ?",      # parameterized query
                (email.strip().lower(),)).fetchone()
        finally:
            connection.close()
        return User.fromRow(row) if row else None

    @staticmethod
    def insertUser(fullName, email, passwordHash, salt, role):
        """Insert a new user and return its id (used to seed the database)."""
        connection = getConnection()
        try:
            cursor = connection.execute(
                "INSERT INTO users (full_name, email, password_hash, salt, role) "
                "VALUES (?, ?, ?, ?, ?)",
                (fullName, email.strip().lower(), passwordHash, salt, role))
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()
