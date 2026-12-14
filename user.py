import hashlib

class Pharmacist:
    """Represents an authorized pharmacist user with SHA-256 password authentication."""

    def __init__(self, user_id, name, username, password_hash):
        self.user_id = user_id
        self.name = name
        self.username = username
        self.password_hash = password_hash
        self.is_logged_in = False

    @staticmethod
    def hash_password(plain_password):
        """Returns a SHA-256 hex digest of the given plain password."""
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()

    def login(self, username, plain_password):
        """Verifies username and hashed password; sets login state to True if valid."""
        if (
            self.username == username
            and self.password_hash == self.hash_password(plain_password)
        ):
            self.is_logged_in = True
            return True
        return False

    def logout(self):
        """Logs out the current pharmacist."""
        self.is_logged_in = False

    def to_dict(self):
        """Serializes Pharmacist details for JSON storage."""
        return {
            "userId": self.user_id,
            "name": self.name,
            "username": self.username,
            "passwordHash": self.password_hash,
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstructs a Pharmacist object from a JSON dictionary."""
        return cls(
            data["userId"],
            data["name"],
            data["username"],
            data["passwordHash"],
        )

if __name__ == "__main__":
    p = Pharmacist(1, "Head Pharmacist", "admin", Pharmacist.hash_password("admin123"))
    print("Wrong password check:", p.login("admin", "wrongpass"))
    print("Valid password check:", p.login("admin", "admin123"))
