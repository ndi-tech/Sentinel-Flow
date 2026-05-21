# PostgreSQL Configuration for SentinelFlow
# Database connection settings

DATABASE_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "sentinelflow",
    "user": "postgres",
    "password": "sentinel123",
    "ssl_mode": "disable"
}

# Connection string for SQLAlchemy
DATABASE_URL = f"postgresql://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
