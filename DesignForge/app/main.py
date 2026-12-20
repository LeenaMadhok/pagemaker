from app.database.connection import init_db
from app.database import models


if __name__ == "__main__":
    init_db()
    print("DesignForge database initialized successfully!")