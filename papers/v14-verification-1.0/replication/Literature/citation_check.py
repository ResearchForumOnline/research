"""Refresh public citation metadata. Python 3.10+ and no API key required.
Usage: python citation_check.py output_directory
The destination must be empty. Service coverage and rate limits change over time.
"""
from collections import Counter
from pathlib import Path
import csv, json, re, sys, time, urllib.request
seeds = {'BSSS':'10.1109/18.59932','Witsenhausen':'10.1109/TIT.1976.1055607'}
openalex_seeds = {'BSSS':'W2041588219', 'Witsenhausen':'W2071801393', 'Wan-Perkowski':'W4242078819',
                  'Orlitsky-Roche':'W2164651000', 'Meng-Ramamoorthy':'W4391556583'}
def download(url):
    for delay in (2,6,15,30):
        try:
            with urllib.request.urlopen(url,timeout=32) as response:
                return json.load(response)
        except Exception as e:
            print(url,str(e),flush=True)
            if delay==30: raise
            time.sleep(delay)
def fetch(doi):
    offset=0
    seed = doi if doi.startswith('arXiv:') else 'DOI:'+doi
    while True:
        url=f'https://api.semanticscholar.org/graph/v1/paper/{seed}/citations?fields=title,year,externalIds&limit=500&offset={offset}'
        data=download(url)
        for x in data['data']:
            a=x['citingPaper']
            ext=a.get('externalIds') or {}
            yield (a.get('paperId') or '',a.get('year') or '',ext.get('DOI',''),a.get('title') or '')
        if not data.get('next'): break
        offset=data['next']
        time.sleep(1.1)
def fetch_openalex(seed):
    page=1
    while True:
        url=f'https://api.openalex.org/works?filter=cites:{seed}&per_page=200&page={page}&select=id,doi,title,publication_date,abstract_inverted_index'
        response=download(url)
        for rec in response['results']:
            ix=rec.get('abstract_inverted_index') or {}
            abstract=' '.join(t for _,t in sorted((pos,token) for token in ix for pos in ix[token]))
            yield rec['id'],rec['publication_date'],rec['doi'],rec['title'] or '',abstract
        if response['meta']['count']<=page*200:break
        page+=1
        time.sleep(0.5)
searches=[('burst',r'burst|erasure|interleav|coordinate permut|information set|single.window|adjacent independence|systematic.*constant.weight|constant.weight.*systematic|consecutive orthogonal|consecutive covering|hadamard|14[, ]+6[, ]+7|14[, ]+42|subcode|packing design'),
          ('directions',r'\bxor\b|bitwise|exclusive.or|difference pattern|change mask|constant.weight|octahedr|gram (matrix|kernel)|inner product|dot product|signed direct|v14|zmath|six label|six message|chromatic number six|one.shot.*function|function.*one.shot|functional.*side information|function computation with side information')]
def main(dest):
    p=Path(dest)
    p.mkdir(exist_ok=True)
    if any(p.iterdir()):raise SystemExit('Please use an empty output directory.')
    with (p/'citation_titles.csv').open('x',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out)
        w.writerow(['seed','year','paper_id','doi','title','matched_terms_group'])
        for k,v in seeds.items():
            rows=list(fetch(v))
            group_counts=Counter()
            for pid,year,doi,title in rows:
                matched=','.join(name for name,pat in searches if re.search(pat,title,re.I))
                group_counts[matched]+=1
                w.writerow([k,year,pid,doi,title,matched])
            out.flush()
            print(k,len(rows),group_counts,flush=True)
            time.sleep(1.3)
def openalex(dest):
    p=Path(dest)
    p.mkdir(exist_ok=True)
    with (p/'openalex_matches.csv').open('x',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out)
        w.writerow(['seed','publication_date','openalex_id','doi','title','indexed_abstract','matched_groups'])
        for k,v in openalex_seeds.items():
            rows=list(fetch_openalex(v))
            group_counts=Counter()
            for pid,date,doi,title,abstract in rows:
                matched=','.join(name for name,pat in searches if re.search(pat,title+' '+abstract,re.I))
                group_counts[matched]+=1
                w.writerow([k,date,pid,doi,title,int(bool(abstract)),matched])
            out.flush()
            print(k,len(rows),group_counts,flush=True)
            time.sleep(0.5)
if __name__=='__main__':
    if '--openalex-only' not in sys.argv:main(sys.argv[1])
    openalex(sys.argv[1])
