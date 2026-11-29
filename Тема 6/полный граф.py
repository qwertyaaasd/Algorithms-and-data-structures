n, m = map(int, input().split())

mat = [[False if i != j else True for j in range(n)] for i in range(n)]
for _ in range(m):
    v, u = map(int, input().split())

    mat[v-1][u-1] = True
    mat[u-1][v-1] = True

if all(all(row) for row in mat):
    print('YES')
else:
    print('NO')