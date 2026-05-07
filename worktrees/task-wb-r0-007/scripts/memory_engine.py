from pathlib import Path
def init_memory():
    for p in ['memory/blueprint','memory/lessons','memory/releases']:
        Path(p).mkdir(parents=True, exist_ok=True)
    print('[OK] memory initialized')
if __name__=='__main__':
    init_memory()
