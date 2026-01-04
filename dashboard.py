import warnings
import logging

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
logging.getLogger("plotly").setLevel(logging.ERROR)
logging.getLogger("streamlit").setLevel(logging.ERROR)

import streamlit as st
import requests
import pandas as pd
import json
import plotly.express as px
import os
import jwt
import datetime
import hashlib
from pathlib import Path

API_BASE_URL = "http://127.0.0.1:8000"
JWT_SECRET = "your_super_secret_key"
JWT_ALGORITHM = "HS256"
JWT_EXP_MINUTES = 60
USER_DB_FILE = "users.json"

logging.basicConfig(
    filename='logs/frontend.log',
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
frontend_logger = logging.getLogger("frontend")

def rerun():
    st.session_state['refresh'] = not st.session_state.get('refresh', False)

# -- Authorization and Auth Helpers --
def create_jwt(username):
    payload = {
        "sub": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=JWT_EXP_MINUTES)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_jwt(token):
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return decoded.get("sub")
    except Exception:
        return None

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def load_users():
    if Path(USER_DB_FILE).exists():
        with open(USER_DB_FILE, "r") as f:
            return json.load(f)
    else:
        return {}

def save_users(users):
    with open(USER_DB_FILE, "w") as f:
        json.dump(users, f)

def signup():
    st.subheader("Create an Account")
    new_username = st.text_input("Choose Username", key="signup_username")
    new_password = st.text_input("Choose Password", type="password", key="signup_password")
    confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm")
    if st.button("Sign Up"):
        if not new_username or not new_password:
            st.error("Please fill in all fields.")
            return False
        if new_password != confirm_password:
            st.error("Passwords do not match.")
            return False
        users = load_users()
        if new_username in users:
            st.error("Username already exists.")
            return False
        users[new_username] = hash_password(new_password)
        save_users(users)
        st.success("Account created successfully! Please log in.")
        rerun()
        return True
    return False

def login(existing=True):
    if existing:
        st.subheader("Login")
    else:
        st.subheader("Create an Account")
    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")
    return username, password

def authenticate(username, password):
    users = load_users()
    hashed = hash_password(password)
    return users.get(username) == hashed

def is_authenticated():
    token = st.session_state.get("jwt_token")
    username = None
    if token:
        username = verify_jwt(token)
    if username:
        return True
    st.session_state.pop("jwt_token", None)
    st.session_state.pop("username", None)
    return False

def do_login_signup():
    if "login_mode" not in st.session_state:
        st.session_state.login_mode = "login"
    if st.session_state.login_mode == "signup":
        if signup():
            st.session_state.login_mode = "login"
        if st.button("Already have an account? Log in"):
            st.session_state.login_mode = "login"
            rerun()
    else:
        username, password = login()
        if st.button("Login"):
            if authenticate(username, password):
                token = create_jwt(username)
                st.session_state["jwt_token"] = token
                st.session_state["username"] = username
                st.success(f"Welcome back, {username}!")
                rerun()
            else:
                st.error("Invalid username or password")
        if st.button("Create new account"):
            st.session_state.login_mode = "signup"
            rerun()

# -- Dashboard helper functions --
def get_total_queries():
    try:
        r = requests.get(f"{API_BASE_URL}/sql/list?limit=1&offset=0", timeout=5)
        if r.status_code == 200:
            return r.json().get('total_count', 0)
        st.error(f"Error fetching SQL count: {r.text}")
        frontend_logger.error("Error fetching SQL count: %s", r.text)
    except Exception as e:
        st.error(f"Exception fetching SQL count: {e}")
        frontend_logger.exception("Exception fetching SQL count")
    return 0

def run_queries(sql_ids, mode, workers=5, processes=4):
    payload = {
        "sql_ids": sql_ids,
        "mode": mode,
        "workers": workers,
        "processes": processes
    }
    try:
        r = requests.post(f"{API_BASE_URL}/batch/execute", json=payload, timeout=120)
        if r.status_code == 200:
            return r.json()
        st.error(f"Error executing batch: {r.text}")
        frontend_logger.error("Error executing batch: %s", r.text)
    except Exception as e:
        st.error(f"Exception during batch execution: {e}")
        frontend_logger.exception("Exception during batch execution")
    return None

def get_status_summary():
    try:
        r = requests.get(f"{API_BASE_URL}/status/summary", timeout=5)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        st.error(f"Exception fetching status summary: {e}")
        frontend_logger.exception("Exception fetching status summary")
    return None

def run_performance_comparison(sql_ids, count):
    try:
        r = requests.post(f"{API_BASE_URL}/compare", json={"sql_ids": sql_ids, "count": count}, timeout=180)
        if r.status_code == 200:
            return r.json()
        st.error(f"Error fetching performance comparison: {r.text}")
        frontend_logger.error("Error fetching performance comparison: %s", r.text)
    except Exception as e:
        st.error(f"Exception during performance comparison: {e}")
        frontend_logger.exception("Exception during performance comparison")
    return None

def format_output(output):
    try:
        if isinstance(output, (dict, list)):
            return json.dumps(output, indent=2)
        if isinstance(output, str) and (output.startswith("{") or output.startswith("[")):
            return json.dumps(json.loads(output), indent=2)
        return str(output)
    except Exception:
        return str(output)

# ==== MAIN ====
if not is_authenticated():
    do_login_signup()
    st.stop()

st.set_page_config(page_title="SQL Executor API Dashboard", layout="wide")
st.sidebar.markdown(f"### Logged in as: **{st.session_state['username']}**")
st.title(f"⚡ SQL Executor API Dashboard")
frontend_logger.info("Dashboard loaded for user: %s", st.session_state["username"])
st.sidebar.header("⚙️ Execution Controls")
total_queries = get_total_queries()
frontend_logger.info("Fetched total queries: %d", total_queries)
st.sidebar.markdown(f"**Total SQL Queries Available:** {total_queries}")

mode = st.sidebar.selectbox("Execution Mode", ["sequential", "multithreaded", "multiprocessing", "hybrid"])
query_count = st.sidebar.slider(
    "Number of Queries to Execute",
    min_value=1,
    max_value=total_queries if total_queries else 10,
    value=10
)
workers = st.sidebar.number_input("Worker Threads", min_value=1, max_value=50, value=5)
processes = st.sidebar.number_input("Processes", min_value=1, max_value=20, value=4)
run_button = st.sidebar.button("🚀 Run Queries")
compare_button = st.sidebar.button("⚡ Compare Performance Modes")
logout_button = st.sidebar.button("🔓 Logout")

if logout_button:
    for key in ("jwt_token", "username"):
        st.session_state.pop(key, None)
    st.success("You have been logged out.")
    rerun()

if run_button:
    frontend_logger.info("User clicked Run Queries: mode=%s, count=%d, workers=%d, processes=%d",
                         mode, query_count, workers, processes)
    if query_count <= 0 or query_count > total_queries:
        st.error("❌ Invalid query count.")
        frontend_logger.warning("Invalid query count attempted: %d", query_count)
    else:
        sql_ids = list(range(1, query_count + 1))
        with st.spinner(f"Running {query_count} queries in {mode} mode..."):
            result = run_queries(sql_ids, mode, workers, processes)

        if result and 'results' in result:
            st.success(f"✅ Executed {result.get('total_queries', 0)} queries in {result.get('execution_time', 0):.3f} seconds.")
            frontend_logger.info("Successfully executed queries. Time: %.3f seconds", result.get('execution_time', 0))
            df = pd.DataFrame(result['results'])
            if not df.empty:
                df['output'] = df['output'].apply(format_output)
                def status_color(val):
                    return 'color: green' if val == 'SUCCESS' else 'color: red' if val == 'FAILED' else ''
                st.dataframe(df.style.map(status_color, subset=['status']), use_container_width=True)
                fig = px.bar(df, x='execute_id', y='execution_time', title='Query Execution Times')
                st.plotly_chart(fig, width='stretch', config={"responsive": True})

                csv_data = df.to_csv(index=False)
                st.download_button("⬇️ Download Results as CSV", csv_data, file_name="query_results.csv", mime="text/csv")

                st.subheader("Detailed Query Outputs")
                for i, row in df.iterrows():
                    with st.expander(f"Query {i + 1} | Status: {row['status']} | Execute ID: {row['execute_id']}"):
                        st.code(row['output'], language="json")
            else:
                st.info("No results to display.")
                frontend_logger.info("No query results to display.")
        else:
            st.error("❌ Query execution failed.")
            frontend_logger.error("Query execution failed.")

if compare_button:
    frontend_logger.info("User clicked Compare Performance: count=%d", query_count)
    if query_count <= 0 or query_count > total_queries:
        st.error("❌ Invalid query count for comparison.")
        frontend_logger.warning("Invalid query count for comparison: %d", query_count)
    else:
        sql_ids = list(range(1, query_count + 1))
        with st.spinner(f"Comparing performance for {query_count} queries..."):
            compare_result = run_performance_comparison(sql_ids, query_count)

        if compare_result and 'comparison_times' in compare_result and compare_result['comparison_times']:
            comp_data = pd.DataFrame(list(compare_result['comparison_times'].items()), columns=['Mode', 'Execution Time'])
            fig = px.bar(comp_data, x='Mode', y='Execution Time', color='Mode', text='Execution Time',
                         title='Performance Comparison by Execution Mode')
            st.plotly_chart(fig, width='stretch', config={"responsive": True})
            frontend_logger.info("Displayed performance comparison chart.")
        else:
            st.error("❌ Failed to fetch performance comparison.")
            frontend_logger.error("Failed to fetch performance comparison.")

st.markdown("---")
summary = get_status_summary()

if summary:
    st.subheader("📊 Execution Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Executions", summary.get("total_executions", 0))
    col2.metric("Successes", summary.get("SUCCESS", 0))
    col3.metric("Failures", summary.get("FAILED", 0))

    success_count = summary.get("SUCCESS", 0)
    fail_count = summary.get("FAILED", 0)
    pie_data = pd.DataFrame({
        'Status': ['Success', 'Failure'],
        'Count': [success_count, fail_count]
    })
    if (success_count + fail_count) > 0:
        fig = px.pie(pie_data, names='Status', values='Count', hole=0.4, title="Success vs Failure Ratio")
        st.plotly_chart(fig, width='stretch', config={"responsive": True})
        frontend_logger.info("Displayed execution summary.")
    else:
        st.info("No execution data to visualize.")
else:
    st.info("ℹ️ No execution summary available to show.")
    frontend_logger.info("No execution summary available.")
