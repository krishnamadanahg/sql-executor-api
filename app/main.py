from fastapi import FastAPI, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, field_validator

from typing import List, Optional, Any

import app.db as db_module
import app.sql_executor as sql_executor
import app.concurrent_executor as concurrent_executor
import logging

logger = logging.getLogger(__name__)

class ExecuteSqlResponse(BaseModel):
    execute_id: str
    sql_id: int
    status: str
    output: Optional[Any] = None
    columns: Optional[List[str]] = None
    execution_time: float
    request: Optional[dict] = None

class ExecutionStatusSummary(BaseModel):
    total_executions: int
    SUCCESS: int
    FAILED: int

class ExecutionStatusDetail(BaseModel):
    source_id: int
    execute_id: str
    status: str
    output: Optional[Any] = None
    execution_time: float
    created_at: str
    request: Optional[dict] = None

class SqlListResponse(BaseModel):
    total_count: int
    limit: int
    offset: int
    sql_ids: List[int]

app = FastAPI(
    title="SQL Executor API",
    description="REST API to execute SQL queries with various concurrency modes.",
    version="1.0.0"
)

class BatchExecuteRequest(BaseModel):
    sql_ids: List[int] = Field(..., description="List of SQL IDs to execute.")
    mode: str = Field("multithreaded", pattern="^(sequential|multithreaded|multiprocessing|hybrid)$")
    workers: int = Field(5, ge=1, le=50)
    processes: int = Field(4, ge=1, le=20)

    @field_validator("sql_ids")
    def check_sql_ids(cls, v):
        if not v:
            raise ValueError("SQL IDs list cannot be empty.")
        if any(i <= 0 for i in v):
            raise ValueError("All SQL IDs must be positive integers.")
        if len(v) > 200:
            raise ValueError("Maximum 200 SQL IDs allowed per request.")
        return v

class CompareRequest(BaseModel):
    sql_ids: Optional[List[int]] = None
    count: int = Field(10, ge=1, le=125)

    @field_validator("count")
    def check_count(cls, v):
        if v <= 0:
            raise ValueError("Count must be greater than zero.")
        return v

@app.get("/", summary="API Root")
def root():
    return {
        "api_name": "SQL Executor API",
        "version": "1.0",
        "status": "online",
        "database_status": "connected" if db_module.engine else "disconnected",
        "available_endpoints": [
            "GET /",
            "POST /start/{sql_id}",
            "GET /status/summary",
            "GET /status/{execute_id}",
            "POST /batch/execute",
            "POST /compare",
            "GET /sql/list"
        ]
    }

@app.post("/start/{sql_id}", response_model=ExecuteSqlResponse)
def start_execution(sql_id: int, db: Session = Depends(db_module.get_db)):
    if sql_id <= 0:
        raise HTTPException(status_code=400, detail="SQL ID must be positive integer.")
    try:
        result = sql_executor.execute_sql_statement(sql_id, {"sql_id": sql_id, "mode": "single"}, db)
    except Exception as e:
        logger.exception(f"Error during SQL execution for ID {sql_id}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
    if result.get("status") == "FAILED":
        raise HTTPException(status_code=500, detail=result.get("message") or "Execution failed")
    return result

@app.get("/status/summary", response_model=ExecutionStatusSummary)
def get_status_summary(db: Session = Depends(db_module.get_db)):
    try:
        data = db_module.get_execution_summary(db)
        return data
    except Exception as e:
        logger.exception("Error fetching execution summary")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/status/{execute_id}", response_model=ExecutionStatusDetail)
def get_status(execute_id: str, db: Session = Depends(db_module.get_db)):
    if not execute_id or len(execute_id) < 5:
        raise HTTPException(status_code=400, detail="Invalid execute_id.")
    try:
        data = db_module.get_execution_status(db, execute_id)
        if not data:
            raise HTTPException(404, f"Execute ID '{execute_id}' not found.")
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error fetching status for execute_id {execute_id}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/batch/execute", response_model=dict)
def batch_execute(request: BatchExecuteRequest, db: Session = Depends(db_module.get_db)):
    try:
        sql_ids = request.sql_ids
        mode = request.mode
        workers = request.workers
        processes = request.processes

        total, all_sql_ids = db_module.get_all_sql_ids(db, limit=500, offset=0)
        valid_ids = set(all_sql_ids)
        invalid_ids = [x for x in sql_ids if x not in valid_ids]
        if invalid_ids:
            raise HTTPException(status_code=400, detail=f"Invalid SQL IDs: {invalid_ids}")

        executor_map = {
            "sequential": concurrent_executor.execute_sequential,
            "multithreaded": lambda ids: concurrent_executor.execute_multithreaded(ids, workers),
            "multiprocessing": lambda ids: concurrent_executor.execute_multiprocessing(ids, processes),
            "hybrid": lambda ids: concurrent_executor.execute_hybrid(ids, workers, processes),
        }

        exec_fn = executor_map.get(mode)
        if not exec_fn:
            raise HTTPException(status_code=400, detail="Invalid mode")
        result = exec_fn(sql_ids)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error during batch execution")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/compare")
def compare_performance(request: CompareRequest, db: Session = Depends(db_module.get_db)):
    try:
        sql_ids = request.sql_ids
        count = request.count
        if not sql_ids:
            _, sql_ids = db_module.get_all_sql_ids(db, limit=count, offset=0)
        if not sql_ids:
            raise HTTPException(404, "No SQL to compare.")
        result = concurrent_executor.compare_execution_modes(sql_ids, 5, 4)
        return result
    except Exception as e:
        logger.exception("Error in compare performance")
        raise HTTPException(status_code=500, detail="Internal Server Error")


@app.get("/sql/list")
def list_sql_ids(limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(db_module.get_db)):
    try:
        total, sql_ids = db_module.get_all_sql_ids(db, limit=limit, offset=offset)
        if not sql_ids:
            raise HTTPException(404, "No SQL records.")
        return {"total_count": total, "limit": limit, "offset": offset, "sql_ids": sql_ids}
    except Exception as e:
        logger.exception("Error listing SQL IDs")
        raise HTTPException(status_code=500, detail="Internal Server Error")
