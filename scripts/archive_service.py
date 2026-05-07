from pathlib import Path
def archive_round(round_code='R000'):
    p=Path('archives')/f'{round_code}_review_package'
    p.mkdir(parents=True, exist_ok=True)
    (p/'ROUND_SUMMARY.md').write_text('# summary')
    print('[OK]', p)
if __name__=='__main__':
    archive_round()
