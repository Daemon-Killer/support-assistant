# simulate dot length and cosine similarity
a = (1,0)
b = (1,1)
c = (0,2)
def length(x):
    mag = dot(x,x) 
    return pow(mag,0.5)
def dot(a,b):
    if len(a)!=len(b):
        raise ValueError("Vectors are not of same size!")
    total = 0
    for x,y in zip(a,b):
        total+=x*y
    return total
def cosine(a,b):
    dotAB = dot(a,b)
    magA = length(a)
    magB = length(b)
    if magA==0 or magB==0:
        raise ValueError("Tried cosine similarity with a 0 vector")
    ans = dotAB/(magA*magB)
    return ans
dotAB = a[0]*b[0]+a[1]*b[1]
dotAC = a[0]*c[0]+a[1]*c[1]
dotBC = c[0]*b[0]+c[1]*b[1] # dot is commutative so both sides works fine 
magA = length(a)
magB = length(b)
magC = length(c)


