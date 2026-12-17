
from flask import Flask, render_template, request, jsonify, send_from_directory, \
    redirect, url_for, session, flash
from flask_cors import CORS
import os
import base64
import time
import traceback

# Import your modules
from face_generator import generate_face
from face_matcher import find_matches, FACE_REC_AVAILABLE

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "forensic-secret-key-change-me")
CORS(app)

# Configuration
GENERATED_DIR = "generated"
DATABASE_DIR = "database"

# Demo credentials — replace with DB lookup for production
VALID_USERNAME = "admin"
VALID_PASSWORD = "forensic123"

# Ensure directories exist
os.makedirs(GENERATED_DIR, exist_ok=True)
os.makedirs(DATABASE_DIR, exist_ok=True)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Login page"""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            session["forensicLogin"] = True
            return redirect(url_for("index"))
        flash("ACCESS DENIED — INVALID CREDENTIALS")
        return redirect(url_for("login"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    """Load homepage — requires login"""
    if not session.get("forensicLogin"):
        return redirect(url_for("login"))
    return render_template("index.html", ai_mode=FACE_REC_AVAILABLE)


@app.route("/save-generated", methods=["POST"])
def save_generated():
    """Save base64 image to generated folder"""
    try:
        data = request.get_json(force=True)

        if not data or "image" not in data:
            return jsonify({"error": "No image data provided"}), 400

        image_data = data["image"]

        # Remove base64 header if exists
        if "," in image_data:
            image_data = image_data.split(",")[1]

        filename = f"face_{int(time.time())}.jpg"
        filepath = os.path.join(GENERATED_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(base64.b64decode(image_data))

        return jsonify({
            "success": True,
            "filename": filename,
            "path": f"/generated/{filename}"
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/generate", methods=["POST"])
def generate():
    """Generate face using AI"""
    try:
        data = request.get_json(force=True)

        if not data or "description" not in data:
            return jsonify({"error": "No description provided"}), 400

        description = data["description"]

        print(f"[INFO] Generating face for: {description}")

        filename = generate_face(description)

        if not filename:
            return jsonify({"error": "Image generation failed"}), 500

        return jsonify({
            "success": True,
            "filename": filename,
            "path": f"/generated/{filename}"
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/match", methods=["POST"])
def match():
    """Match generated face with database"""
    try:
        data = request.get_json(force=True)

        if not data or "filename" not in data:
            return jsonify({"error": "No filename provided"}), 400

        filename = data["filename"]
        filepath = os.path.join(GENERATED_DIR, filename)

        if not os.path.exists(filepath):
            return jsonify({"error": "Generated image not found"}), 404

        print(f"[INFO] Matching file: {filepath}")

        match_found, top_matches = find_matches(filepath, threshold=0.6)

        return jsonify({
            "success": True,
            "match_found": match_found,
            "matches": top_matches
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/generated/<path:filename>')
def serve_generated(filename):
    """Serve generated images"""
    return send_from_directory(GENERATED_DIR, filename)


@app.route('/database/<path:filename>')
def serve_database(filename):
    """Serve database images"""
    return send_from_directory(DATABASE_DIR, filename)


if __name__ == "__main__":
    print("Server running at http://localhost:5000")
    print(f"Face Recognition Available: {FACE_REC_AVAILABLE}")
    app.run(debug=True, host="0.0.0.0", port=5000)

