# valx = int(input("Введите число вклада: "))
# cnt_year = 0
# mn  =  int(input("Введите число процента:"))
# x = (100 + mn) / 100#Множитель
# while valx < (100**3):
#     valx *= x
#     cnt_year += 1
# print(valx)
# print(cnt_year)
def task23(start,end):
    if start > end:
        return 0
    if start == end:
        return 1
    if start < end:
        return task23(start+2,end) + task23(start+5,end)
print(task23(1,20))