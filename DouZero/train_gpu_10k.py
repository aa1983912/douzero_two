#!/usr/bin/env python3
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from douzero.env import Env
import os

class AgentNet(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.fc1 = nn.Linear(input_dim, 256)
        self.fc2 = nn.Linear(256, 256)
        self.fc3 = nn.Linear(256, 128)
        self.fc4 = nn.Linear(128, 1)
    
    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        x = torch.relu(self.fc3(x))
        return self.fc4(x)

device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
print(f"使用设备: {device}")

env = Env(objective='train')

# 为每个角色创建独立网络
agents = {
    'landlord': AgentNet(279).to(device),
    'farmer': AgentNet(216).to(device)
}

optimizers = {
    'landlord': optim.Adam(agents['landlord'].parameters(), lr=0.0001),
    'farmer': optim.Adam(agents['farmer'].parameters(), lr=0.0001)
}

total_games = 10000
print(f"开始训练 {total_games} 局...")
print("=" * 80)

for game_num in range(total_games):
    obs = env.reset()
    episode_data = []
    
    while True:
        legal_actions = obs['legal_actions']
        if not legal_actions:
            break
        
        action = legal_actions[np.random.randint(0, len(legal_actions))]
        episode_data.append((obs, action))
        obs, reward, done, info = env.step(action)
        
        if done:
            for obs_t, _ in episode_data:
                position = obs_t['position']
                x_input = torch.FloatTensor(obs_t['x_no_action']).unsqueeze(0).to(device)
                target = torch.FloatTensor([reward]).to(device)
                
                optimizers[position].zero_grad()
                pred = agents[position](x_input)
                loss = (pred - target) ** 2
                loss.backward()
                optimizers[position].step()
            break
    
    if (game_num + 1) % 100 == 0:
        print(f"游戏 {game_num+1}/{total_games}, 奖励: {reward:.2f}")
        os.makedirs('models_simple', exist_ok=True)
        for name, agent in agents.items():
            torch.save(agent.state_dict(), f'models_simple/{name}_{game_num+1}.pth')
        print(f"  ✓ 模型已保存")

print("=" * 80)
print("✓ 训练完成！")
