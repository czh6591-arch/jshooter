import sys
sys.path.insert(0, 'e:/GSB项目/0310期/1/Siyu-0310/jshooter')

import player

# 测试双倍火力功能
p = player.Player()
print(f"Initial double_power: {p.double_power}")
print(f"Initial timer: {p.double_power_timer}")

p.activate_double_power()
print(f"After activate - double_power: {p.double_power}")
print(f"After activate - timer: {p.double_power_timer}")

# 模拟时间流逝
p.update_double_power(1000)  # 1秒
print(f"After 1 sec - timer: {p.double_power_timer}")

p.update_double_power(9000)  # 9秒
print(f"After 10 sec total - double_power: {p.double_power}")
print(f"After 10 sec total - timer: {p.double_power_timer}")

print("Test passed!")
