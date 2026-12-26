"""
auth_controller.py
------------------
Control class AuthController: checks the email and password of a user and
keeps the list of active sessions (User Login use case, Section 2.3.1).
"""

import hashlib
import hmac
import secrets
import threading

from entity.user import User


class AuthController:
    """Authenticates users and manages their sessions."""

    HASH_ITERATIONS = 100_000

    def __init__(self):
        # sessionId -> {"userId", "fullName", "role"}; kept in memory.
        self.sessions = {}
        self._lock = threading.Lock()

    # ---------- password hashing ----------
    @staticmethod
    def hashPassword(password, salt):
        """Return the salted PBKDF2-SHA256 hash of a password as hex text."""
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                     bytes.fromhex(salt), AuthController.HASH_ITERATIONS)
        return digest.hex()

    @staticmethod
    def createSalt():
        """Return a new random 16-byte salt as hex text."""
        return secrets.token_hex(16)

    # ---------- User Login sequence ----------
    def authenticateUser(self, email, password):
        """Check the credentials (sequence step 4).

        Returns {"success": True, "sessionId", "role", "fullName"} on success
        (loginSuccess, step 8) or {"success": False, "message"} on failure.
        """
        email = (email or "").strip()
        password = password or ""
        if email == "" or password == "":                  # Alternative flow 1
            return {"success": False, "message": "Email and password are required"}

        userRecord = User.findUserByEmail(email)            # steps 5-6
        if userRecord is None or not self.verifyPassword(password, userRecord):
            return {"success": False, "message": "Invalid email or password"}  # Alt. flow 2

        sessionId = self.createSession(userRecord)
        return {"success": True, "sessionId": sessionId,
                "role": userRecord.role, "fullName": userRecord.fullName}

    def verifyPassword(self, password, userRecord):
        """Compare the entered password with the stored hash (step 7)."""
        enteredHash = self.hashPassword(password, userRecord.salt)
        return hmac.compare_digest(enteredHash, userRecord.passwordHash)

    # ---------- sessions ----------
    def createSession(self, userRecord):
        """Create a random session id for the logged-in user and store it."""
        sessionId = secrets.token_urlsafe(32)
        with self._lock:
            self.sessions[sessionId] = {"userId": userRecord.userId,
                                        "fullName": userRecord.fullName,
                                        "role": userRecord.role}
        return sessionId

    def getSessionUser(self, sessionId):
        """Return the user data of a session, or None if it is not valid."""
        with self._lock:
            return self.sessions.get(sessionId)

    def logout(self, sessionId):
        """Remove the session so the user is logged out."""
        with self._lock:
            self.sessions.pop(sessionId, None)
