#!/usr/bin/env python3
"""安全地修复game.py"""

with open('/home/aaa/DouZero/douzero/env/game.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("=" * 70)
print("开始修复game.py（安全方法）")
print("=" * 70)

# 修复1：第6-9行，修改bombs列表
print("\n[1/5] 修改bombs列表...")
new_bombs_lines = [
    "bombs = [[5, 5, 5, 5], [6, 6, 6, 6],\n",
    "         [7, 7, 7, 7], [8, 8, 8, 8], [9, 9, 9, 9], [10, 10, 10, 10],\n",
    "         [11, 11, 11, 11], [12, 12, 12, 12], [13, 13, 13, 13], [14, 14, 14, 14],\n",
    "         [17, 17, 17, 17], [20, 30]]\n",
]
# 找到bombs定义的开始和结束
bombs_start = None
bombs_end = None
for i, line in enumerate(lines):
    if line.startswith('bombs = '):
        bombs_start = i
    if bombs_start is not None and bombs_end is None and i > bombs_start and line.startswith('class '):
        bombs_end = i
        break

if bombs_start is not None:
    # 删除旧的bombs定义
    for i in range(bombs_start, bombs_end if bombs_end else len(lines)):
        if lines[i].strip().startswith('[') or lines[i].strip().startswith(']'):
            continue
        if i > bombs_start and not lines[i].startswith(' ') and not lines[i].startswith('['):
            bombs_end = i
            break
    
    # 替换
    lines[bombs_start:i] = new_bombs_lines

print("✓ bombs列表已修改")

# 修复2：替换所有'landlord_up'和'landlord_down'为'farmer'
print("[2/5] 替换位置名...")
new_lines = []
for line in lines:
    # 替换字典定义中的位置
    if "'landlord_up'" in line and "'landlord_down'" in line:
        line = line.replace("'landlord_up': []", "").replace(",\n                       'landlord_down': []", "")
        line = line.replace("'landlord_up':", "'farmer':")
    elif "'landlord_up'" in line:
        line = line.replace("'landlord_up'", "'farmer'")
    elif "'landlord_down'" in line:
        line = line.replace("'landlord_down'", "'farmer'")
    
    # 替换InfoSet定义
    if "InfoSet('landlord_up')" in line or "InfoSet('landlord_down')" in line:
        line = line.replace("'landlord_up': InfoSet('landlord_up'),\n                         'landlord_down': InfoSet('landlord_down')", "'farmer': InfoSet('farmer')")
        line = line.replace("'landlord_up'", "'farmer'")
        line = line.replace("'landlord_down'", "'farmer'")
    
    # 替换循环中的位置列表
    if "for pos in ['landlord', 'landlord_up', 'landlord_down']" in line:
        line = line.replace(
            "for pos in ['landlord', 'landlord_up', 'landlord_down']",
            "for pos in ['landlord', 'farmer']"
        )
    
    # 替换get_acting_player_position中的逻辑
    new_lines.append(line)

lines = new_lines
print("✓ 位置名已替换")

# 修复3：修改compute_player_utility的奖励值
print("[3/5] 修改奖励函数...")
for i, line in enumerate(lines):
    if "'landlord': 2," in line:
        lines[i] = line.replace("'landlord': 2,", "'landlord': 1,")
    if "'landlord': -2," in line:
        lines[i] = line.replace("'landlord': -2,", "'landlord': -1,")

print("✓ 奖励函数已修改")

# 修复4：修改update_num_wins_scores中的base_score
print("[4/5] 修改分数计算...")
for i, line in enumerate(lines):
    if "base_score = 2 if pos == 'landlord' else 1" in line:
        lines[i] = line.replace(
            "base_score = 2 if pos == 'landlord' else 1",
            "base_score = 1  # 2人制统一基础分数"
        )

print("✓ 分数计算已修改")

# 修复5：修改get_acting_player_position
print("[5/5] 修改玩家轮转逻辑...")
in_get_acting = False
for i, line in enumerate(lines):
    if "def get_acting_player_position" in line:
        in_get_acting = True
        continue
    
    if in_get_acting and "self.acting_player_position = 'landlord_down'" in line:
        lines[i] = line.replace("'landlord_down'", "'farmer'")
        # 删除下一行的landlord_up处理
        if i + 2 < len(lines) and "landlord_up" in lines[i + 2]:
            lines[i + 1] = ""  # 删除elif那行
            lines[i + 2] = ""  # 删除landlord_up赋值
            lines[i + 3] = "            self.acting_player_position = 'landlord'\n"
        break

print("✓ 玩家轮转逻辑已修改")

# 修复所有缩进问题
print("\n[额外] 修复缩进...")
new_lines = []
for line in lines:
    if line.strip():  # 非空行
        line = line.replace('\t', '    ')  # 替换Tab为4个空格
    new_lines.append(line)

lines = new_lines

# 写回文件
with open('/home/aaa/DouZero/douzero/env/game.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("\n" + "=" * 70)
print("✓ 所有改动已完成！")
print("=" * 70)

# 验证
print("\n验证中...")
try:
    from douzero.env.game import GameEnv, bombs
    print("✓ game.py 导入成功")
    print(f"✓ bombs列表: {len(bombs)}个炸弹")
    print(f"✓ 第一个: {bombs[0]}")
except SyntaxError as e:
    print(f"❌ 语法错误: {e}")
except Exception as e:
    print(f"❌ 导入错误: {e}")

