# Cold Email Generator

Generate personalized cold emails for job applications using your portfolio and job descriptions. Manage your tech stack database and automate portfolio updates with a file watcher.

## Features

- **Generate Emails:**  
  Paste a job URL and get a tailored cold email using your portfolio links.

- **Manage Database:**  
  - Upload portfolio data (`csv`, `json`, `xlsx`, `xls`, `parquet`, `txt`)
  - View, add, or delete tech stack entries

- **File Watcher:**  
  Automatically watches a folder for changes (for future automation).

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Add your portfolio:**
   - Place your portfolio file (e.g., `my_portfolio.csv`) in `app/resource/`
   - Example CSV format:
     ```
     Techstack,Links
     Python,https://github.com/yourprofile/python-project
     Data Analysis,https://yourportfolio.com/data-analysis
     ```

3. **Run the app:**
   ```bash
   streamlit run app/main.py
   ```

## Usage

- **Generate Emails:**  
  Enter a job URL and click "Submit" to generate a cold email.

- **Manage Database:**  
  - Upload a file to update your portfolio database.
  - View, add, or delete entries directly from the UI.

## Folder Structure

```
cold_email_generator/
├── app/
│   ├── main.py
│   ├── chains.py
│   ├── db_manager.py
│   ├── portfolio.py
│   ├── utils.py
│   ├── resource/
│   │   └── my_portfolio.csv
│   └── __pycache__/
├── requirements.txt
└── README.md
```

## Contributing

Pull requests are welcome! For major changes, please open an issue first.

## License