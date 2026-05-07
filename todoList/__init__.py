import os

from flask import Flask

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    # Для того, чтобы инициализированная бд была внутри папки проекта
    app.instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')

    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'todoList.sqlite'),
    )

    os.makedirs(app.instance_path, exist_ok=True)

    from . import db
    db.init_app(app)

    from . import todoList
    app.register_blueprint(todoList.bp)
    app.add_url_rule('/', endpoint='index')

    return app
