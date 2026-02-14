import os
import json
import shutil
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InboxHandler(FileSystemEventHandler):
    def __init__(self, inbox_path="inbox", needs_action_path="needs_action"):
        self.inbox_path = inbox_path
        self.needs_action_path = needs_action_path
        # Initialize with existing files to avoid processing them
        self.existing_files = set()
        if os.path.exists(inbox_path):
            for filename in os.listdir(inbox_path):
                filepath = os.path.join(inbox_path, filename)
                if os.path.isfile(filepath):
                    self.existing_files.add(filepath)
        # Track files currently being processed to avoid duplicates
        self.processing_files = set()

    def on_created(self, event):
        if not event.is_directory and not event.src_path.endswith('.metadata.json'):
            # Check if this file existed before the watcher started
            if event.src_path not in self.existing_files:
                # Add a small delay to ensure file is fully written
                import time
                time.sleep(0.5)
                
                if os.path.exists(event.src_path):  # Double check the file still exists
                    print(f"New file detected: {event.src_path}")
                    self.move_with_metadata(event.src_path)
            else:
                print(f"Ignoring existing file: {event.src_path}")

    def on_moved(self, event):
        if not event.is_directory and not event.dest_path.endswith('.metadata.json'):
            # Only process if this is a new file (not previously existing)
            if event.dest_path not in self.existing_files:
                print(f"File moved: {event.dest_path}")
                self.move_with_metadata(event.dest_path)

    def create_metadata(self, file_path):
        """Create metadata for a file"""
        stat_info = os.stat(file_path)
        metadata = {
            "original_path": file_path,
            "size_bytes": stat_info.st_size,
            "created_at": datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
            "modified_at": datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
            "processed_at": datetime.now().isoformat()
        }
        return metadata

    def move_with_metadata(self, source_path):
        """Move file to needs_action and create metadata file"""
        # Check if file is already being processed
        if source_path in self.processing_files:
            print(f"File is already being processed: {source_path}")
            return
            
        # Add to processing set
        self.processing_files.add(source_path)
        
        # Add retry logic for file access issues
        max_retries = 5
        retry_count = 0
        
        while retry_count < max_retries:
            if not os.path.exists(source_path):
                print(f"Source file does not exist: {source_path}")
                self.processing_files.discard(source_path)  # Remove from processing set
                return
                
            filename = os.path.basename(source_path)
            dest_path = os.path.join(self.needs_action_path, filename)
            
            # Handle duplicate filenames by adding a counter
            counter = 1
            original_dest_path = dest_path
            while os.path.exists(dest_path):
                name, ext = os.path.splitext(original_dest_path)
                dest_path = f"{name}_{counter}{ext}"
                counter += 1
            
            # Move the file
            try:
                shutil.move(source_path, dest_path)
                print(f"Moved {filename} to {dest_path}")
                
                # Create metadata file
                metadata = self.create_metadata(dest_path)
                metadata_filename = f"{dest_path}.metadata.json"
                with open(metadata_filename, 'w') as meta_file:
                    json.dump(metadata, meta_file, indent=2)
                
                self.log_activity(f"Moved {filename} to {dest_path} with metadata")
                self.processing_files.discard(source_path)  # Remove from processing set
                return  # Success, exit the retry loop
            except FileNotFoundError:
                retry_count += 1
                print(f"File not found during move: {source_path} (attempt {retry_count}/{max_retries})")
                import time
                time.sleep(0.5)  # Wait a bit before retrying
            except PermissionError:
                retry_count += 1
                print(f"Permission error during move: {source_path} (attempt {retry_count}/{max_retries})")
                import time
                time.sleep(0.5)  # Wait a bit before retrying
            except Exception as e:
                print(f"Error moving file {source_path}: {str(e)}")
                self.processing_files.discard(source_path)  # Remove from processing set
                return  # For other errors, don't retry
        
        # If we've exhausted retries
        if retry_count >= max_retries:
            print(f"Failed to move file {source_path} after {max_retries} attempts")
        
        # Remove from processing set even if failed
        self.processing_files.discard(source_path)

    def log_activity(self, message):
        """Log activities to a log file"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        # Create logs directory if it doesn't exist
        logs_dir = "logs"
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
        
        with open(f"{logs_dir}/activity.log", "a") as log_file:
            log_file.write(log_entry)


def start_watcher_dog(inbox_path="inbox", needs_action_path="needs_action"):
    """Start watching the inbox folder using watchdog"""
    # Create directories if they don't exist
    if not os.path.exists(inbox_path):
        os.makedirs(inbox_path)
    if not os.path.exists(needs_action_path):
        os.makedirs(needs_action_path)
    
    # Create logs directory if it doesn't exist
    logs_dir = "logs"
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    
    # Log startup
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Filesystem watcher started using watchdog\n"
    with open(f"{logs_dir}/activity.log", "a") as log_file:
        log_file.write(log_entry)
    
    event_handler = InboxHandler(inbox_path, needs_action_path)
    observer = Observer()
    observer.schedule(event_handler, inbox_path, recursive=False)
    
    observer.start()
    print(f"Watching {inbox_path} folder for new files...")
    
    try:
        # Keep the script running
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping file watcher...")
        
        # Log shutdown
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] Filesystem watcher stopped\n"
        with open(f"{logs_dir}/activity.log", "a") as log_file:
            log_file.write(log_entry)
    
    observer.join()


if __name__ == "__main__":
    start_watcher_dog()