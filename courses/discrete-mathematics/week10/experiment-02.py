coins, target = (1,3,4), 6
remain, greedy = target, []
for coin in sorted(coins, reverse=True):
    number, remain = divmod(remain, coin)
    greedy.extend([coin]*number)
optimal = [0] + [target+1]*target
for x in range(1,target+1):
    optimal[x] = min(optimal[x-c]+1 for c in coins if c<=x)
print("탐욕", greedy, "최적 개수", optimal[target])
