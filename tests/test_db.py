import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db import Base, SQLStore, SQLStoreStatus

TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)

@pytest.fixture(scope="module")
def test_db():
    # Create tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    # Insert sample SQLStore record
    sample_sql = SQLStore(sql_statement="SELECT 1", category="Test", description="Sample SQL")
    db.add(sample_sql)
    db.commit()
    db.refresh(sample_sql)

    # Optionally, add sample SQLStoreStatus
    sample_status = SQLStoreStatus(
        source_id=sample_sql.id,
        execute_id="test-execute-id",
        status="SUCCESS",
        output="{}",
        execution_time=0.001,
        request={}
    )
    db.add(sample_status)
    db.commit()

    yield db

    # Teardown
    db.close()
    Base.metadata.drop_all(bind=engine)
