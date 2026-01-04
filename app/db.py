import json
import datetime
import logging
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, DECIMAL,
    ForeignKey, JSON, func, text, case
)
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session

# --- Database Config ---
DB_USER = "user"
DB_PASSWORD = "root"
DB_HOST = "127.0.0.1"
DB_PORT = 3307
DB_DATABASE = "RunSQL"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}?charset=utf8mb4"
engine = create_engine(DATABASE_URL, pool_size=10, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ],
)
logger = logging.getLogger(__name__)

# --- Models ---
class SQLStore(Base):
    __tablename__ = "sql_store"
    id = Column(Integer, primary_key=True, index=True)
    sql_statement = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    statuses = relationship("SQLStoreStatus", back_populates="sql_store")

class SQLStoreStatus(Base):
    __tablename__ = "sql_store_status"
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sql_store.id"), nullable=False)
    execute_id = Column(String(36), unique=True, nullable=False)
    status = Column(String(50), nullable=False)
    output = Column(Text)
    execution_time = Column(DECIMAL(10, 4))
    request = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    sql_store = relationship("SQLStore", back_populates="statuses")

# --- DB Session Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- CRUD Operations ---
def read_sql_by_id(db: Session, sql_id: int) -> Optional[str]:
    logger.info(f"Reading SQL statement for ID: {sql_id}")
    try:
        record = db.query(SQLStore).filter(SQLStore.id == sql_id).first()
        if record:
            logger.info(f"Read SQL ID {sql_id} successfully.")
            return record.sql_statement
        logger.warning(f"SQL ID {sql_id} not found.")
        return None
    except Exception as e:
        logger.exception(f"Error reading SQL ID {sql_id}: {e}")
        return None

def save_execution_status(
    db: Session,
    source_id: int,
    execute_id: str,
    status: str,
    output: Any,
    execution_time: float,
    request_info: Optional[Dict[str, Any]] = None,
) -> bool:
    logger.info(f"Saving execution status for execute_id: {execute_id} with status: {status}")
    try:
        new_status = SQLStoreStatus(
            source_id=source_id,
            execute_id=execute_id,
            status=status,
            output=json.dumps(output, default=str),
            execution_time=execution_time,
            request=request_info or {},
        )
        db.add(new_status)
        db.commit()
        db.refresh(new_status)
        logger.info(f"Saved execution status: {execute_id} ({status})")
        return True
    except Exception as e:
        db.rollback()
        logger.exception(f"Error saving execution status for execute_id {execute_id}: {e}")
        return False

def get_execution_status(db: Session, execute_id: str) -> Optional[Dict[str, Any]]:
    logger.info(f"Getting execution status for execute_id: {execute_id}")
    try:
        record = db.query(SQLStoreStatus).filter(SQLStoreStatus.execute_id == execute_id).first()
        if record:
            try:
                output = json.loads(record.output) if record.output else {}
            except Exception:
                output = record.output
            return {
                "source_id": record.source_id,
                "execute_id": record.execute_id,
                "status": record.status,
                "output": output,
                "execution_time": float(record.execution_time or 0),
                "created_at": record.created_at.isoformat(),
                "request": record.request or {},
            }
        logger.warning(f"Execute ID {execute_id} not found.")
        return None
    except Exception as e:
        logger.exception(f"Error getting execution status for execute_id {execute_id}: {e}")
        return None

def get_execution_summary(db: Session) -> Dict[str, int]:
    logger.info("Retrieving execution summary")
    try:
        totals = db.query(
            func.count(SQLStoreStatus.id).label("total_executions"),
            func.sum(case((SQLStoreStatus.status == "SUCCESS", 1), else_=0)).label("successful_runs"),
            func.sum(case((SQLStoreStatus.status == "FAILED", 1), else_=0)).label("failed_runs"),
        ).one()

        summary = {
            "total_executions": int(totals.total_executions or 0),
            "SUCCESS": int(totals.successful_runs or 0),
            "FAILED": int(totals.failed_runs or 0),
        }
        logger.info(f"Execution Summary Retrieved: {summary}")
        return summary

    except Exception as e:
        logger.exception(f"Error fetching execution summary: {e}")
        return {"total_executions": 0, "SUCCESS": 0, "FAILED": 0}

def get_all_sql_ids(db: Session, limit: int = 10, offset: int = 0) -> Tuple[int, List[int]]:
    logger.info(f"Getting all SQL IDs with limit={limit} and offset={offset}")
    try:
        total = db.query(func.count(SQLStore.id)).scalar()
        ids = (
            db.query(SQLStore.id)
            .order_by(SQLStore.id.asc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return total or 0, [id_[0] for id_ in ids]
    except Exception as e:
        logger.exception(f"Error getting all SQL IDs: {e}")
        return 0, []

def execute_sql(db: Session, sql_statement: str):
    logger.info("Executing SQL statement")
    try:
        stmt = text(sql_statement)
        result = db.execute(stmt)
        if result.returns_rows:
            rows = result.fetchall()
            columns = list(result.keys())
            data = [dict(zip(columns, row)) for row in rows]
            logger.info(f"SQL executed successfully, rows returned: {len(data)}")
            return True, data, columns
        else:
            db.commit()
            logger.info(f"SQL executed successfully, rows affected: {result.rowcount}")
            return True, f"Successfully executed rows affected: {result.rowcount}", None
    except Exception as e:
        db.rollback()
        logger.exception(f"SQL execution error: {e}")
        return False, str(e), None
