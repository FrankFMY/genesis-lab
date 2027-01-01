"""Generate the README figure from the reported fixed-history comparisons."""
import sys
from measurements import HERE, only, read


def figure():
    def x(rate):
        return 226+(rate-60)*20
    parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="304" viewBox="0 0 1040 304" role="img" aria-labelledby="title desc">
<title id="title">Old-target accuracy at fixed consultation times</title>
<desc id="desc">Selecting a source improves accuracy by 4.65 percentage points for a linked target and reduces it by 5.79 points for a decoupled target.</desc>
<rect width="1040" height="304" fill="#ffffff"/>
<g font-family="DejaVu Sans, Arial, sans-serif" fill="#162e40">
<text x="25" y="39" font-size="23" font-weight="bold">Accuracy after revision</text>
<circle cx="466" cy="31" r="7" fill="white" stroke="#4b6273" stroke-width="2.6"/>
<text x="484" y="38" font-size="18">Fair substitution</text>
<circle cx="712" cy="31" r="7" fill="#152838"/>
<text x="729" y="38" font-size="18">Selected source</text>
<path d="M25 61H1014" stroke="#becdd1"/>''']
    for tick in range(60,91,5):
        parts.append(f'<path d="M{x(tick)} 84V244" stroke="#d8e1e4"/>')
        parts.append(f'<text text-anchor="middle" x="{x(tick)}" y="274" font-size="17" fill="#435969">{tick}%</text>')
    parts.append('<text x="1008" y="90" text-anchor="end" font-size="16" fill="#435969">Change (pp)</text>')
    for i,(name,colour) in enumerate([('Linked target','#006862'),('Decoupled target','#a13f1f')]):
        r,=only(read('contrast'),weak=1,synthetic=i,accept=0)
        fair=100*float(r['fair'])
        selected=100*float(r['selected'])
        base=x(fair)
        chosen=x(selected)
        y=135+i*90
        delta=f'{selected-fair:+.2f}'.replace('-','−')
        parts.append(f'''<text x="25" y="{y+6}" font-size="19">{name}</text>
<path d="M{base:.2f} {y}H{chosen:.2f}" stroke="{colour}" stroke-width="4"/>
<circle cx="{base:.2f}" cy="{y}" r="8" fill="white" stroke="#4b6273" stroke-width="2.6"/>
<circle cx="{chosen:.2f}" cy="{y}" r="8.5" fill="{colour}"/>
<text x="{base:.2f}" y="{y-21}" text-anchor="middle" fill="#435969" font-size="17">{fair:.2f}%</text>
<text x="{chosen:.2f}" y="{y-21}" text-anchor="middle" fill="{colour}" font-weight="bold" font-size="17">{selected:.2f}%</text>
<text x="1008" y="{y+7}" font-size="23" text-anchor="end" fill="{colour}" font-weight="bold">{delta}</text>''')
    return '\n'.join(parts+['</g></svg>\n'])


if __name__=='__main__':
    dest=HERE/'comparison.svg'
    if sys.argv[1:]==['--check']:
        if dest.read_text(encoding='utf-8')!=figure():
            raise SystemExit('Figure differs from the archived contrast table.')
        print('README figure matches the contrast table.')
    elif len(sys.argv)==1:
        dest.write_text(figure(),encoding='utf-8')
    else:
        raise SystemExit('Usage: python figure.py [--check]')
