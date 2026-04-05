from fastapi import FastAPI, HTTPException
import uvicorn
from scraper import get_job_description

app = FastAPI(
    title="LinkedIn Job Scraper API",
    description="API to extract job descriptions from LinkedIn job URLs"
)

# Using :path to allow the URL to contain slashes
@app.get("/api/extract/{url:path}")
def extract_description(url: str):
    """
    Extracts the job description from a given LinkedIn job URL.
    """
    # Just in case the URL loses its schema due to some clients treating it weirdly
    if url.startswith("www.linkedin") or url.startswith("linkedin.com"):
        url = "https://" + url

    description = get_job_description(url)
    
    # Check if the scraper returned an error message
    if description.startswith("Error:"):
        raise HTTPException(status_code=400, detail=description)
        
    return {
        "url": url,
        "description": description
    }

if __name__ == "__main__":
    print("Starting API server on http://127.0.0.1:8000")
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
