import os
import sys
import argparse
import hashlib
import shutil
from pathlib import Path
from collections import defaultdict

# File extension to category mapping
CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".rtf", ".csv"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".raw"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "Installers": [".exe", ".msi", ".dmg", ".deb", ".rpm", ".apk"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".h", ".json", ".xml", ".yml", ".yaml", ".md", ".sh", ".bat"],
}


def get_file_hash(filepath: Path, chunk_size: int = 8192) -> str:
    """Calculate SHA-256 hash of a file.
    
    Args:
        filepath: Path to the file
        chunk_size: Size of chunks to read at a time (for memory efficiency)
        
    Returns:
        Hexadecimal string of the file's SHA-256 hash
    """
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except (IOError, OSError) as e:
        print(f"Error reading file {filepath}: {e}")
        return ""


def get_category(extension: str) -> str:
    """Get the category folder name for a file extension.
    
    Args:
        extension: File extension (including the dot, e.g., '.pdf')
        
    Returns:
        Category name as a string
    """
    ext_lower = extension.lower()
    for category, extensions in CATEGORIES.items():
        if ext_lower in extensions:
            return category
    return "Other"


def scan_directory(source_dir: Path, verbose: bool = False) -> list[Path]:
    """Scan directory and return list of files.
    
    Args:
        source_dir: Directory to scan
        verbose: Whether to print verbose output
        
    Returns:
        List of file paths
    """
    files = []
    for item in source_dir.iterdir():
        if item.is_file():
            files.append(item)
            if verbose:
                print(f"  Found: {item.name}")
    return files


def organize_files(source_dir: Path, dry_run: bool = False, verbose: bool = False) -> dict:
    """Organize files into categorized folders.
    
    Args:
        source_dir: Directory to organize
        dry_run: If True, only show what would be done
        verbose: Whether to print verbose output
        
    Returns:
        Dictionary with counts of files moved per category
    """
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Organizing files in: {source_dir}\n")
    
    files = scan_directory(source_dir, verbose=False)
    moved_counts = defaultdict(int)
    
    for file_path in files:
        extension = file_path.suffix
        category = get_category(extension)
        
        # Create category folder path
        category_folder = source_dir / category
        destination = category_folder / file_path.name
        
        # Handle filename conflicts
        if destination.exists() and destination != file_path:
            base = file_path.stem
            counter = 1
            while destination.exists():
                new_name = f"{base}_{counter}{extension}"
                destination = category_folder / new_name
                counter += 1
        
        if verbose:
            print(f"  {file_path.name} -> {category}/")
        
        if not dry_run:
            # Create category folder if it doesn't exist
            category_folder.mkdir(exist_ok=True)
            # Move the file
            shutil.move(str(file_path), str(destination))
        
        moved_counts[category] += 1
    
    # Print summary
    print("\n" + "=" * 40)
    print("Organization Summary:")
    print("=" * 40)
    for category, count in sorted(moved_counts.items()):
        print(f"  {category}: {count} file(s)")
    print(f"\nTotal: {sum(moved_counts.values())} file(s) {'would be ' if dry_run else ''}organized")
    
    return dict(moved_counts)


def find_duplicates(source_dir: Path, verbose: bool = False) -> dict[str, list[Path]]:
    """Find duplicate files using hash comparison.
    
    Args:
        source_dir: Directory to scan for duplicates
        verbose: Whether to print verbose output
        
    Returns:
        Dictionary mapping file hash to list of duplicate file paths
    """
    print(f"\nScanning for duplicates in: {source_dir}\n")
    
    hash_map = defaultdict(list)
    
    # Scan all files recursively
    for file_path in source_dir.rglob("*"):
        if file_path.is_file():
            if verbose:
                print(f"  Hashing: {file_path.name}")
            
            file_hash = get_file_hash(file_path)
            if file_hash:
                hash_map[file_hash].append(file_path)
    
    # Filter to only include actual duplicates (more than one file with same hash)
    duplicates = {h: paths for h, paths in hash_map.items() if len(paths) > 1}
    
    # Print results
    if duplicates:
        print("\n" + "=" * 40)
        print("Duplicate Files Found:")
        print("=" * 40)
        for file_hash, paths in duplicates.items():
            print(f"\n  Hash: {file_hash[:16]}...")
            for i, path in enumerate(paths):
                marker = "(original)" if i == 0 else "(duplicate)"
                print(f"    {marker} {path}")
        
        total_duplicates = sum(len(paths) - 1 for paths in duplicates.values())
        print(f"\n  Total duplicate files: {total_duplicates}")
    else:
        print("  No duplicate files found.")
    
    return duplicates


def remove_duplicates(source_dir: Path, dry_run: bool = False, verbose: bool = False) -> int:
    """Remove duplicate files, keeping the first occurrence.
    
    Args:
        source_dir: Directory to scan for duplicates
        dry_run: If True, only show what would be deleted
        verbose: Whether to print verbose output
        
    Returns:
        Number of files deleted
    """
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Removing duplicates in: {source_dir}\n")
    
    duplicates = find_duplicates(source_dir, verbose=verbose)
    deleted_count = 0
    
    if duplicates:
        print("\n" + "=" * 40)
        print(f"{'Would delete' if dry_run else 'Deleting'} duplicate files:")
        print("=" * 40)
        
        for file_hash, paths in duplicates.items():
            # Keep the first file, delete the rest
            for path in paths[1:]:
                print(f"  {'Would delete' if dry_run else 'Deleting'}: {path}")
                if not dry_run:
                    try:
                        path.unlink()
                        deleted_count += 1
                    except OSError as e:
                        print(f"    Error deleting {path}: {e}")
                else:
                    deleted_count += 1
        
        print(f"\n  {'Would delete' if dry_run else 'Deleted'}: {deleted_count} duplicate file(s)")
    
    return deleted_count


def main():
    """Main entry point for the CLI tool."""
    parser = argparse.ArgumentParser(
        description="File Organizer CLI - Clean up your messy folders!",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python organizer.py ~/Downloads --organize
  python organizer.py ~/Downloads --duplicates
  python organizer.py ~/Downloads --remove-duplicates --dry-run
  python organizer.py ~/Downloads -o -r -v
        """
    )
    
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Target directory to organize (default: current directory)"
    )
    
    parser.add_argument(
        "-o", "--organize",
        action="store_true",
        help="Organize files into category folders"
    )
    
    parser.add_argument(
        "-d", "--duplicates",
        action="store_true",
        help="Find and list duplicate files"
    )
    
    parser.add_argument(
        "-r", "--remove-duplicates",
        action="store_true",
        help="Remove duplicate files (keeps first occurrence)"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without making them"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed output"
    )
    
    args = parser.parse_args()
    
    # Validate path
    source_dir = Path(args.path).resolve()
    if not source_dir.exists():
        print(f"Error: Path '{source_dir}' does not exist.")
        sys.exit(1)
    if not source_dir.is_dir():
        print(f"Error: Path '{source_dir}' is not a directory.")
        sys.exit(1)
    
    # Check if any action was specified
    if not any([args.organize, args.duplicates, args.remove_duplicates]):
        print("No action specified. Use --help to see available options.")
        print("\nQuick start:")
        print("  python organizer.py <path> --organize      # Organize files")
        print("  python organizer.py <path> --duplicates    # Find duplicates")
        print("  python organizer.py <path> -o -r           # Organize and remove duplicates")
        sys.exit(0)
    
    print("=" * 50)
    print("  FILE ORGANIZER CLI")
    print("=" * 50)
    print(f"  Target: {source_dir}")
    if args.dry_run:
        print("  Mode: DRY RUN (no changes will be made)")
    print()
    
    # Execute requested actions
    if args.organize:
        organize_files(source_dir, dry_run=args.dry_run, verbose=args.verbose)
    
    if args.duplicates and not args.remove_duplicates:
        find_duplicates(source_dir, verbose=args.verbose)
    
    if args.remove_duplicates:
        remove_duplicates(source_dir, dry_run=args.dry_run, verbose=args.verbose)
    
    print("\n" + "=" * 50)
    print("  Done!")
    print("=" * 50)


if __name__ == "__main__":
    main()
