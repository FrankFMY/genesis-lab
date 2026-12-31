from checkg import *
def selected():
    a=[r for r in rows('born0.csv') if (r['batch'],r['trial'],r['site'])==('395','7024','22')]
    return dict(zip(('G','H0','H1'),a+rows('both0.csv')+rows('both1.csv')))
if __name__=='__main__':
    with (OUT/'selected.txt').open('w') as f:
        for name,r in selected().items():print(name,r['entry'],r['initial_rules'],file=f)
