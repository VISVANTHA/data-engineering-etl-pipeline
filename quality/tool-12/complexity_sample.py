# -*- coding: utf-8 -*-
def nested(x):
    total = 0
    for i in range(x):
        if i % 2 == 0:
            for j in range(i):
                if j % 3 == 0:
                    total += j
                else:
                    total -= 1
        else:
            total += i
    return total
