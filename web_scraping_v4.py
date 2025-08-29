'''
Script: Web Scraping Tool
Description: This script performs web scraping of URLs, extracts content, and saves it as text files.
Created By: Sakshi
Created Date: 02 may 2024

Steps:
1. Import necessary libraries including urllib.parse, html2text, requests, BeautifulSoup, time, and os.
2. Define configuration settings such as the output folder path, main URL to scrape, filename to store URLs, 
   number of retries, and delay between retries.
3. Define a function to check if a folder exists at a given path and create it if it doesn't exist.
4. Define a function to fetch the content of a URL with retries in case of failure.
5. Define a function to extract URLs from a webpage and save them to a file.
6. Define a function to fetch content from a URL, clean it, and save it as a text file, and also extract URLs from the webpage.
7. Define the main function to orchestrate the scraping process:
   - Create the output folder if it doesn't exist.
   - Ensure the existence of the filename.
   - Extract URLs from the main URL and save them to a file.
   - Load existing URLs from the file.
   - Continuously iterate until no new URLs are found:
     - Fetch content from each URL and save it.
     - Check if any new URLs were added.
8. Execute the main function if the script is directly run.
'''

# Import necessary libraries
from urllib.parse import urlparse
from html2text import HTML2Text  # Library for converting HTML to plain text
import requests  # Library for making HTTP requests
from requests.auth import HTTPBasicAuth  # Library for HTTP basic authentication
from bs4 import BeautifulSoup  # Library for parsing HTML
import time  # Library for adding delays
import os  # Library for interacting with the operating system
import shutil

#------------------------- Settings Start-------------------------------------
# Define settings for the script
RETRIES = 5
DELAY = 1
USERNAME = 'your_username'  # Your username for basic authentication 
PASSWORD = 'your_password'  # Your password for basic authentication 
USE_AUTHENTICATION = True  # Whether to use authentication or not
#------------------------- Settings End---------------------------------------

# Function to create a zip file
def create_zip(folder_path):
    """
    Creates a zip file of the contents of a folder.
    
    Parameters:
    folder_path (str): The path of the folder to be zipped.
    
    Returns:
    str: The path to the created zip file.
    """
    # Create a zip file with the same name as the folder
    zip_file_path = shutil.make_archive(folder_path, 'zip', folder_path)
    return zip_file_path


# Function to check and create a folder if it doesn't exist
def check_and_create_folder(folderName_Path):
    """
    This function checks if a folder exists at the given path, and if not, creates it.
    
    Parameters:
    folderName_Path (str): The path of the folder to be created.
    
    Returns:
    bool: True if the folder was created, False otherwise.
    """
    # Flag to track whether the folder was created or not
    IsFolderCreate = False
    try:
        # Check if the folder already exists
        if not os.path.exists(folderName_Path):
            # If the folder doesn't exist, create it
            os.makedirs(folderName_Path)
            print('New Directory is created', folderName_Path)
            # Set flag to indicate folder creation
            IsFolderCreate = True

        # Return the flag indicating whether folder was created   
        return IsFolderCreate

    except Exception as e:
        # Print any exceptions that occur during folder creation
        print(e)

# Function to fetch content from a URL with retries and basic authentication
def fetch_with_retry_auth(url, retries=RETRIES, delay=DELAY):
    """
    Fetches the content of a URL with retries in case of failure, including basic authentication.
    
    Parameters:
    url (str): The URL to fetch.
    retries (int): Number of retries in case of failure.
    delay (int): Delay between retries.
    
    Returns:
    requests.Response or None: The response object if successful, None otherwise.
    """
    if USE_AUTHENTICATION:
        for _ in range(retries):
            try:
                response = requests.get(url, timeout=20, auth=HTTPBasicAuth(USERNAME, PASSWORD))
                if response.status_code == 200:
                    return response
            except Exception as e:
                print(f"Error fetching {url}: {e}")
            time.sleep(delay)
    else:
        for _ in range(retries):
            try:
                response = requests.get(url, timeout=20)
                if response.status_code == 200:
                    return response
            except Exception as e:
                print(f"Error fetching {url}: {e}")
            time.sleep(delay)
    return None

# Function to extract URLs from a webpage and save them to a file
def extract_urls(url, filename):
    """
    Extracts URLs from a webpage and saves them to a file.
    
    Parameters:
    url (str): The URL of the webpage.
    filename (str): The name of the file to save the URLs.
    """
    response = fetch_with_retry_auth(url)
    if response:
        soup = BeautifulSoup(response.text, 'html.parser')
        existing_urls = set()

        try:
            with open(filename, 'r') as file:
                for line in file:
                    existing_urls.add(line.strip())
        except FileNotFoundError:
            pass

        with open(filename, 'a') as file:
            anchor_tags = soup.find_all("a")
            for tag in anchor_tags:
                if 'href' in tag.attrs and tag['href']:
                    link = tag["href"]
                    # Convert URL to lowercase
                    link = link.lower()
                    if link.startswith('http'):
                        if link not in existing_urls:
                            file.write(link + '\n')
                            existing_urls.add(link)
                    elif link.startswith('/') or not link:
                        if url:
                            full_url = url + link
                            if full_url not in existing_urls:
                                file.write(full_url + '\n')
                                existing_urls.add(full_url)
                    elif url and link.startswith(url):
                        pass
    else:
        print(f"Failed to fetch data from {url}")

# Function to fetch content from a URL, clean it, and save it as a text file
def fetch_and_save(url_1, content_filename, existing_urls,URL):
    """
    Fetches the content of a URL, cleans it, and saves it as a text file.
    
    Parameters:
    url_1 (str): The URL to fetch.
    content_filename (str): The name of the file to save the content.
    existing_urls (set): Set of existing URLs to avoid duplicates.
    """
    response = fetch_with_retry_auth(url_1)
    if response:
        soup = BeautifulSoup(response.text, 'html.parser')
        for element in soup(["header", "footer", "nav"]):
            element.decompose()

        html2text_transformer = HTML2Text()
        html2text_transformer.ignore_links = False
        html2text_transformer.ignore_images = True
        plain_text_content = html2text_transformer.handle(str(soup))
        with open(content_filename, "w", encoding="utf-8") as file:
            file.write(url_1 + "\n")
            file.write(plain_text_content)
            file.write(url_1 + "\n")
            print(f"Data from {url_1} saved to {content_filename}")
            
        # Extract URLs from anchor tags and save them
        anchor_tags = soup.find_all("a")
        # print(anchor_tags)
        for tag in anchor_tags:
            # print(tag)
            if 'href' in tag.attrs and tag['href']:
                link = tag["href"]
                # Convert URL to lowercase
                link = link.lower()
                # print(link)
                if link.startswith('http'):
                    if link not in existing_urls:
                        with open(FILENAME, 'a') as file:
                            file.write(link + '\n')
                        existing_urls.add(link)
                elif link.startswith('/') or not link:
                    if url_1:
                        full_url = URL + link
                        if full_url not in existing_urls:
                            with open(FILENAME, 'a') as file:
                                file.write(full_url + '\n')
                            existing_urls.add(full_url)
                elif URL and link.startswith(url_1):
                    pass

    else:
        print(f"Failed to fetch data from {url_1}")

def main(OUTPUT_FOLDER_PATH, URL):
    global FILENAME
    # Create the output folder if it doesn't exist
    OutputPathwithURL = os.path.join(OUTPUT_FOLDER_PATH, URL.lower().replace("http://","").replace("https://","").replace("/","").replace("www.","").replace(".com",""))
    check_and_create_folder(OutputPathwithURL)
    FILENAME = os.path.join(OutputPathwithURL, "url.txt")

    # Ensure the existence of the filename
    if not os.path.exists(FILENAME):
        open(FILENAME, 'w').close()

    # Extract URLs from the main URL and save them to a file
    extract_urls(URL, FILENAME)

    # Load existing URLs from the file
    existing_urls = set()
    try:
        with open(FILENAME, 'r') as file:
            existing_urls = {line.strip() for line in file}
    except FileNotFoundError:
        pass

    # Continuously iterate until no new URLs are found
    while True:
        # Fetch content from each URL and save it
        with open(FILENAME, 'r') as file:
            urls_to_process = [url.strip() for url in file if url.startswith(URL)]
            print(urls_to_process)
            for index, current_url in enumerate (urls_to_process):
                print(current_url)
                if current_url in existing_urls:
                    # Parse URL to extract segments
                    parsed_url = urlparse(current_url)
                    segments = parsed_url.path.strip('/').split('/')
                    last_segment = segments[-1]
                    # Initialize folder path
                    folder_path = OutputPathwithURL
                    # Create folders recursively for each segment in the URL path
                    for segment in segments[:-1]:
                        folder_path = os.path.join(folder_path, segment)
                        if not os.path.exists(folder_path):
                            os.makedirs(folder_path)
                    # Construct file path
                    content_filename = os.path.join(folder_path, f"{last_segment}.txt")
                    # Check if file already exists
                    if not os.path.exists(content_filename):
                        # Write extracted text to file
                        fetch_and_save(current_url, content_filename, existing_urls,URL)
                        print(f"File created: {content_filename}")
                    else:
                        print("File already exists.")
                continue  # Skip already processed URLs     

        # Check if any new URLs were added
        with open(FILENAME, 'r') as file:
            all_urls = {url.strip() for url in file if url.startswith(URL)}
        if len(all_urls) == len(existing_urls):
            break  # No new URLs found, exit loop

        # Update existing_urls with the latest set of URLs
        existing_urls = all_urls

    # Inside the main function after the scraping process is completed
    # Create a zip file of the scraped data
    zip_file_path = create_zip(OutputPathwithURL)
    print("Zip file created:", zip_file_path)