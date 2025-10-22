import os
import shutil
import logging
from datetime import datetime

#Categories for file organization
CATEGORIES = {
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.odt', '.rtf', '.csv'],
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg', '.webp', '.ico', '.raw'],
    'Videos': ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm', '.m4v', '.3gp'],
    'Music': ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.wma', '.m4a', '.opus'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
    'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.php', '.rb', '.go', '.rs'],
    'Executables': ['.exe', '.msi', '.deb', '.dmg', '.pkg', '.app', '.run']
}

def setup_logging(source_path):
    """Setup logging to track file organization steps."""
    log_filename = f'file_organizer_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    log_path = os.path.join(source_path, log_filename)
    
    # Clear any existing handlers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()  # This also prints to console
        ]
    )
    logging.info("File organizer started")
    return log_filename

def get_category(file_extension):
    """Find which category a file belongs to."""
    for category, extensions in CATEGORIES.items():
        if file_extension.lower() in extensions:
            return category
    return 'Others'

def create_folder(path, folder_name):
    """Create a folder if it doesn't exist."""
    folder_path = os.path.join(path, folder_name)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        logging.info(f"Created folder: {folder_name}")
    return folder_path

def move_file(source_file, destination_folder):
    """Move file to destination folder with logging."""
    filename = os.path.basename(source_file)
    destination = os.path.join(destination_folder, filename)
    
    # Handle duplicate names by adding a number
    original_filename = filename
    new_name = filename  # Initialize new_name
    if os.path.exists(destination):
        name, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(destination):
            new_name = f"{name}_{counter}{ext}"
            destination = os.path.join(destination_folder, new_name)
            counter += 1
        filename = new_name
        logging.info(f"File renamed to avoid duplicate: {original_filename} -> {filename}")
    
    try:
        shutil.move(source_file, destination)
        folder_name = os.path.basename(destination_folder)
        print(f"Moved: {original_filename} -> {folder_name}/")
        logging.info(f"Successfully moved: {original_filename} to {folder_name} folder")
        return True
    except Exception as e:
        print(f"Error moving {original_filename}: {e}")
        logging.error(f"Failed to move {original_filename}: {e}")
        return False

def should_skip_file(filename):
    """Check if file should be skipped."""
    # Skip hidden files, system files, and the organizer itself
    skip_files = ['.DS_Store', 'Thumbs.db', 'Desktop.ini']
    return filename.startswith('.') or filename in skip_files or filename.endswith('.log')

def organize_files():
    
    # Get source directory
    source_path = input("Enter folder path to organize: ").strip().strip('"').strip("'")
    
    if not os.path.exists(source_path):
        print("Folder doesn't exist!")
        return
    
    # Setup logging in the source directory
    log_file = setup_logging(source_path)
    
    print(f"Organizing files in: {source_path}")
    logging.info(f"Starting organization in: {source_path}")
    
    files_moved = 0
    files_skipped = 0
    
    # Get all files in directory
    all_files = os.listdir(source_path)
    total_files = len([f for f in all_files if os.path.isfile(os.path.join(source_path, f))])
    logging.info(f"Found {total_files} total items in directory")
    
    # Process each file
    for filename in all_files:
        file_path = os.path.join(source_path, filename)
        
        # Skip directories
        if os.path.isdir(file_path):
            continue
            
        # Skip certain files
        if should_skip_file(filename):
            files_skipped += 1
            logging.info(f"Skipped file: {filename}")
            continue
        
        # Get file extension and category
        _, extension = os.path.splitext(filename)
        category = get_category(extension)
        
        # Log file discovery
        if extension:
            logging.info(f"Processing: {filename} (extension: {extension}, category: {category})")
        else:
            logging.info(f"Processing: {filename} (no extension, category: {category})")
        
        # Create category folder and move file
        category_folder = create_folder(source_path, category)
        
        if move_file(file_path, category_folder):
            files_moved += 1
    
    # Final summary
    print(f"\n=== Organization Complete ===")
    print(f"Files moved: {files_moved}")
    print(f"Files skipped: {files_skipped}")
    print(f"Log saved to: {log_file}")
    
    logging.info(f"Organization completed - Moved: {files_moved}, Skipped: {files_skipped}")
    logging.info("File organizer finished")

if __name__ == "__main__":
    organize_files()