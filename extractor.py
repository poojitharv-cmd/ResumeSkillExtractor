import fitz
from openai import OpenAI
import json
import os

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF using PyMuPDF."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def extract_resume(pdf_path):
    """Extract structured resume data using Groq API."""
    # Configure Groq API (OpenAI-compatible)
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")
    
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )
    
    # Extract text from PDF
    raw_text = extract_text_from_pdf(pdf_path)
    
    # Create prompt for LLM
    prompt = f"""Extract structured data from this resume.
Return ONLY valid JSON, no markdown, no backticks, nothing else.
Use exactly this structure:
{{
  "name": "...",
  "email": "...",
  "phone": "...",
  "skills": [{{"name": "...", "category": "..."}}],
  "experience": [{{"title": "...", "company": "...", "duration": "...", "description": "..."}}],
  "education": [{{"degree": "...", "school": "...", "year": "..."}}]
}}

For skills, categorize each as one of: "tool", "method", "soft skill", or "domain knowledge".
For experience, extract the actual description or bullet points that are written in the resume under each role. Do not summarize or generate - extract exactly what is written.

Resume text:
{raw_text}"""
    
    # Call Groq API
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a resume parser. Extract structured data from resumes and return only valid JSON."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1
    )
    response_text = response.choices[0].message.content.strip()
    
    # Clean response if it contains markdown code blocks
    if response_text.startswith('```'):
        response_text = response_text.strip('```').strip()
        if response_text.startswith('json'):
            response_text = response_text[4:].strip()
    
    # Parse JSON response
    try:
        data = json.loads(response_text)
        return data
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {e}")
