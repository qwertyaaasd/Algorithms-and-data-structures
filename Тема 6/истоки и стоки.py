n = int(input())
mat = []
for _ in range(n):
    mat.append(list(map(int, input().split())))

ist = [i + 1 for i in range(n)]
st = []
for i in range(n):
    is_st = True
    for j in range(n):
        if mat[i][j] != 0:
            is_st = False
            break
    if is_st:
        st.append(i + 1)

    for j in range(n):
        if mat[i][j] != 0 and (j + 1) in ist:
            ist.remove(j + 1)

print(len(ist))
for el in ist:
    print(el)
print(len(st))
for el in st:
    print(el)