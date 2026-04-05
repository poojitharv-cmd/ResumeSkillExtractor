# Resume Skills Extractor

A Streamlit web application that extracts structured data from PDF resumes using AI (Groq API with Llama model).

## Features

- Upload PDF resumes and extract structured data (name, email, phone, skills, experience, education)
- View extracted data in a clean, organized layout
- Browse previously uploaded resumes
- Search resumes by skill
- Persistent storage using SQLite

## Tech Stack
- **GUI**: Streamlit
- **PDF Extraction**: PyMuPDF (fitz)
- **AI Extraction**: Groq API (llama-3.3-70b-versatile)
- **Storage**: SQLite
- **Containerization**: Docker

## Setup

### 1. Set Groq API Key

Get your Groq API key from [console.groq.com](https://console.groq.com) and pass it when running the Docker container.

### 2. Build Docker Image
```bash
docker build -t resume-skills-extractor .
```

### 3. Run Docker Container

**Pass your Groq API key as an environment variable:**

```bash
docker run -p 8501:8501 -e GROQ_API_KEY=your_groq_api_key_here resume-skills-extractor
```

Or use a `.env` file:
```bash
docker run -p 8501:8501 --env-file .env resume-skills-extractor
```

The application will be available at `http://localhost:8501`

## Project Structure
```
├── app.py              # Main Streamlit application
├── extractor.py        # Resume extraction logic using Groq AI
├── database.py         # SQLite database operations
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker configuration
└── README.md          # This file
```

## Usage
1. Open the app in your browser at `http://localhost:8501`
2. Upload a PDF resume using the file uploader
3. Wait for the extraction to complete
4. View the extracted data in the main column
5. Browse previous resumes in the right sidebar
6. Use the search box to filter resumes by skill

## Notes
- The SQLite database (`resumes.db`) is created automatically on first run
- Uploaded PDFs are temporarily saved and deleted after extraction
- The app stores extracted resume data persistently in the database
