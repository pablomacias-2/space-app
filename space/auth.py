"""Sign-in: verify the Firebase ID token from the browser, then keep the user in a Flask session."""

from functools import wraps

from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from space.firebase import get_db
from space.users import get_or_create_profile

auth_bp = Blueprint("auth", __name__)


def verify_token(id_token: str, project_id: str) -> dict:
    """Check a Firebase ID token and return its claims (uid and email)."""
    from firebase_admin import auth as fb_auth

    from space.firebase import get_app

    return fb_auth.verify_id_token(id_token, app=get_app(project_id))


def login_required(view):
    """Send signed-out visitors to the sign-in page."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if "uid" not in session:
            return redirect(url_for("auth.signin"))
        return view(*args, **kwargs)

    return wrapped


@auth_bp.get("/signin")
def signin():
    """Show the sign-in page, or go straight to Today if already signed in."""
    if "uid" in session:
        return redirect(url_for("tasks.today"))
    return render_template(
        "signin.html",
        firebase_config=current_app.config["FIREBASE_WEB_CONFIG"],
        auth_emulator_host=current_app.config["AUTH_EMULATOR_HOST"],
    )


@auth_bp.post("/session")
def create_session():
    """Exchange a Firebase ID token for a signed-in Flask session."""
    data = request.get_json(silent=True) or {}
    id_token = data.get("idToken")
    if not id_token:
        return jsonify(error="Missing idToken"), 400

    project_id = current_app.config["FIREBASE_PROJECT_ID"]
    try:
        claims = verify_token(id_token, project_id)
    except Exception:  # any verification failure means the token can't be trusted
        return jsonify(error="Invalid or expired sign in"), 401

    uid = claims["uid"]
    email = claims.get("email", "")
    get_or_create_profile(get_db(project_id), uid, email)

    # Start a fresh session (prevents session fixation); "Keep me signed in" makes it last
    session.clear()
    session.permanent = bool(data.get("remember"))
    session["uid"] = uid
    session["email"] = email
    return jsonify(redirect=url_for("tasks.today"))


@auth_bp.post("/signout")
def signout():
    """End the session and return to the sign-in page."""
    session.clear()
    return redirect(url_for("auth.signin"))
