import requests
import os
import hashlib
from urllib.parse import urlparse
import mimetypes

def get_file_hash(filepath):
    """Calculate SHA-256 hash of a file to check for duplicates."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def is_valid_image_url(url):
    """Validate if the URL points to an image based on Content-Type header."""
    try:
        response = requests.head(url, timeout=5, allow_redirects=True)
        content_type = response.headers.get('Content-Type', '')
        return content_type.startswith('image/')
    except requests.exceptions.RequestException:
        return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user (comma-separated)
    urls_input = input("Please enter image URL(s) (separate multiple URLs with commas): ")
    urls = [url.strip() for url in urls_input.split(',')]
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Track existing file hashes to avoid duplicates
    existing_hashes = set()
    for root, _, files in os.walk("Fetched_Images"):
        for file in files:
            filepath = os.path.join(root, file)
            existing_hashes.add(get_file_hash(filepath))
    
    for url in urls:
        print(f"\nProcessing: {url}")
        
        try:
            # Validate URL points to an image
            if not is_valid_image_url(url):
                print(f"✗ Invalid or non-image URL: {url}")
                continue
            
            # Fetch the image
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raise exception for bad status codes
            
            # Check Content-Type header
            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                print(f"✗ Content is not an image: {content_type}")
                continue
            
            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            # Ensure filename has a valid extension
            if not filename or not mimetypes.guess_extension(content_type):
                extension = mimetypes.guess_extension(content_type) or '.jpg'
                filename = f"downloaded_image_{hashlib.md5(url.encode()).hexdigest()[:8]}{extension}"
            
            filepath = os.path.join("Fetched_Images", filename)
            
            # Check for duplicate content
            temp_filepath = filepath + '.temp'
            with open(temp_filepath, 'wb') as f:
                f.write(response.content)
            
            file_hash = get_file_hash(temp_filepath)
            if file_hash in existing_hashes:
                print(f"✗ Duplicate image detected: {filename}")
                os.remove(temp_filepath)
                continue
            
            # Rename temp file to final filename
            os.rename(temp_filepath, filepath)
            existing_hashes.add(file_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error: {e}")
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error: Unable to reach {url}")
        except requests.exceptions.Timeout:
            print(f"✗ Timeout error: Request to {url} took too long")
        except requests.exceptions.RequestException as e:
            print(f"✗ Network error: {e}")
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
    
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
