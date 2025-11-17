# File: scripts/test_parser.py
from parser import parse_edition_line
import sys

def test_parser(filename, num_lines=10):
    """Test parser on first N lines of file"""
    print(f"🧪 Testing parser on first {num_lines} lines of {filename}\n")
    print("="*70)
    
    successful = 0
    failed = 0
    
    with open(filename, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i >= num_lines:
                break
            
            result = parse_edition_line(line)
            
            if result:
                successful += 1
                print(f"\n✅ Line {i+1}: SUCCESS")
                print(f"   Edition ID: {result['edition_id']}")
                print(f"   Title: {result['title'][:60]}")
                if result['publish_year']:
                    print(f"   Year: {result['publish_year']}")
                if result['publishers']:
                    print(f"   Publishers: {result['publishers'][:2]}")
                if result['isbn_13']:
                    print(f"   ISBN-13: {result['isbn_13'][:2]}")
                if result['subjects']:
                    print(f"   Subjects: {len(result['subjects'])} subjects")
            else:
                failed += 1
                print(f"\n❌ Line {i+1}: FAILED TO PARSE")
    
    print("\n" + "="*70)
    print(f"📊 RESULTS:")
    print(f"   ✅ Successful: {successful}")
    print(f"   ❌ Failed: {failed}")
    print(f"   📈 Success Rate: {successful/num_lines*100:.1f}%")
    print("="*70)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        num_lines = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    else:
        filename = 'data/subset_editions.txt'
        num_lines = 10
    
    test_parser(filename, num_lines)
