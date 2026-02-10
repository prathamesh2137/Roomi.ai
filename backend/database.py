"""
RoomiAI CHIS - Database Connection (PostgreSQL or SQLite)
Cognitive Housing Intelligence System
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool, StaticPool
from contextlib import contextmanager
from models import Base

# PostgreSQL or SQLite (default: SQLite so app runs without external DB)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./roomiai.db"
)

_connect_args = {}
_engine_kwargs = {
    "echo": os.getenv("SQL_ECHO", "false").lower() == "true",
}
if DATABASE_URL.startswith("sqlite"):
    _connect_args["check_same_thread"] = False
    _engine_kwargs["connect_args"] = _connect_args
    _engine_kwargs["poolclass"] = StaticPool
else:
    _engine_kwargs["connect_args"] = _connect_args
    _engine_kwargs["poolclass"] = QueuePool
    _engine_kwargs["pool_size"] = 10
    _engine_kwargs["max_overflow"] = 20

engine = create_engine(DATABASE_URL, **_engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    """Create all tables. Use Alembic in production for migrations."""
    Base.metadata.create_all(bind=engine)
    # One-time: add new columns to roommates if missing (existing DBs)
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            # Add columns to roommates table
            cols_sqlite = [
                ("has_room", "BOOLEAN DEFAULT 0"),
                ("room_address", "VARCHAR(500)"),
                ("room_rent", "FLOAT"),
                ("room_type", "VARCHAR(50)"),
                ("room_amenities", "JSON"),
                ("room_description", "TEXT"),
            ]
            for col, typ in cols_sqlite:
                try:
                    if DATABASE_URL.startswith("sqlite"):
                        conn.execute(text(f"ALTER TABLE roommates ADD COLUMN {col} {typ}"))
                    else:
                        conn.execute(text(f"ALTER TABLE roommates ADD COLUMN IF NOT EXISTS {col} {typ}"))
                except Exception:
                    pass
            
            # Add conversation_id column to messages table if missing
            try:
                # Check if column exists first (SQLite doesn't support IF NOT EXISTS for ALTER TABLE ADD COLUMN)
                if DATABASE_URL.startswith("sqlite"):
                    # Try to add the column - will fail if it exists, which is fine
                    try:
                        conn.execute(text("ALTER TABLE messages ADD COLUMN conversation_id VARCHAR(255)"))
                    except Exception:
                        pass  # Column already exists
                else:
                    conn.execute(text("ALTER TABLE messages ADD COLUMN IF NOT EXISTS conversation_id VARCHAR(255)"))
            except Exception:
                pass  # Column already exists or table doesn't exist yet
            
            # Create index on conversation_id if it doesn't exist
            try:
                if DATABASE_URL.startswith("sqlite"):
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_messages_conversation_id ON messages(conversation_id)"))
                else:
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_messages_conversation_id ON messages(conversation_id)"))
            except Exception:
                pass
            
            # Fix roommate_id nullability in messages table (SQLite doesn't support ALTER COLUMN)
            # Recreate table with correct schema if needed
            try:
                if DATABASE_URL.startswith("sqlite"):
                    # Check if we need to fix the schema
                    result = conn.execute(text("PRAGMA table_info(messages)"))
                    columns = result.fetchall()
                    roommate_col = next((c for c in columns if c[1] == 'roommate_id'), None)
                    
                    # If roommate_id exists and is NOT NULL, we need to recreate the table
                    if roommate_col and roommate_col[3] == 1:  # 3rd element is notnull flag (1 = NOT NULL)
                        # Create backup table with correct schema
                        conn.execute(text("""
                            CREATE TABLE messages_new (
                                id VARCHAR(255) PRIMARY KEY,
                                conversation_id VARCHAR(255),
                                sender_id VARCHAR(255) NOT NULL,
                                receiver_id VARCHAR(255) NOT NULL,
                                roommate_id VARCHAR(255),
                                vibe_score REAL,
                                message TEXT NOT NULL,
                                status VARCHAR(50) DEFAULT 'sent',
                                read_at DATETIME,
                                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                                FOREIGN KEY(sender_id) REFERENCES users(id),
                                FOREIGN KEY(receiver_id) REFERENCES users(id),
                                FOREIGN KEY(roommate_id) REFERENCES roommates(id)
                            )
                        """))
                        
                        # Copy data
                        conn.execute(text("""
                            INSERT INTO messages_new 
                            (id, conversation_id, sender_id, receiver_id, roommate_id, vibe_score, message, status, read_at, created_at)
                            SELECT id, conversation_id, sender_id, receiver_id, roommate_id, vibe_score, message, status, read_at, created_at
                            FROM messages
                        """))
                        
                        # Drop old table and rename new one
                        conn.execute(text("DROP TABLE messages"))
                        conn.execute(text("ALTER TABLE messages_new RENAME TO messages"))
                        
                        # Recreate indexes
                        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_messages_conversation_id ON messages(conversation_id)"))
                        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_messages_sender_id ON messages(sender_id)"))
                        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_messages_receiver_id ON messages(receiver_id)"))
            except Exception as e:
                # If table doesn't exist or migration fails, Base.metadata.create_all will handle it
                pass
            
            conn.commit()
    except Exception:
        pass