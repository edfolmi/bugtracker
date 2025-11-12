import os
from dotenv import load_dotenv

from flask import Flask
from .extensions import db, migrate, jwt, ma
from .config import config

from .routes.auth import auth_bp
from .routes.main import main_bp
from .routes.bugs import bugs_bp


def create_app(config_name=None):
    basedir = os.path.abspath(os.path.dirname(__file__))
    load_dotenv(os.path.join(basedir, '..', '.env'))
    
    app = Flask(__name__)
    
    config_name = config_name or os.getenv('FLASK_CONFIG', 'development')
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    ma.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(bugs_bp)

    return app
