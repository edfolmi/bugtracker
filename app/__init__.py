import os
from dotenv import load_dotenv

from flask import Flask
from .extensions import db
from .extensions import migrate
from .config import config


def create_app(config_name=None):    
    basedir = os.path.abspath(os.path.dirname(__file__))
    load_dotenv(os.path.join(basedir, '..', '.env'))
    
    app = Flask(__name__)
    
    config_name = config_name or os.getenv('FLASK_CONFIG', 'development')
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    return app
