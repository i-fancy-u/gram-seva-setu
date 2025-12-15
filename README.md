# 🇮🇳 Gram Seva Setu: Voice-Enabled Digital Gateway for Rural Citizens

## Project Overview

Gram Seva Setu is a proof-of-concept application designed to bridge the digital divide in rural communities. It simulates a voice-enabled service portal that allows citizens to access personalized government scheme information, such as PM-KISAN status, land records, and MGNREGA details, using simple voice commands in their native language (Hindi, Marathi, English).

The project's architecture is focused on modularity, robust localization, and adaptive delivery for low-bandwidth environments.

## ✨ Key Features

The application demonstrates critical features necessary for deployment in challenging technological environments:

1.  **Multilingual Voice Interface (I18n/L10n):**
    * Supports Hindi (`hi`), Marathi (`mr`), and English (`en`) for both input interpretation and personalized output generation.
    * Uses a dedicated **Transliteration API** to display Romanized queries in the correct Devanagari script for improved user experience.
2.  **Dynamic Service Dispatch:**
    * The `QueryHandler` maps unstructured natural language queries to standardized service IDs (e.g., 'pm\_kisan').
    * The `ResponseGenerator` uses **dynamic function dispatch** (`_get_translator_function`) to call the correct service-specific translation function.
3.  **Data-Driven Personalization:**
    * Integrates mock API calls (`services/govt_api_mock.py`) to retrieve user-specific data (e.g., payment amounts, survey numbers).
    * The **`format_response`** utility in `translation.py` is central to merging raw data into localized, grammatically correct sentences using Python's `str.format()`.
4.  **Adaptive Bandwidth Response:**
    * Generates two response modes simultaneously: a detailed **`full_response`** and a constrained **`sms_response`** (guaranteed $\le$ 160 characters).
    * The system can switch delivery modes (`high`/`low`) to ensure core information is received even over 2G or via SMS.
5.  **Modular and Extensible Architecture:**
    * A clear separation of concerns among the main classes allows for easy addition of new services, new languages, and replacement of mock APIs with real government backends.

## 🏗️ Technical Architecture

The core logic resides within the `services/` directory, structured around three interconnected classes:

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Query Handler** | `query_handler.py` | **Interpretation.** Identifies the user's intent and target service based on keywords. |
| **Response Generator** | `response_generator.py` | **Orchestration.** Manages the flow: fetching data, dispatching requests, and handling errors. |
| **Translation Service** | `translation.py` | **Localization.** Manages templates, maps API data to placeholders, and enforces SMS limits. |
| **Data Templates** | `data/translations.json` | **Data Source.** Stores all service response templates, errors, and authentication text in all supported languages. |

## 🚀 Setup and Installation

This project is built using Python (3.7+) and Flask.

### Prerequisites

* Python 3.7+
* `pip` (Python package installer)

### Steps

1.  **Clone the Repository:**
    ```bash
    git clone [repository_url]
    cd gram-seva-setu
    ```

2.  **Create a Virtual Environment (Recommended):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows, use: venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    *Note: Assuming a standard `requirements.txt` includes Flask and related libraries.*
    ```bash
    pip install Flask
    # Install any other necessary dependencies if applicable
    ```

4.  **Run the Flask Application:**
    ```bash
    python app.py
    ```
    The application will typically start on `http://127.0.0.1:5001/`.

## 👨‍💻 Usage and Demo

The web interface simulates the user interaction flow (Login $\rightarrow$ Query $\rightarrow$ Response).

### Demo Credentials

Use the following predefined credentials to log in and access mock data:

| Field | Value | Notes |
| :--- | :--- | :--- |
| **Phone Number** | `9876543210` | This user is enrolled in PM-KISAN, Land Records, and MGNREGA. |
| **PIN** | `1234` | Simple four-digit authentication. |

### Sample Queries

After logging in, use these queries and select the corresponding language button to see the dynamic response and script conversion:

| Language | Query (Romanized Input) | Target Service |
| :--- | :--- | :--- |
| **Hindi** | `Mera PM-KISAN status kya hai?` | PM-KISAN |
| **Marathi** | `Mala kitne divas manrega che kam milel?` | MGNREGA |
| **English** | `What is my land record?` | Land Records |

FILE STRUCTURE:


gram-seva-setu/
├── services/
│   ├── __init__.py             # Makes 'services' a Python package
│   ├── govt_api_mock.py        # Simulates external Government APIs (data source)
│   ├── query_handler.py        # **Core Logic:** Maps user query to Service ID
│   ├── response_generator.py   # **Core Logic:** Orchestrates data fetch and final response assembly
│   └── translation.py          # **Core Logic:** Handles localization, data-to-template mapping, and SMS truncation
├── data/
│   ├── translations.json       # Central repository for all multilingual text templates and error messages
│   └── query_templates.json    # Keywords and sample queries for the QueryHandler (NLP/matching)
├── static/
│   ├── css/
│   │   └── style.css           # Styling for the web demo
│   ├── js/
│   │   └── demo.js             # Client-side logic for the demo (login, query submission, transliteration API calls)
│   └── audio/
│       └── (TTS_files)         # Directory for generated or mock Text-to-Speech audio files
├── templates/
│   ├── base.html               # Base layout template (Jinja2)
│   └── demo.html               # The main demonstration interface
├── utils/
│   └── helpers.py              # Utility functions (e.g., truncate_text)
├── app.py                      # Flask application entry point and route definitions
├── config.py                   # Central configuration (paths, language codes, SMS limits)
└── README.md                   # Project documentation and setup instructions