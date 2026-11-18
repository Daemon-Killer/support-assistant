actual = (1,1,1,0,0,0,0,0,0,0)
predicted = (0,0,0,0,0,0,0,0,0,0)
def results(actual,predicted):
    tp=0
    fn=0
    tn=0
    fp=0
    if len(actual)!=len(predicted):
        raise ValueError("actual and predicted tuples are unequal")
    for i,j in zip(actual,predicted):
        if  i==j:
            if i==1:
                tp+=1
            else:
                tn+=1
        else:
            if i==1:
                fn+=1
            else:
                fp+=1
    return tp,tn,fp,fn
tp,tn,fp,fn = results(actual,predicted)
precision = tp/(tp+fp) if tp+fp>0 else 0.0
recall   = tp/(tp+fn) if tp+fn>0 else 0.0
f1  = 2*tp/(2*tp+fp+fn) if tp+fp+fn>0 else 0.0 # no need to check for 2*tp because tp will always be >=0
accuracy = (tp+tn)/10 #here because of hard code we know its 10 else you could take tp+tn+fp+fn because it will equal to total sample size 
print(f"precision:{precision} recall:{recall} f1:{f1} accuracy:{accuracy}")

