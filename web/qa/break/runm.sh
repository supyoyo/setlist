for s in 11 12 13; do for k in in out own inhome outhome; do timeout 900 python3 monkey.py $k $s 220; done; done > out/monkey.log 2>&1
