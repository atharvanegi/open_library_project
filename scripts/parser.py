import json
import re
from datetime import datetime

def extract_year(date_string):
    """Extract year from inconsistent date formats"""
    if not date_string:
        return None
    
    date_str = str(date_string)
    match = re.search(r'\b(19|20)\d{2}\b', date_str)
    
    if match:
        year = int(match.group())
        if 1000 <= year <= 2025:
            return year
    
    return None

def parse_datetime(dt_obj):
    """Parse OpenLibrary datetime objects"""
    if isinstance(dt_obj, dict) and 'value' in dt_obj:
        return dt_obj['value']
    return None

def safe_get(data, key, default=None):
    """Safely get value from dictionary"""
    return data.get(key, default)

# ============================================================
# EDITION PARSER
# ============================================================

def parse_edition_line(line):
    """Parse a single line from editions dump"""
    try:
        parts = line.strip().split('\t')
        
        if len(parts) < 5:
            return None
        
        if parts[0] != '/type/edition':
            return None
        
        json_data = json.loads(parts[4])
        
        # Extract work_id
        work_id = None
        if 'works' in json_data and len(json_data['works']) > 0:
            work = json_data['works'][0]
            if isinstance(work, dict) and 'key' in work:
                work_id = work['key']
        
        # Extract languages
        languages = []
        if 'languages' in json_data:
            for lang in json_data['languages']:
                if isinstance(lang, dict) and 'key' in lang:
                    lang_code = lang['key'].split('/')[-1]
                    languages.append(lang_code)
        
        edition_data = {
            'edition_id': parts[1],
            'work_id': work_id,
            'title': safe_get(json_data, 'title', '').strip(),
            'subtitle': safe_get(json_data, 'subtitle', '').strip() or None,
            'publish_date': safe_get(json_data, 'publish_date'),
            'publish_year': extract_year(safe_get(json_data, 'publish_date')),
            'publish_country': safe_get(json_data, 'publish_country'),
            'number_of_pages': safe_get(json_data, 'number_of_pages'),
            'physical_format': safe_get(json_data, 'physical_format'),
            'edition_name': safe_get(json_data, 'edition_name'),
            'created_at': parse_datetime(safe_get(json_data, 'created')),
            'last_modified': parse_datetime(safe_get(json_data, 'last_modified')),
            'isbn_10': safe_get(json_data, 'isbn_10', []),
            'isbn_13': safe_get(json_data, 'isbn_13', []),
            'publishers': safe_get(json_data, 'publishers', []),
            'subjects': safe_get(json_data, 'subjects', []),
            'languages': languages
        }
        
        if not edition_data['title']:
            return None
        
        return edition_data
        
    except Exception as e:
        return None

# ============================================================
# WORK PARSER
# ============================================================

def parse_work_line(line):
    """Parse a single line from works dump"""
    try:
        parts = line.strip().split('\t')
        
        if len(parts) < 5:
            return None
        
        if parts[0] != '/type/work':
            return None
        
        json_data = json.loads(parts[4])
        
        # Extract authors
        author_keys = []
        if 'authors' in json_data:
            for author in json_data['authors']:
                if isinstance(author, dict) and 'author' in author:
                    author_obj = author['author']
                    if isinstance(author_obj, dict) and 'key' in author_obj:
                        author_keys.append(author_obj['key'])
        
        work_data = {
            'work_id': parts[1],
            'title': safe_get(json_data, 'title', '').strip(),
            'first_publish_year': extract_year(safe_get(json_data, 'first_publish_date')),
            'created_at': parse_datetime(safe_get(json_data, 'created')),
            'author_keys': author_keys
        }
        
        return work_data
        
    except Exception as e:
        return None

# ============================================================
# AUTHOR PARSER
# ============================================================

def parse_author_line(line):
    """Parse a single line from authors dump"""
    try:
        parts = line.strip().split('\t')
        
        if len(parts) < 5:
            return None
        
        if parts[0] != '/type/author':
            return None
        
        json_data = json.loads(parts[4])
        
        # Extract bio
        bio = None
        if 'bio' in json_data:
            if isinstance(json_data['bio'], dict) and 'value' in json_data['bio']:
                bio = json_data['bio']['value']
            elif isinstance(json_data['bio'], str):
                bio = json_data['bio']
        
        author_data = {
            'author_key': parts[1],
            'name': safe_get(json_data, 'name', '').strip(),
            'birth_date': safe_get(json_data, 'birth_date'),
            'death_date': safe_get(json_data, 'death_date'),
            'bio': bio
        }
        
        if not author_data['name']:
            return None
        
        return author_data
        
    except Exception as e:
        return None

# ============================================================
# RATING PARSER
# ============================================================

def parse_rating_line(line):
    """Parse a single line from ratings dump (TSV format)"""
    try:
        parts = line.strip().split('\t')
        
        if len(parts) < 4:
            return None
        
        work_id = parts[0].strip()
        edition_id = parts[1].strip() if parts[1].strip() else None
        
        # Parse rating value
        try:
            rating = float(parts[2].strip())
            if rating < 1 or rating > 5:
                return None
        except:
            return None
        
        # Parse date
        try:
            rated_at = datetime.fromisoformat(parts[3].strip()).date()
        except:
            return None
        
        if not work_id:
            return None
        
        return {
            'work_id': work_id,
            'edition_id': edition_id,
            'rating': rating,
            'rated_at': rated_at
        }
        
    except Exception as e:
        return None

# ============================================================
# READING LOG PARSER
# ============================================================

def parse_reading_log_line(line):
    """Parse a single line from reading log dump (TSV format)"""
    try:
        parts = line.strip().split('\t')
        
        if len(parts) < 4:
            return None
        
        work_id = parts[0].strip()
        edition_id = parts[1].strip() if parts[1].strip() else None
        shelf = parts[2].strip()
        
        # Validate shelf
        valid_shelves = ['Want to Read', 'Currently Reading', 'Already Read']
        if shelf not in valid_shelves:
            return None
        
        # Parse date
        try:
            shelved_at = datetime.fromisoformat(parts[3].strip()).date()
        except:
            return None
        
        if not work_id:
            return None
        
        return {
            'work_id': work_id,
            'edition_id': edition_id,
            'shelf': shelf,
            'shelved_at': shelved_at
        }
        
    except Exception as e:
        return None

# ============================================================
# TESTING
# ============================================================

if __name__ == '__main__':
    print("✅ Complete parser module loaded successfully!")
    print("\nAvailable parsers:")
    print("  - parse_edition_line(line)")
    print("  - parse_work_line(line)")
    print("  - parse_author_line(line)")
    print("  - parse_rating_line(line)")
    print("  - parse_reading_log_line(line)")