from decimal import Decimal, ROUND_HALF_UP

def calculate(kind, principal, rate, years):
    p,r,y=map(lambda v: Decimal(str(v)), (principal,rate,years))
    if not all(v.is_finite() for v in (p,r,y)) or not (0<=p<=10**12 and 0<=r<=100 and 0<y<=50):
        raise ValueError('Invalid calculator inputs')
    n=int(y*12)
    if n<1: raise ValueError('Minimum duration is one month')
    m=r/1200
    if kind=='emi': result=p/n if not m else p*m/(1-(1+m)**(-n))
    elif kind=='sip': result=p*n if not m else p*((1+m)**n-1)/m
    elif kind=='fd': result=p*(1+r/400)**(n//3) if n%3==0 else p*(1+m)**n
    elif kind=='simple': result=p*(1+r*y/100)
    elif kind=='compound': result=p*(1+m)**n
    else: raise ValueError('Unknown calculator')
    return result.quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
