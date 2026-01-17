# 📁 File Organizer

A simple tool to clean up your messy folders! It sorts files into folders and finds/removes duplicates.

## What Does It Do?

1. **Organize Files** - Moves files into folders by type (Documents, Images, Videos, etc.)
2. **Find Duplicates** - Finds files that are exactly the same
3. **Remove Duplicates** - Deletes duplicate files (keeps one copy)

## Setup

### Step 1: Make Sure You Have Python

Open your terminal and type:

```bash
python --version
```

You should see something like `Python 3.10.0`. If not, [download Python here](https://www.python.org/downloads/).

### Step 2: Download the Tool

Save `organizer.py` to any folder on your computer.

That's it! No extra packages needed. ✅

## How to Use

Open your terminal, go to the folder where `organizer.py` is, and run:

### 🗂️ Organize Files

Sorts your files into folders like "Documents", "Images", "Videos", etc.

```bash
python organizer.py C:/Users/YourName/Downloads --organize
```

**Example:**  
Before:
```
Downloads/
  photo.jpg
  report.pdf
  song.mp3
```

After:
```
Downloads/
  Images/
    photo.jpg
  Documents/
    report.pdf
  Audio/
    song.mp3
```

### 🔍 Find Duplicates

See which files are duplicates (same content):

```bash
python organizer.py C:/Users/YourName/Downloads --duplicates
```

### 🗑️ Remove Duplicates

Delete duplicate files (keeps the first copy):

```bash
python organizer.py C:/Users/YourName/Downloads --remove-duplicates
```

### 👀 Preview First (Dry Run)

Want to see what will happen **without actually changing anything**? Add `--dry-run`:

```bash
python organizer.py C:/Users/YourName/Downloads --organize --dry-run
```

### 📝 See More Details

Add `-v` to see every step:

```bash
python organizer.py C:/Users/YourName/Downloads --organize -v
```

### 🚀 Do Everything at Once

Organize files AND remove duplicates:

```bash
python organizer.py C:/Users/YourName/Downloads -o -r
```

## File Categories

The tool sorts files into these folders:

| Folder | File Types |
|--------|-----------|
| Documents | .pdf, .doc, .docx, .txt, .xls, .xlsx, .ppt, .pptx |
| Images | .jpg, .png, .gif, .bmp, .svg, .webp |
| Videos | .mp4, .avi, .mkv, .mov, .wmv |
| Audio | .mp3, .wav, .flac, .aac, .ogg |
| Archives | .zip, .rar, .7z, .tar, .gz |
| Installers | .exe, .msi, .dmg, .deb |
| Code | .py, .js, .html, .css, .java, .json |
| Other | Everything else |

## Quick Reference

| Command | What It Does |
|---------|-------------|
| `--organize` or `-o` | Sort files into folders |
| `--duplicates` or `-d` | Find duplicate files |
| `--remove-duplicates` or `-r` | Delete duplicates |
| `--dry-run` | Preview without changes |
| `-v` | Show more details |

## Tips

- **Always use `--dry-run` first** to preview what will happen
- The tool only looks at files directly in the folder (not subfolders) when organizing
- When removing duplicates, the **first file is kept**, others are deleted
- Duplicates are found by comparing file content (not names)

## Need Help?

```bash
python organizer.py --help
```

---