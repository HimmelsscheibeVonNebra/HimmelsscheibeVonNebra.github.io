for a,modulus in ((17,43),(6,15)):
    inverses = [x for x in range(modulus) if a*x % modulus == 1]
    print(a,modulus,inverses)
