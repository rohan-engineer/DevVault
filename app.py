import os
from flask import Flask, render_template, jsonify
from flask_cors import CORS
from config import config_by_name
from database.connection import init_db
from routes import project_bp, member_bp, task_bp, dashboard_bp


def create_app(config_name=None):
    """
    Application factory for DevVault.
    Initializes Flask, CORS, database connection, routes, and error handlers.
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    config_class = config_by_name.get(config_name, config_by_name["default"])
    app.config.from_object(config_class)

    # Enable CORS for cross-origin frontend or Postman clients
    CORS(app)

    # Initialize MongoDB connection & indexes
    with app.app_context():
        try:
            init_db(app=app)
        except Exception as e:
            app.logger.warning(f"Database initialization notice: {e}")

    # Register API Blueprints
    app.register_blueprint(project_bp)
    app.register_blueprint(member_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(dashboard_bp)

    # HTML Frontend Page Routes
    @app.route("/", methods=["GET"])
    def dashboard_page():
        """Render Dashboard Overview page."""
        return render_template("index.html")

    @app.route("/projects", methods=["GET"])
    def projects_page():
        """Render Projects Management page."""
        return render_template("projects.html")

    @app.route("/members", methods=["GET"])
    def members_page():
        """Render Team Members Management page."""
        return render_template("members.html")

    @app.route("/tasks", methods=["GET"])
    def tasks_page():
        """Render Tasks Management page."""
        return render_template("tasks.html")

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found(error):
        # If API route, return JSON; otherwise render standard page
        return jsonify({
            "success": False,
            "error": "The requested resource was not found."
        }), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "success": False,
            "error": "Internal server error occurred."
        }), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1")
    print(f"DevVault is running at http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
