#!/usr/bin/env python3
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from douzero.env import Env
import os

class SimpleAgent(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(279, 256)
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

agent_landlord = SimpleAgent().to(device)
agent_farmer = SimpleAgent().to(device)

optimizer_l = optim.Adam(agent_landlord.parameters(), lr=0.0001)
optimizer_f = optim.Adam(agent_farmer.parameters(), lr=0.0001)

total_games = 1000
print(f"开始训练 {total_games} 局游戏...")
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
            for obs_t, action_t in episode_data:
                position = obs_t['position']
                x_input = torch.FloatTensor(obs_t['x_no_action']).unsqueeze(0).to(device)
                target = torch.FloatTensor([reward]).to(device)
                
                if position == 'landlord':
                    optimizer_l.zero_grad()
                    pred = agent_landlord(x_input)
                    loss = (pred - target) ** 2
                    loss.backward()
                    optimizer_l.step()
                else:
                    optimizer_f.zero_grad()
                    pred = agent_farmer(x_input)
                    loss = (pred - target) ** 2
                    loss.backward()
                    optimizer_f.step()
            break
    
    if (game_num + 1) % 100 == 0:
        print(f"游戏 {game_num+1}/{total_games}, 最终奖励: {reward:.2f}")
        os.makedirs('models_simple', exist_ok=True)
        torch.save(agent_landlord.state_dict(), f'models_simple/landlord_{game_num+1}.pth')
        torch.save(agent_farmer.state_dict(), f'models_simple/farmer_{game_num+1}.pth')
        print(f"  ✓ 模型已保存")

print("=" * 80)
print(f"✓ 训练完成！模型保存在 models_simple/")
