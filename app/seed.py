import hashlib
import secrets


USERS = {
    ("admin", hashlib.sha256("12345".encode()).hexdigest()),
    ("moderator", "qwerty")
}