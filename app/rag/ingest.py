from app.rag.retrieval import store,CHUNKS
if __name__=='__main__':
 c=store(); print(f'Indexed {c.count()} of {len(CHUNKS)} chunks')
