from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_caching import Cache
from flask_mail import Mail

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()
cache = Cache()
mail = Mail()
