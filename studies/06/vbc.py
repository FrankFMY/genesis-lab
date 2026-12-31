"""Recompute ratios from rounded published summary statistics. No pooling and no raw data."""
import csv
rows=[('Guo et al.','https://arxiv.org/pdf/2506.20516',1.807,.010,[.490,.492,.825]),('Richter et al.','https://arxiv.org/pdf/2506.16949',1.8328,.0045,[]),('Qu et al.','https://arxiv.org/pdf/2508.04643',1.8090,.0024,[.4846,.4895,.8348])]
with open('vbc.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['group','source','reported','sd','bound','arithmetic_ratio','rounded_term_sum'])
    for name,url,m,sd,parts in rows:
        w.writerow([name,url,m,sd,1.75,round((m-1.75)/sd,5),round(sum(parts),5) if parts else ''])
