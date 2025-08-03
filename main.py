import os
import pymysql
import yaml
from fastapi import FastAPI
from mangum import Mangum

app = FastAPI()

def load_config():
    """Loads the appropriate configuration file based on the ENV variable."""
    env = os.environ.get("ENV", "dev")  # Default to 'dev' if not set
    config_path = f"config/{env}.yaml"
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config.get("database", {})

db_config = load_config()

def get_db_connection():
    """Establishes a connection to the MySQL database."""
    try:
        connection = pymysql.connect(
            host=db_config.get("host"),
            user=db_config.get("user"),
            password=db_config.get("password"),
            database=db_config.get("name"),
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except pymysql.MySQLError as e:
        print(f"Error connecting to MySQL: {e}")
        return None

@app.get("/")
def read_root():
    """
    Connects to the database, fetches one record from the 'items' table,
    and returns it.
    """
    connection = get_db_connection()
    if connection is None:
        return {"error": "Database connection failed"}

    try:
        with connection.cursor() as cursor:
            # Create a table and insert some data for demonstration if it doesn't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL
                )
            """)
            cursor.execute("SELECT COUNT(*) as count FROM items")
            if cursor.fetchone()['count'] == 0:
                cursor.execute("INSERT INTO items (name) VALUES ('My first item')")
                connection.commit()


            sql = "SELECT * FROM items LIMIT 1"
            cursor.execute(sql)
            result = cursor.fetchone()
            return result if result else {"message": "No items found"}
    except pymysql.MySQLError as e:
        print(f"Error executing query: {e}")
        return {"error": "Failed to execute query"}
    finally:
        if connection:
            connection.close()

handler = Mangum(app)