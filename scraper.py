import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional, List


def scrape_novel_page(url: str) -> Dict[str, Optional[str]]:
    """
    Scrapes a Korean novel page and extracts key information.
    
    Args:
        url: The URL of the novel page to scrape
        
    Returns:
        Dictionary containing Title, Author, Genre, and Description
    """
    try:
        # Send GET request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract information for Novel site
        result: Dict[str, Optional[str]] = {
            'Title': None,
            'Author': None,
            'Genre': None,
            'Description': None
        }
        
        # Title - located in view-content with font-size 20px
        title_elem = soup.select_one('.view-title .col-sm-8 .view-content span b')
        if title_elem:
            result['Title'] = title_elem.get_text(strip=True)
        
        # Find the view-content div that contains author, genre, and publisher info
        info_div = soup.select_one('.view-title .col-sm-8 div.view-content[style*="color: #666666"]')
        if info_div:
            text = info_div.get_text()
            
            # Extract Author (after fa-user icon)
            author_icon = info_div.find('i', class_='fa-user')
            if author_icon:
                # Get the text after the author icon
                author_text = author_icon.next_sibling
                if author_text:
                    result['Author'] = author_text.strip()
            
            # Extract Genre (after fa-tag icon)
            genre_icon = info_div.find('i', class_='fa-tag')
            if genre_icon:
                # Get text between fa-tag and the next element
                genre_text = genre_icon.next_sibling
                if genre_text:
                    result['Genre'] = genre_text.strip()
        
        # Description - the next view-content div after the info div
        desc_divs = soup.select('.view-title .col-sm-8 .view-content')
        for div in desc_divs:
            text = div.get_text(strip=True)
            # Skip the title and info divs, get the description
            if text and text != result['Title'] and not div.get('style'):
                result['Description'] = text
                break
        
        return result
        
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        error_result: Dict[str, Optional[str]] = {
            'Title': None,
            'Author': None,
            'Genre': None,
            'Description': f"Error: {str(e)}"
        }
        return error_result


def scrape_chapter_page(url: str) -> Dict[str, Optional[str]]:
    """
    Scrapes a Korean novel chapter page and extracts key information.
    
    Args:
        url: The URL of the chapter page to scrape
        
    Returns:
        Dictionary containing Chapter Number, Chapter Title, and Chapter Content
    """
    try:
        # Send GET request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        result: Dict[str, Optional[str]] = {
            'Chapter Number': None,
            'Chapter Title': None,
            'Chapter Content': None
        }
        
        # Extract chapter number from toon-title div
        title_elem = soup.select_one('.toon-title')
        if title_elem:
            # Extract chapter number from the format (996/1000)
            span_elem = title_elem.find('span')
            if span_elem:
                span_text = span_elem.get_text(strip=True)
                # Extract the first number from format like (996/1000)
                if '/' in span_text:
                    chapter_num = span_text.strip('()').split('/')[0]
                    result['Chapter Number'] = chapter_num
        
        # Extract chapter content from the div with id="novel_content"
        # The content is in a div with a dynamically generated class name
        novel_content = soup.select_one('#novel_content')
        if novel_content:
            # Find all direct child divs and look for one with paragraphs (skip view-img)
            for div in novel_content.find_all('div', recursive=False):
                classes = div.get('class', [])
                # Skip the view-img div
                if classes and 'view-img' not in classes:
                    # Get all paragraph tags
                    paragraphs = div.find_all('p')
                    if paragraphs:
                        # The first paragraph contains the actual chapter title
                        if not result['Chapter Title'] and paragraphs:
                            first_para_text = paragraphs[0].get_text(strip=True)
                            # Check if first paragraph looks like a chapter title (contains "화" or is short)
                            if '화' in first_para_text or len(first_para_text) < 100:
                                result['Chapter Title'] = first_para_text
                                # Join remaining paragraphs (skip the title)
                                content = '\n\n'.join(p.get_text(strip=True) for p in paragraphs[1:])
                            else:
                                # If first paragraph doesn't look like title, include everything
                                content = '\n\n'.join(p.get_text(strip=True) for p in paragraphs)
                        else:
                            content = '\n\n'.join(p.get_text(strip=True) for p in paragraphs)
                        
                        result['Chapter Content'] = content
                        break
        
        return result
        
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        error_result: Dict[str, Optional[str]] = {
            'Chapter Number': None,
            'Chapter Title': None,
            'Chapter Content': f"Error: {str(e)}"
        }
        return error_result


def get_chapter_pages(url: str, limit: int = 5) -> List[Dict[str, str]]:
    """
    Extracts chapter page links from a novel page.
    
    Args:
        url: The URL of the novel page (with full chapter list)
        limit: Maximum number of chapters to return (default: 5 for testing)
        
    Returns:
        List of dictionaries containing chapter information:
        - 'number': Chapter number
        - 'title': Chapter title text
        - 'url': Full URL to the chapter page
    """
    try:
        # Send GET request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the chapter list (ul.list-body)
        list_body = soup.find('ul', class_='list-body')
        
        if not list_body:
            print("Error: Could not find chapter list on the page.")
            return []
        
        # Find all chapter list items
        list_items = list_body.find_all('li', class_='list-item')
        
        # Reverse the list to go from earliest (chapter 1) to latest
        list_items = list(reversed(list_items))
        
        chapters = []
        for item in list_items[:limit]:
            # Get chapter number from data-index attribute
            chapter_num = item.get('data-index')
            
            # Find the chapter link
            link = item.find('a', class_='item-subject')
            if link:
                chapter_title = link.get_text(strip=True)
                chapter_url = link.get('href')
                
                # Make sure URL is absolute
                if chapter_url and not chapter_url.startswith('http'):
                    # Extract base URL
                    from urllib.parse import urljoin
                    chapter_url = urljoin(url, chapter_url)
                
                chapters.append({
                    'number': chapter_num,
                    'title': chapter_title,
                    'url': chapter_url
                })
        
        return chapters
        
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return []
    except Exception as e:
        print(f"An error occurred: {e}")
        return []


if __name__ == "__main__":
    # Example usage
    test_url = input("Enter novel page URL: ")
    result = scrape_novel_page(test_url)
    
    print("\n=== Novel Information ===")
    for key, value in result.items():
        print(f"{key}: {value}")
