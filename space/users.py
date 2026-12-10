"""User profiles stored at users/{uid} in Firestore."""

from space import clock

# Starting settings for new accounts (the Settings page is not built yet)
DEFAULT_SETTINGS = {"theme": "light", "text_size": "medium", "font": "default"}


def get_or_create_profile(db, uid: str, email: str) -> dict:
    """Return the user's profile, creating it on first sign in."""
    ref = db.collection("users").document(uid)
    snapshot = ref.get()
    if snapshot.exists:
        return snapshot.to_dict()

    profile = {
        "email": email,
        "created_at": clock.now(),
        "settings": dict(DEFAULT_SETTINGS),
    }
    ref.set(profile)
    return profile
