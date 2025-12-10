import json
import psycopg2

conn = psycopg2.connect(dbname='openlibrary', user='atharvanegi', host='localhost')
cur = conn.cursor()

works_file = '/Users/atharvanegi/Downloads/ol_dump_works_2025-09-30.txt'

batch = []
line_num = 0
sample_work_ids = []

with open(works_file, 'r', encoding='utf-8') as f:
    for line in f:
        line_num += 1
        if line_num > 1000:
            break
        
        try:
            parts = line.strip().split('\t')
            if len(parts) < 5 or parts[0] != '/type/work':
                continue
            
            data = json.loads(parts[4])
            work_id = parts[1]
            
            if len(sample_work_ids) < 5:
                sample_work_ids.append(work_id)
            
            if 'authors' not in data:
                continue
            
            for idx, author_entry in enumerate(data['authors']):
                if isinstance(author_entry, dict) and 'author' in author_entry:
                    author_ref = author_entry['author']
                    
                    if isinstance(author_ref, dict) and 'key' in author_ref:
                        author_key = author_ref['key']
                        
                        batch.append((work_id, 999, idx + 1)) 
                        
        except:
            continue

for wid in sample_work_ids:
    print(f"  '{wid}'")

for wid in sample_work_ids[:3]:
    cur.execute("SELECT COUNT(*) FROM work WHERE work_id = %s", [wid])
    count = cur.fetchone()[0]
    print(f"  '{wid}': {count} matches")

cur.close()
conn.close()