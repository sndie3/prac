# CTU-Monitrack System

This project is a CTU-Monitrack system built with Python (Flask) for the backend, HTML, CSS, and JavaScript for the frontend, and SQLite for the database.

## Setup Instructions

1.  **Clone the repository (if applicable):**

    ```bash
    git clone <repository_url>
    cd CTU_Monitrack1
    ```

2.  **Create a Python Virtual Environment (recommended):**

    ```bash
    python -m venv venv
    ```

3.  **Activate the Virtual Environment:**

    *   **On Windows:**

        ```bash
        .\venv\Scripts\activate
        ```

    *   **On macOS/Linux:**

        ```bash
        source venv/bin/activate
        ```

4.  **Install Dependencies:**

    ```bash
    pip install -r backend/requirements.txt
    ```

5.  **Run the Application:**

    ```bash
    python run.py
    ```

    The application will typically run on `http://127.0.0.1:5000/`.

## Project Structure

```
CTU_Monitrack1/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   └── templates/
│       └── login.html
├── database/
├── frontend/
├── run.py
└── README.md
```

## Features

-   User Login (initial implementation)
-   SQLite Database for user management

## Next Steps

-   Implement user registration.
-   Develop the dashboard page.
-   Integrate JavaScript for frontend interactivity.
-   Expand database models for monitoring features.