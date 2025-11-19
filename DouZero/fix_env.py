python << 'EOF'
#!/usr/bin/env python3
"""自动修复env.py为2人制"""

import re

print("=" * 80)
print("开始修复env.py为2人制斗地主")
print("=" * 80)

with open('/home/aaa/DouZero/douzero/env/env.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 改动1：修改Card2Column字典
print("\n[1/5] 修改Card2Column字典...")
for i, line in enumerate(lines):
    if 'Card2Column = {3: 0,' in line:
        lines[i] = "Card2Column = {5: 0, 6: 1, 7: 2, 8: 3, 9: 4, 10: 5, 11: 6, 12: 7,\n"
        lines[i+1] = "               13: 8, 14: 9, 17: 10}\n"
        break

# 改动2：修改deck初始化
print("[2/5] 修改deck初始化...")
for i, line in enumerate(lines):
    if 'for i in range(3, 15):' in line:
        lines[i] = 'for i in range(5, 15):  # 移除3、4\n'
        break

# 改动3：修改reset()中的卡牌分配
print("[3/5] 修改reset()方法...")
for i, line in enumerate(lines):
    if "card_play_data = {'landlord': _deck[:20]," in line:
        # 找到这个字典定义的结束
        j = i
        while j < len(lines) and '}' not in lines[j]:
            j += 1
        
        # 替换这段代码
        new_code = [
            "        # 随机废弃9张牌\n",
            "        waste_cards = _deck[:9]\n",
            "        available_cards = _deck[9:]  # 37张可用\n",
            "        \n",
            "        card_play_data = {'landlord': available_cards[:17],\n",
            "                          'farmer': available_cards[17:34],\n",
            "                          'three_landlord_cards': available_cards[34:37],\n",
            "                          }\n",
        ]
        lines[i:j+1] = new_code
        break

# 改动4：修改_cards2array返回维度
print("[4/5] 修改_cards2array函数...")
for i, line in enumerate(lines):
    if 'return np.zeros(54, dtype=np.int8)' in line:
        lines[i] = line.replace('54', '46')
        break

# 改动5：修改get_obs函数和替换位置名
print("[5/5] 修改get_obs函数和位置引用...")
for i, line in enumerate(lines):
    # 替换get_obs中的逻辑
    if "elif infoset.player_position == 'landlord_up':" in line:
        lines[i] = "    elif infoset.player_position == 'farmer':\n"
        lines[i+1] = "        return _get_obs_farmer(infoset)\n"
    
    # 删除landlord_down的引用
    if "elif infoset.player_position == 'landlord_down':" in line:
        lines[i] = ""
        lines[i+1] = ""
    
    # 替换所有位置引用
    if "'landlord_up'" in line:
        lines[i] = line.replace("'landlord_up'", "'farmer'")
    if "'landlord_down'" in line:
        lines[i] = line.replace("'landlord_down'", "'farmer'")

# 清理空行
lines = [line for line in lines if line.strip() or line == '\n']

# 保存
with open('/home/aaa/DouZero/douzero/env/env.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("\n" + "=" * 80)
print("✓ env.py基本改动完成！")
print("=" * 80)

EOF

