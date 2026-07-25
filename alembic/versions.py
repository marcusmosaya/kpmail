from alembic.script import ScriptDirectory
from alembic.config import Config
import os

config = Config(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "alembic.ini"))
script = ScriptDirectory.from_config(config)

for dirpath, dirnames, filenames in os.walk(script.dir):
    for filename in filenames:
        if filename.endswith(".py") and filename != "__init__.py":
            print(os.path.join(dirpath, filename))