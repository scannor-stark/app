from flask import Flask, jsonify, render_template
from flask_cors import CORS
import os

def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )

    CORS(app)

    # ===============================
    # REGISTRO DE BLUEPRINTS API
    # ===============================

    from app.get.api_get import api_get_bp
    app.register_blueprint(api_get_bp, url_prefix='/api')

    # ===============================
    # FRONTEND
    # ===============================

    @app.route('/')
    def login():
        return render_template('login.html')

    @app.route('/menu.html')
    def menu():
        return render_template('menu.html')

    @app.route('/facturas.html')
    def facturas():
        return render_template('facturas.html')

    # ===============================
    # DEBUG
    # ===============================

    @app.route('/_debug/routes')
    def debug_routes():
        return jsonify([str(r) for r in app.url_map.iter_rules()])

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
