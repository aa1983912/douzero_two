'EOF'
#!/usr/bin/env python3
"""
AI vs 随机策略对战测试脚本
- 每局随机分配AI和随机策略的角色
- 输出详细的出牌分析和游戏统计
"""

import torch
import numpy as np
from douzero.env import Env
import json
from datetime import datetime

class AgentNet(torch.nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.fc1 = torch.nn.Linear(input_dim, 256)
        self.fc2 = torch.nn.Linear(256, 256)
        self.fc3 = torch.nn.Linear(256, 128)
        self.fc4 = torch.nn.Linear(128, 1)
    
    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        x = torch.relu(self.fc3(x))
        return self.fc4(x)

device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')

# 加载训练好的模型
print("=" * 80)
print("加载训练好的AI模型...")
print("=" * 80)

agents = {
    'landlord': AgentNet(279).to(device),
    'farmer': AgentNet(216).to(device)
}

try:
    agents['landlord'].load_state_dict(torch.load('models_simple/landlord_1000.pth'))
    agents['farmer'].load_state_dict(torch.load('models_simple/farmer_1000.pth'))
    print("✓ 模型加载成功")
except:
    print("⚠️ 模型加载失败，使用随机初始化")

for agent in agents.values():
    agent.eval()

# 初始化环境
env = Env(objective='train')

# 统计数据
stats = {
    'total_games': 100,
    'ai_as_landlord': {'wins': 0, 'losses': 0, 'total': 0},
    'ai_as_farmer': {'wins': 0, 'losses': 0, 'total': 0},
    'game_logs': []
}

print(f"\n开始 {stats['total_games']} 局对战...")
print("=" * 80)

for game_num in range(stats['total_games']):
    obs = env.reset()
    
    # 随机决定谁是AI：1=AI是地主, 0=AI是农民
    ai_position = np.random.choice(['landlord', 'farmer'])
    random_position = 'farmer' if ai_position == 'landlord' else 'landlord'
    
    game_log = {
        'game_id': game_num + 1,
        'ai_position': ai_position,
        'random_position': random_position,
        'moves': [],
        'winner': None,
        'final_reward': 0
    }
    
    move_count = 0
    
    while True:
        legal_actions = obs['legal_actions']
        if not legal_actions:
            break
        
        position = obs['position']
        move_count += 1
        
        # 判断是AI还是随机策略
        if position == ai_position:
            # AI出牌
            x_input = torch.FloatTensor(obs['x_no_action']).unsqueeze(0).to(device)
            
            with torch.no_grad():
                values = []
                for action in legal_actions:
                    value = agents[position](x_input)
                    values.append(value.item())
                
                best_idx = np.argmax(values)
                action = legal_actions[best_idx]
                ai_choice_value = values[best_idx]
            
            strategy = "AI决策"
            decision_value = f"{ai_choice_value:.4f}"
        else:
            # 随机策略出牌
            best_idx = np.random.randint(0, len(legal_actions))
            action = legal_actions[best_idx]
            strategy = "随机策略"
            decision_value = "-"
        
        # 记录出牌信息
        move_info = {
            'move': move_count,
            'player': position,
            'strategy': strategy,
            'decision_value': decision_value,
            'action_idx': best_idx,
            'total_actions': len(legal_actions)
        }
        
        game_log['moves'].append(move_info)
        
        # 执行动作
        obs, reward, done, info = env.step(action)
        
        if done:
            game_log['final_reward'] = float(reward)
            
            # 判断胜负
            if reward > 0:
                winner = ai_position
                game_log['winner'] = winner
                if ai_position == 'landlord':
                    stats['ai_as_landlord']['wins'] += 1
                else:
                    stats['ai_as_farmer']['wins'] += 1
            else:
                winner = random_position
                game_log['winner'] = winner
                if ai_position == 'landlord':
                    stats['ai_as_landlord']['losses'] += 1
                else:
                    stats['ai_as_farmer']['losses'] += 1
            
            # 更新总数
            stats['ai_as_landlord']['total'] += (1 if ai_position == 'landlord' else 0)
            stats['ai_as_farmer']['total'] += (1 if ai_position == 'farmer' else 0)
            
            break
    
    stats['game_logs'].append(game_log)
    
    # 实时输出进度
    if (game_num + 1) % 10 == 0:
        ai_landlord_wr = (stats['ai_as_landlord']['wins'] / max(stats['ai_as_landlord']['total'], 1) * 100) if stats['ai_as_landlord']['total'] > 0 else 0
        ai_farmer_wr = (stats['ai_as_farmer']['wins'] / max(stats['ai_as_farmer']['total'], 1) * 100) if stats['ai_as_farmer']['total'] > 0 else 0
        
        print(f"\n游戏 {game_num + 1}/{stats['total_games']}")
        print(f"  地主胜率 (AI): {stats['ai_as_landlord']['wins']}/{stats['ai_as_landlord']['total']} = {ai_landlord_wr:.1f}%")
        print(f"  农民胜率 (AI): {stats['ai_as_farmer']['wins']}/{stats['ai_as_farmer']['total']} = {ai_farmer_wr:.1f}%")
        print(f"  总胜率 (AI): {(stats['ai_as_landlord']['wins'] + stats['ai_as_farmer']['wins'])}/{game_num + 1} = {((stats['ai_as_landlord']['wins'] + stats['ai_as_farmer']['wins']) / (game_num + 1) * 100):.1f}%")

# 最终统计
print("\n" + "=" * 80)
print("对战测试完成！")
print("=" * 80)

total_wins = stats['ai_as_landlord']['wins'] + stats['ai_as_farmer']['wins']
total_games = stats['total_games']
overall_wr = total_wins / total_games * 100

landlord_wr = (stats['ai_as_landlord']['wins'] / stats['ai_as_landlord']['total'] * 100) if stats['ai_as_landlord']['total'] > 0 else 0
farmer_wr = (stats['ai_as_farmer']['wins'] / stats['ai_as_farmer']['total'] * 100) if stats['ai_as_farmer']['total'] > 0 else 0

print(f"\n📊 最终统计结果:")
print(f"  总对战局数: {total_games}")
print(f"  AI总胜场: {total_wins}/{total_games}")
print(f"  AI总胜率: {overall_wr:.2f}%")
print(f"\n🎭 角色分析:")
print(f"  AI作为地主: {stats['ai_as_landlord']['wins']}/{stats['ai_as_landlord']['total']} = {landlord_wr:.2f}%")
print(f"  AI作为农民: {stats['ai_as_farmer']['wins']}/{stats['ai_as_farmer']['total']} = {farmer_wr:.2f}%")

# 输出详细游戏日志示例
print(f"\n📋 前3局详细分析:")
print("=" * 80)

for idx in range(min(3, len(stats['game_logs']))):
    log = stats['game_logs'][idx]
    print(f"\n第 {log['game_id']} 局:")
    print(f"  AI角色: {log['ai_position']} | 随机角色: {log['random_position']}")
    print(f"  获胜方: {log['winner']} | 奖励: {log['final_reward']}")
    print(f"  总出牌轮数: {len(log['moves'])}")
    print(f"  出牌分析:")
    
    for move in log['moves'][:10]:  # 显示前10步
        print(f"    轮 {move['move']:2d}: {move['player']:8s} -> {move['strategy']:8s} | 决策值: {move['decision_value']:>8s} | 选项数: {move['total_actions']}")
    
    if len(log['moves']) > 10:
        print(f"    ... (共 {len(log['moves'])} 步)")

# 保存完整日志
log_file = f"battle_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(log_file, 'w', encoding='utf-8') as f:
    json.dump(stats, f, indent=2, ensure_ascii=False)
print(f"\n✓ 完整日志已保存: {log_file}")

print("=" * 80)
EOF