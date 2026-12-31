"""Directed map discovery. Controller sees one local scratch cell only."""
from collections import deque
import random

def walk(capacity, random_policy=False, seed=0):
    # At most capacity names and 2*capacity transitions, BFS over known links.
    # No inverse controls, graph access, n, starting index or reset.
    rng=random.Random(seed)
    table=[]
    previous=None
    label=yield
    while True:
        write=0
        if not label:
            if len(table)==capacity:
                return None
            table.append([0,0])
            write=label=len(table)
        if previous is not None:
            v,a=previous
            table[v-1][a]=label
        queue=deque([(label,None)])
        visited={label}
        move=None
        while queue and move is None:
            i,first=queue.popleft()
            for a,j in enumerate(table[i-1]):
                direction=a if first is None else first
                if not j:
                    move=direction
                    break
                if j not in visited:
                    visited.add(j)
                    queue.append((j,direction))
        if move is None:
            if any(0 in row for row in table):
                return None
            return table
        if random_policy:
            move=rng.randrange(2)
        previous=label,move
        label=yield write,move
