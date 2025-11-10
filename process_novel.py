import google.generativeai as genai
import sys
import os
import json
from dotenv import load_dotenv
from scraper import scrape_novel_page, get_chapter_pages, scrape_chapter_page

# --- Constants ---
MODEL_NAME = "gemini-2.5-flash-preview-09-2025"

# System instruction for the initial translation
TRANSLATOR_SYSTEM_PROMPT = """
You are an expert translator specializing in Korean to English translation, 
with a deep understanding of fictional novels. Your task is to translate the
following Korean text into English. 

Focus on:
1.  **Accuracy:** Faithfully convey the original meaning.
2.  **Tone:** Preserve the original author's tone and style (e.g., formal,
    informal, suspenseful, humorous).
3.  **Nuance:** Capture subtle meanings, cultural references, and wordplay
    where possible.

Provide only the translated English text, with no additional commentary.
"""

# System instruction for translating metadata (titles, descriptions, etc.)
METADATA_TRANSLATOR_PROMPT = """
You are an expert translator specializing in Korean to English translation.
Translate the following text accurately and naturally into English.

Provide only the translated text, with no additional commentary or explanation.
"""

# System instruction for the editing pass
EDITOR_SYSTEM_PROMPT = """
You are a senior fictional novel editor at a major publishing house. You have
been handed a raw, literal translation of a Korean novel chapter. 

Your task is to **polish this raw translation** into natural, flowing, and
publishable English. 

Focus on:
1.  **Flow and Readability:** Make it read like it was originally written
    in English.
2.  **Grammar and Syntax:** Correct any awkward phrasing, grammatical errors,
    or unnatural sentence structures.
3.  **Diction:** Choose words that are evocative and appropriate for a
    fictional novel.
4.  **Consistency:** Ensure the tone and character voices are consistent.

**Important:** Do not change the core meaning, plot points, or character
details from the original translation. Your job is to elevate the language,
not to rewrite the story.

Provide only the final, polished English text.
"""

def get_api_key():
    """Gets the Gemini API key from the user or environment variable."""
    load_dotenv()  # Load environment variables from .env file
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            api_key = input("Please enter your Google Gemini API key: ").strip()
        except EOFError:
            sys.exit("\nOperation cancelled by user.")
    if not api_key:
        print("Error: No API key provided. Exiting.")
        sys.exit(1)
    return api_key

def call_gemini(system_prompt, user_text, show_status=True):
    """
    Calls the Gemini API with a system prompt and user text.
    """
    if show_status:
        print("  Communicating with LLM...")
    try:
        # Create model with system instruction
        model = genai.GenerativeModel(
            MODEL_NAME,
            system_instruction=system_prompt
        )
        response = model.generate_content(user_text)
        return response.text
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return None

def translate_novel_info(novel_info):
    """
    Translates novel information fields from Korean to English.
    
    Args:
        novel_info: Dictionary with Title, Author, Genre, Description
        
    Returns:
        Dictionary with translated fields
    """
    print("\nTranslating novel information to English...")
    
    translated = {}
    
    # Translate title
    if novel_info.get('Title'):
        print("  - Translating title...")
        translated['Title'] = call_gemini(METADATA_TRANSLATOR_PROMPT, novel_info['Title'], show_status=False)
    
    # Author name - typically keep as is, but translate if needed
    translated['Author'] = novel_info.get('Author', 'Unknown')
    
    # Translate genre
    if novel_info.get('Genre'):
        print("  - Translating genre...")
        translated['Genre'] = call_gemini(METADATA_TRANSLATOR_PROMPT, novel_info['Genre'], show_status=False)
    
    # Translate description
    if novel_info.get('Description'):
        print("  - Translating description...")
        translated['Description'] = call_gemini(METADATA_TRANSLATOR_PROMPT, novel_info['Description'], show_status=False)
    
    print("  ✓ Translation complete")
    
    return translated

def process_chapter(chapter_url, output_dir, chapter_info):
    """
    Process a single chapter: scrape, translate, and save.
    
    Args:
        chapter_url: URL of the chapter page
        output_dir: Directory to save chapter files
        chapter_info: Dict with chapter number and list title
        
    Returns:
        Dictionary with chapter results or None on failure
    """
    print(f"\n{'='*80}")
    print(f"Processing Chapter {chapter_info['number']}: {chapter_info['title']}")
    print(f"{'='*80}")
    
    # Step 1: Scrape chapter
    print("\n[1/5] Scraping chapter content...")
    chapter_data = scrape_chapter_page(chapter_url)
    
    if not chapter_data or not chapter_data.get('Chapter Content'):
        print("  ✗ Failed to scrape chapter content")
        return None
    
    korean_text = chapter_data['Chapter Content']
    korean_title = chapter_data.get('Chapter Title', chapter_info['title'])
    
    print(f"  ✓ Scraped successfully")
    print(f"  Chapter title (Korean): {korean_title}")
    
    # Step 2: Translate chapter title
    print("\n[2/5] Translating chapter title...")
    english_title = call_gemini(METADATA_TRANSLATOR_PROMPT, korean_title, show_status=False)
    
    if not english_title:
        print("  ✗ Title translation failed")
        return None
    
    print(f"  ✓ Title translated: {english_title}")
    
    # Step 3: Translate content
    print("\n[3/5] Translating content to English...")
    initial_translation = call_gemini(TRANSLATOR_SYSTEM_PROMPT, korean_text)
    
    if not initial_translation:
        print("  ✗ Translation failed")
        return None
    
    print("  ✓ Initial translation complete")
    
    # Step 4: Polish
    print("\n[4/5] Polishing translation...")
    final_draft = call_gemini(EDITOR_SYSTEM_PROMPT, initial_translation)
    
    if not final_draft:
        print("  ✗ Polishing failed")
        return None
    
    print("  ✓ Polishing complete")
    
    # Step 5: Save as JSON files
    print("\n[5/5] Saving files...")
    chapter_num = chapter_info['number']
    os.makedirs(output_dir, exist_ok=True)
    
    # Save Korean original as JSON
    korean_json = {
        "number": chapter_num,
        "title": korean_title,
        "content": korean_text
    }
    with open(f"{output_dir}/chapter_{chapter_num}_korean.json", "w", encoding="utf-8") as f:
        json.dump(korean_json, f, ensure_ascii=False, indent=2)
    
    # Save initial translation as JSON
    translation_json = {
        "number": chapter_num,
        "title": english_title,
        "content": initial_translation
    }
    with open(f"{output_dir}/chapter_{chapter_num}_translation.json", "w", encoding="utf-8") as f:
        json.dump(translation_json, f, ensure_ascii=False, indent=2)
    
    # Save final draft as JSON
    final_json = {
        "number": chapter_num,
        "title": english_title,
        "content": final_draft
    }
    with open(f"{output_dir}/chapter_{chapter_num}_final.json", "w", encoding="utf-8") as f:
        json.dump(final_json, f, ensure_ascii=False, indent=2)
    
    print(f"  ✓ Saved files to {output_dir}/")
    
    return {
        'number': chapter_num,
        'korean_title': korean_title,
        'english_title': english_title,
        'list_title': chapter_info['title'],
        'url': chapter_url,
        'status': 'success'
    }

def main():
    """Main application loop."""
    print("="*80)
    print("Novel Translation & Processing App")
    print("="*80)
    
    try:
        api_key = get_api_key()
        genai.configure(api_key=api_key)
        
        # Get novel page URL
        novel_url = input("\nEnter the novel page URL: ").strip()
        if not novel_url:
            print("No URL provided. Exiting.")
            return
        
        # Get number of chapters to process
        try:
            num_chapters = int(input("How many chapters to process? (default: 5): ").strip() or "5")
        except ValueError:
            num_chapters = 5
        
        # Step 1: Get novel information
        print(f"\n{'='*80}")
        print("STEP 1: Getting Novel Information")
        print(f"{'='*80}")
        
        novel_info_korean = scrape_novel_page(novel_url)
        
        if novel_info_korean.get('Title'):
            print(f"\nNovel (Korean): {novel_info_korean['Title']}")
            print(f"Author: {novel_info_korean.get('Author', 'Unknown')}")
            print(f"Genre: {novel_info_korean.get('Genre', 'Unknown')}")
        
        # Translate novel info to English
        novel_info_english = translate_novel_info(novel_info_korean)
        
        if novel_info_english.get('Title'):
            print(f"\nNovel (English): {novel_info_english['Title']}")
            print(f"Genre: {novel_info_english.get('Genre', 'Unknown')}")
        
        # Create output directory using English title
        output_base = "output"
        novel_name = novel_info_english.get('Title', 'novel').replace('/', '_').replace('\\', '_')
        output_dir = f"{output_base}/{novel_name}"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save both Korean and English novel info
        novel_info_combined = {
            'korean': novel_info_korean,
            'english': novel_info_english
        }
        
        with open(f"{output_dir}/novel_info.json", "w", encoding="utf-8") as f:
            json.dump(novel_info_combined, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ Novel info saved to {output_dir}/novel_info.json")
        
        # Step 2: Get chapter list
        print(f"\n{'='*80}")
        print("STEP 2: Getting Chapter List")
        print(f"{'='*80}")
        
        chapters = get_chapter_pages(novel_url, limit=num_chapters)
        
        if not chapters:
            print("\n✗ Failed to get chapter list. Exiting.")
            return
        
        print(f"\n✓ Found {len(chapters)} chapters to process")
        
        # Step 3: Process each chapter
        print(f"\n{'='*80}")
        print("STEP 3: Processing Chapters")
        print(f"{'='*80}")
        
        results = []
        for i, chapter in enumerate(chapters, 1):
            print(f"\n[Chapter {i}/{len(chapters)}]")
            
            result = process_chapter(
                chapter['url'],
                output_dir,
                {'number': chapter['number'], 'title': chapter['title']}
            )
            
            if result:
                results.append(result)
            else:
                results.append({
                    'number': chapter['number'],
                    'title': chapter['title'],
                    'url': chapter['url'],
                    'status': 'failed'
                })
        
        # Save processing summary
        summary = {
            'novel_info': novel_info_combined,
            'total_chapters': len(chapters),
            'successful': len([r for r in results if r.get('status') == 'success']),
            'failed': len([r for r in results if r.get('status') == 'failed']),
            'chapters': results
        }
        
        with open(f"{output_dir}/processing_summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        # Final summary
        print(f"\n{'='*80}")
        print("PROCESSING COMPLETE")
        print(f"{'='*80}")
        print(f"\nTotal chapters processed: {len(chapters)}")
        print(f"Successful: {summary['successful']}")
        print(f"Failed: {summary['failed']}")
        print(f"\nAll files saved to: {output_dir}/")
        print(f"Summary: {output_dir}/processing_summary.json")
        
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user. Exiting.")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
