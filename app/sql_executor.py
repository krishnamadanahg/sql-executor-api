import uuid
import time
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.db import read_sql_by_id, save_execution_status, execute_sql
import logging

logger = logging.getLogger(__name__)

def execute_sql_statement(sql_id: int, request_info: Dict[str, Any], db: Session) -> Dict[str, Any]:
    logger.info(f"Starting execution for SQL ID: {sql_id}")
    sql_statement = read_sql_by_id(db, sql_id)
    if not sql_statement:
        logger.error(f"SQL ID {sql_id} not found.")
        return {"status": "FAILED", "message": f"SQL ID {sql_id} not found"}

    execute_id = str(uuid.uuid4())
    start_time = time.time()

    try:
        success, output, columns = execute_sql(db, sql_statement)
    except Exception as e:
        logger.exception(f"SQL execution failed for ID {sql_id}: {e}")
        return {"status": "FAILED", "message": str(e)}

    execution_time = time.time() - start_time
    status = "SUCCESS" if success else "FAILED"

    saved = save_execution_status(db, sql_id, execute_id, status, output, execution_time, request_info)
    if not saved:
        logger.error(f"Failed to save execution status for execute_id {execute_id}")

    logger.info(f"Finished execution for SQL ID: {sql_id} with status: {status} in {execution_time:.3f}s")
    return {
        "execute_id": execute_id,
        "sql_id": sql_id,
        "status": status,
        "output": output,
        "columns": columns,
        "execution_time": execution_time,
        "request": request_info,
    }
