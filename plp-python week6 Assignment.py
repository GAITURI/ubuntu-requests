import requests
import os
from urllib.parse import urlparse
import hashlib

def main():
    """
    Main function to run the Ubuntu Image Fetcher program.
    """
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user, handling multiple inputs
    urls_input = input("Please enter one or more image URLs, separated by a comma: ")
    urls = [url.strip() for url in urls_input.split(',')]
    
    for url in urls:
        if not url:
            continue

        try:
            # Create directory if it doesn't exist
            os.makedirs("Fetched_Images", exist_ok=True)
            
            # Use HTTP HEAD request to get headers without downloading the full content
            head_response = requests.head(url, timeout=5)
            head_response.raise_for_status()

            # Check important headers before downloading
            content_type = head_response.headers.get('Content-Type', '')
            content_length = int(head_response.headers.get('Content-Length', 0))

            # Security precaution: check content type and size
            if not content_type.startswith('image'):
                print(f"✗ Skipping {url}: Not an image (Content-Type: {content_type})")
                continue
            if content_length > 10 * 1024 * 1024: # 10 MB limit
                print(f"✗ Skipping {url}: File is too large ({content_length} bytes)")
                continue

            # Fetch the image
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raise exception for bad status codes
            
            # Generate a unique hash for duplicate prevention
            image_hash = hashlib.sha256(response.content).hexdigest()
            duplicate_found = False
            for existing_file in os.listdir("Fetched_Images"):
                with open(os.path.join("Fetched_Images", existing_file), 'rb') as f:
                    if hashlib.sha256(f.read()).hexdigest() == image_hash:
                        print(f"✓ Skipping {url}: Duplicate image already exists as {existing_file}")
                        duplicate_found = True
                        break
            if duplicate_found:
                continue

            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path) or "downloaded_image"
            extension = content_type.split('/')[-1]
            filename = f"{os.path.splitext(filename)[0]}.{extension}"
            
            # Save the image
            filepath = os.path.join("Fetched_Images", filename)
            
            # Add a counter to the filename to prevent name clashes
            counter = 1
            original_filepath = filepath
            while os.path.exists(filepath):
                name, ext = os.path.splitext(original_filepath)
                filepath = f"{name}_{counter}{ext}"
                counter += 1

            with open(filepath, 'wb') as f:
                f.write(response.content)
                
            print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
            print(f"✓ Image saved to {filepath}")
            print("\nConnection strengthened. Community enriched.")
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ An error occurred for {url}: {e}")

if __name__ == "__main__":
    main()