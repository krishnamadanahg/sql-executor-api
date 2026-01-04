import concurrent.futures
import time
import logging
from typing import List, Dict, Any
from app.sql_executor import execute_sql_statement
from app.db import SessionLocal

logger = logging.getLogger(__name__)

def _execute_worker(sql_id: int, request_info: Dict[str, Any]) -> Dict[str, Any]:
    db = SessionLocal()
    try:
        logger.info(f"Worker started for SQL ID: {sql_id} with mode {request_info.get('mode')}")
        result = execute_sql_statement(sql_id, request_info, db)
        logger.info(f"Worker finished for SQL ID: {sql_id} with status {result.get('status')}")
        return result
    finally:
        db.close()

def execute_sequential(sql_ids: List[int]) -> Dict[str, Any]:
    logger.info(f"Sequential execution started for {len(sql_ids)} queries")
    results, start_time = [], time.time()
    for sql_id in sql_ids:
        request_info = {"sql_id": sql_id, "mode": "sequential"}
        results.append(_execute_worker(sql_id, request_info))
    execution_time = time.time() - start_time
    logger.info(f"Sequential execution finished in {execution_time:.3f}s")
    return {"total_queries": len(sql_ids), "execution_time": execution_time, "results": results}

def execute_multithreaded(sql_ids: List[int], workers: int = 5) -> Dict[str, Any]:
    logger.info(f"Multithreaded execution started with {workers} workers for {len(sql_ids)} queries")
    results, start_time = [], time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(_execute_worker, sql_id, {"sql_id": sql_id, "mode": "multithreaded"}) for sql_id in sql_ids]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    execution_time = time.time() - start_time
    logger.info(f"Multithreaded execution finished in {execution_time:.3f}s")
    return {"total_queries": len(sql_ids), "execution_time": execution_time, "results": results}

def execute_multiprocessing(sql_ids: List[int], processes: int = 4) -> Dict[str, Any]:
    from concurrent.futures import ProcessPoolExecutor
    logger.info(f"Multiprocessing execution started with {processes} processes for {len(sql_ids)} queries")
    results, start_time = [], time.time()
    with ProcessPoolExecutor(max_workers=processes) as executor:
        futures = [executor.submit(_execute_worker, sql_id, {"sql_id": sql_id, "mode": "multiprocessing"}) for sql_id in sql_ids]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    execution_time = time.time() - start_time
    logger.info(f"Multiprocessing execution finished in {execution_time:.3f}s")
    return {"total_queries": len(sql_ids), "execution_time": execution_time, "results": results}

def process_worker_chunk(chunk: List[int], workers: int) -> List[Dict[str, Any]]:
    results_chunk = []
    from concurrent.futures import ThreadPoolExecutor
    import concurrent.futures
    logger.info(f"Processing worker chunk with {len(chunk)} queries and {workers} workers")
    with ThreadPoolExecutor(max_workers=workers) as t_executor:
        futures = [t_executor.submit(_execute_worker, sql_id, {"sql_id": sql_id, "mode": "hybrid"}) for sql_id in chunk]
        for future in concurrent.futures.as_completed(futures):
            results_chunk.append(future.result())
    logger.info("Processing worker chunk finished")
    return results_chunk

def execute_hybrid(sql_ids: List[int], workers: int = 5, processes: int = 4) -> Dict[str, Any]:
    from concurrent.futures import ProcessPoolExecutor
    import math

    logger.info(f"Hybrid execution started with {workers} workers and {processes} processes for {len(sql_ids)} queries")
    chunk_size = math.ceil(len(sql_ids) / processes)
    chunks = [sql_ids[i : i + chunk_size] for i in range(0, len(sql_ids), chunk_size)]

    results = []
    start_time = time.time()
    with ProcessPoolExecutor(max_workers=processes) as p_executor:
        futures = [p_executor.submit(process_worker_chunk, chunk, workers) for chunk in chunks]
        import concurrent.futures
        for future in concurrent.futures.as_completed(futures):
            results.extend(future.result())
    execution_time = time.time() - start_time
    logger.info(f"Hybrid execution finished in {execution_time:.3f}s")
    return {"total_queries": len(sql_ids), "execution_time": execution_time, "results": results}

def compare_execution_modes(sql_ids: List[int], workers: int, processes: int) -> Dict[str, float]:
    timings = {}
    modes = {
        "sequential": execute_sequential,
        "multithreaded": lambda ids: execute_multithreaded(ids, workers),
        "multiprocessing": lambda ids: execute_multiprocessing(ids, processes),
        "hybrid": lambda ids: execute_hybrid(ids, workers, processes),
    }
    for mode, func in modes.items():
        logger.info(f"Starting mode: {mode} for {len(sql_ids)} queries")
        result = func(sql_ids)
        timings[mode] = round(result["execution_time"], 3)
        logger.info(f"Finished mode: {mode} with time {timings[mode]}s")
    return {"comparison_times": timings}
