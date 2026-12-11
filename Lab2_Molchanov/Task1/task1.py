import sys

def median(arr):
    n = len(arr)
    if n % 2 == 1:
        return arr[n//2]
    else:
        return (arr[n//2 - 1] + arr[n//2]) / 2

def solve():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    n = int(data[0])
    nums = list(map(int, data[1:n+1]))
    sorted_nums = sorted(nums)
    q2 = median(sorted_nums)
    if n % 2 == 1:
        lower = sorted_nums[:n//2]
        upper = sorted_nums[n//2+1:]
    else:
        lower = sorted_nums[:n//2]
        upper = sorted_nums[n//2:]
    q1 = median(lower)
    q3 = median(upper)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    count = sum(1 for x in nums if x < lower_bound or x > upper_bound)
    print(count)

if __name__ == "__main__":
    solve()