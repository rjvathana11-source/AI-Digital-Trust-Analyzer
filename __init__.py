from flask import Flask
from pathlib import Path
def create_app():
    app=Flask(__name__)
    app.config["SECRET_KEY"]="truthlens-demo"
    app.config["UPLOAD_FOLDER"]=str(Path(app.root_path)/"static"/"uploads")
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True,exist_ok=True)
    from .routes import main
    app.register_blueprint(main)
    return app
