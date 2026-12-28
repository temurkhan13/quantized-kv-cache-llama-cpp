# Reads the Parquet files (needs pyarrow) and writes plain lines. Nothing is chosen here.
import glob,json,pyarrow.parquet as pq,sys
src=sys.argv[1]; out='sources'
n=0
with open(out+'/oolong_8_16_32k.jsonl','w',encoding='utf-8') as g:
    for f in sorted(glob.glob(src+'/pq/*.parquet')):
        for r in pq.read_table(f).to_pylist():
            if r['context_len'] in (8192,16384,32768) and r['answer_type'].split('.')[-1] in('LABEL','COMPARISON','USER'):
                r.pop('context_window_text_with_labels'); r['split']='validation' if 'valid' in f else 'test'; g.write(json.dumps(r,ensure_ascii=False)+'\n'); n+=1
print('oolong',n)
for s in('train','test'):
    t=pq.read_table(f'{src}/gsm_{s}.parquet').to_pylist()
    with open(out+f'/gsm_{s}.jsonl','w',encoding='utf-8') as g:
        for i,r in enumerate(t): g.write(json.dumps(dict(r,i=i),ensure_ascii=False)+'\n')
    print('gsm',s,len(t))
