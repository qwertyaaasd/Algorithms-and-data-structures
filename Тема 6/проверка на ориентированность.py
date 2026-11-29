n = int(input())
mat = []
for _ in range(n):
    mat.append(list(map(int, input().split())))

flag = True
for i in range(n):
    for j in range(n):
        if i == j:
            if mat[i][j] == 1:
                flag = False
                break
        if mat[i][j] != mat[j][i]:
            flag = False
            break

if flag:
    print('YES')
else:
    print('NO')