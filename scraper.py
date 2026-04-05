import re
import requests
from bs4 import BeautifulSoup
import argparse
import sys

def extract_job_id(url):
    """
    Extracts the job ID from various formats of LinkedIn job URLs.
    """
    # Try looking for currentJobId in query parameters
    match = re.search(r'currentJobId=(\d+)', url)
    if match:
        return match.group(1)
    
    # Try looking for an ID at the end of the URL like /jobs/view/12345678
    # or /jobs/view/software-engineer-at-company-12345678
    match = re.search(r'view/(?:.*?-)?(\d+)', url)
    if match:
        return match.group(1)
        
    return None

def get_job_description(url):
    """
    Fetches the job description using the LinkedIn guest API to avoid login blocks.
    """
    job_id = extract_job_id(url)
    if not job_id:
        return "Error: Could not extract job ID from the provided URL."

    # The guest API endpoint returns HTML for the specific job posting, 
    # which is easier to parse and less likely to hit the login wall.
    api_url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Referer": "https://www.linkedin.com/"
    }

    try:
        response = requests.get(api_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # The job description is usually found under these classes in the guest layout
        description_div = soup.find('div', class_='show-more-less-html__markup')
        
        if not description_div:
            description_div = soup.find('div', class_='description__text')
            
        if description_div:
            # Extract text, putting newlines where appropriate
            return description_div.get_text(separator='\n', strip=True)
        else:
            return "Error: Could not find the job description in the page HTML. The layout might have changed or access was blocked."
            
    except requests.exceptions.RequestException as e:
        return f"Error fetching the job posting: {e}"

def main():
    parser = argparse.ArgumentParser(description="Extract job description text from a LinkedIn job URL.")
    parser.add_argument("url", help="The LinkedIn job posting URL.")
    args = parser.parse_args()
    
    description = get_job_description(args.url)
    
    print("\n" + "="*50)
    print("JOB DESCRIPTION")
    print("="*50 + "\n")
    print(description)
    print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
