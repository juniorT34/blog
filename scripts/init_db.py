"""Initialize database with initial migration."""
import subprocess
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

def main():
    """Run initial database setup."""
    print("Setting up database...")
    
    # Create initial migration
    print("Creating initial migration...")
    result = subprocess.run(
        ["alembic", "revision", "--autogenerate", "-m", "Initial migration"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"Error creating migration: {result.stderr}")
        return 1
    
    print(result.stdout)
    
    # Apply migrations
    print("Applying migrations...")
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"Error applying migrations: {result.stderr}")
        return 1
    
    print(result.stdout)
    print("Database setup complete!")
    return 0

if __name__ == "__main__":
    sys.exit(main())

