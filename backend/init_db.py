import os
import psycopg2
from dotenv import load_dotenv

# Load the database URL from the .env file
load_dotenv()
db_url = os.getenv("DATABASE_URL")

# Get the absolute path to the database folder
current_dir = os.path.dirname(os.path.abspath(__file__))
db_folder = os.path.join(current_dir, "..", "database")

def run_sql_file(filename):
    file_path = os.path.join(db_folder, filename)
    
    # Read the SQL file
    with open(file_path, "r", encoding="utf-8") as file:
        sql_commands = file.read()

    try:
        # Connect to Neon
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        
        # Execute the SQL commands
        cursor.execute(sql_commands)
        
        # Commit the changes to the database
        conn.commit()
        print(f"✅ Successfully executed: {filename}")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error executing {filename}: {e}")

if __name__ == "__main__":
    print("Initializing Flux-Engine Database on AWS/Neon...\n")
    
    # 1. Create the tables
    run_sql_file("schema.sql")
    
    # 2. Insert the sample data
    run_sql_file("seed.sql")
    
    print("\nDatabase initialization complete!")