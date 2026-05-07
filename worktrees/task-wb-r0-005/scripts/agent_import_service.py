from pathlib import Path
def init():
    Path('memory/external_agents/inbox').mkdir(parents=True, exist_ok=True)
    print('[OK] agent import initialized')
if __name__=='__main__':
    init()
