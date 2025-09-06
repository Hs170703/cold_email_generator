import streamlit as st
from langchain_community.document_loaders import WebBaseLoader
import os
import sys
import pandas as pd
from streamlit.web import cli as stcli
from multiprocessing import Process

from chains import Chain
from portfolio import Portfolio
from utils import clean_text, start_file_watcher
from db_manager import init_db, get_collection


def create_streamlit_app(llm, portfolio, clean_text):
    st.title("📧 Cold Mail Generator")

    # Create tabs for different functionalities
    tab1, tab2 = st.tabs(["Generate Emails", "Manage Database"])

    # Tab 1: Email Generation
    with tab1:
        url_input = st.text_input("Enter a URL:", value="https://www.google.com/about/careers/applications/jobs/results/132616772468515526-machine-learning-engineer-llm-personal-ai-google-pixel?q=machine+learning")
        submit_button = st.button("Submit")

        if submit_button:
            try:
                loader = WebBaseLoader([url_input])
                data = clean_text(loader.load().pop().page_content)
                portfolio.load_portfolio()
                jobs = llm.extract_jobs(data)
                for job in jobs:
                    skills = job.get('skills', [])
                    links = portfolio.query_links(skills)
                    email = llm.write_mail(job, links)
                    st.code(email, language='markdown')
            except Exception as e:
                st.error(f"An Error Occurred: {e}")

    # Tab 2: Database Management
    with tab2:
        st.header("📂 Manage Portfolio Database")

        # File upload UI
        st.subheader("📤 Upload File to Update Database")
        uploaded_file = st.file_uploader("Choose a file", type=["csv", "json", "xlsx", "xls", "parquet", "txt"])

        if st.button("Upload & Update Database"):
            if uploaded_file is not None:
                try:
                    file_type = uploaded_file.name.split(".")[-1].lower()

                    # Read different file formats
                    if file_type == "csv":
                        data = pd.read_csv(uploaded_file)
                    elif file_type == "json":
                        data = pd.read_json(uploaded_file)
                    elif file_type in ["xls", "xlsx"]:
                        data = pd.read_excel(uploaded_file)
                    elif file_type == "parquet":
                        data = pd.read_parquet(uploaded_file)
                    elif file_type == "txt":
                        data = pd.read_csv(uploaded_file, delimiter="\t")
                    else:
                        st.error(f"❌ Unsupported file format: {file_type}")
                        return

                    # Check required columns
                    if "Techstack" not in data.columns or "Links" not in data.columns:
                        st.error("❌ Missing required columns: 'Techstack' and 'Links'.")
                        return

                    # Get collection and add data
                    collection = get_collection()
                    existing_data = collection.get()
                    existing_techstacks = set(existing_data["documents"]) if existing_data["documents"] else set()

                    new_entries = 0
                    import uuid
                    for _, row in data.iterrows():
                        if row["Techstack"] not in existing_techstacks:
                            collection.add(
                                documents=row["Techstack"],
                                metadatas={"links": row["Links"]},
                                ids=[str(uuid.uuid4())]
                            )
                            new_entries += 1

                    st.success(f"✅ {new_entries} new entries added to the database!")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
            else:
                st.warning("Please upload a file first.")

        # View Current Entries
        st.subheader("📜 View Current Database Entries")
        if st.button("Show Entries"):
            collection = get_collection()
            data = collection.get()
            if len(data["ids"]) == 0:
                st.warning("No entries in the database.")
            else:
                df = pd.DataFrame({
                    "Techstack": data["documents"],
                    "Links": [meta["links"] for meta in data["metadatas"]]
                })
                st.dataframe(df)

        # Add manual entry
        st.subheader("➕ Add Single Entry")
        with st.form("add_entry_form"):
            tech_input = st.text_input("Technology Stack:")
            link_input = st.text_input("Portfolio Link:")
            submit_form = st.form_submit_button("Add Entry")

            if submit_form:
                if tech_input and link_input:
                    try:
                        collection = get_collection()
                        import uuid
                        collection.add(
                            documents=tech_input,
                            metadatas={"links": link_input},
                            ids=[str(uuid.uuid4())]
                        )
                        st.success("✅ Entry added successfully!")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
                else:
                    st.warning("Both fields are required.")

        # Delete All Entries
        st.subheader("❌ Clear Database")
        if st.button("Delete All Entries"):
            collection = get_collection()
            ids = collection.get()["ids"]
            if ids:
                collection.delete(ids=ids)
                st.success("Database cleared!")
            else:
                st.warning("Database is already empty.")


def run_main_app():
    chain = Chain()
    portfolio = Portfolio()
    st.set_page_config(layout="wide", page_title="Cold Email Generator", page_icon="📧")
    create_streamlit_app(chain, portfolio, clean_text)


def run_file_watcher():
    from utils import FileChangeHandler
    from watchdog.observers import Observer

    WATCHED_FOLDER = "./watched_folder"
    if not os.path.exists(WATCHED_FOLDER):
        os.makedirs(WATCHED_FOLDER)

    event_handler = FileChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCHED_FOLDER, recursive=True)
    observer.start()

    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    # Initialize database
    init_db()

    # Create watched folder if it doesn't exist
    watched_folder = "./watched_folder"
    if not os.path.exists(watched_folder):
        os.makedirs(watched_folder)

    # Start file watcher in a separate process
    file_watcher_process = Process(target=run_file_watcher)
    file_watcher_process.daemon = True
    file_watcher_process.start()

    # Run main app in the current process
    run_main_app()