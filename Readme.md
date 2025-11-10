# Rosetta - Korean Novel Translation System

A Python application that scrapes, translates, and polishes Korean web novels into English using the Google Gemini API. Designed to prepare translated content for the Babel backend database.

## Features

- **Web Scraping**: Extracts novel information and chapter content from Korean novel websites (optimized for BookToki)
- **Novel Metadata Translation**: Translates title, author, genre, and description from Korean to English
- **Two-Step Translation Process**:
  1. **Expert Translator**: Performs initial accurate translation from Korean to English
  2. **Novel Editor**: Polishes the raw translation into natural, flowing, publishable English
- **Batch Processing**: Process multiple chapters automatically in order (starting from chapter 1)
- **JSON Output**: Generates database-ready JSON files with structure `{number, title, content}`

## Setup

### Prerequisites
- Python 3.9 or newer
- Google Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Rosetta
```

2. Create and activate a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root:
```bash
GEMINI_API_KEY=your_api_key_here
```

### Getting a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com)
2. Sign in with your Google account
3. Click "Get API key" and create a new API key
4. Copy the key and add it to your `.env` file

## Usage

### Process Complete Novel

Run the main script to process multiple chapters from a novel:

```bash
python process_novel.py
```

You'll be prompted for:
- **Novel page URL**: The main novel page with chapter list (e.g., `https://novel.com/novel/4007556...`)
- **Number of chapters**: How many chapters to process (default: 5)

The script will:
1. Scrape and translate novel information
2. Extract chapter links (starting from chapter 1)
3. Process each chapter: scrape → translate title → translate content → polish
4. Save all files as JSON in organized directories

### Translate Single Chapter

For single chapter translation:

```bash
python translator.py
```

## Project Structure

```
Rosetta/
├── scraper.py              # Web scraping functions
├── translator.py           # Single chapter translator
├── process_novel.py        # Batch novel processor (main script)
├── requirements.txt        # Python dependencies
├── .env                    # API key (not tracked in git)
├── .gitignore             # Git ignore rules
└── output/                # Generated files (not tracked in git)
    └── [Novel Title]/
        ├── novel_info.json                    # Novel metadata (Korean + English)
        ├── processing_summary.json            # Processing results
        ├── chapter_1_korean.json             # Original Korean
        ├── chapter_1_translation.json        # Raw translation
        ├── chapter_1_final.json             # Polished final version
        └── ...
```

## Output Format

### Novel Info (`novel_info.json`)

```json
{
  "korean": {
    "Title": "닳고닳은 뉴비",
    "Author": "Author Name",
    "Genre": "판타지",
    "Description": "Korean description..."
  },
  "english": {
    "Title": "Worn and Weathered Newbie",
    "Author": "Author Name",
    "Genre": "Fantasy",
    "Description": "English description..."
  }
}
```

### Chapter Files (`chapter_X_[type].json`)

```json
{
  "number": "1",
  "title": "Chapter 1: The Beginning",
  "content": "Chapter content here..."
}
```

Three files are generated per chapter:
- `chapter_X_korean.json` - Original Korean text
- `chapter_X_translation.json` - Raw English translation
- `chapter_X_final.json` - Polished English version (ready for database)

## Key Functions

### `scraper.py`

- `scrape_novel_page(url)` - Extract novel metadata
- `scrape_chapter_page(url)` - Extract chapter content
- `get_chapter_pages(url, limit)` - Get list of chapter links (starting from chapter 1)

### `process_novel.py`

- `translate_novel_info(novel_info)` - Translate novel metadata to English
- `process_chapter(url, output_dir, chapter_info)` - Complete chapter processing pipeline

## Notes

- **Target Website**: Currently optimized for Korean novel sites
- **Chapter Order**: Processes chapters from 1 upwards (not reverse chronological)
- **Rate Limiting**: Consider API rate limits when processing many chapters
- **Error Handling**: Failed chapters are logged in `processing_summary.json`

## Limitations

- Web scraping is site-specific and may break if the target site changes its structure
- Requires stable internet connection for API calls
- Translation quality depends on Gemini API performance
- Long chapters may hit API token limits

## License

MIT License
