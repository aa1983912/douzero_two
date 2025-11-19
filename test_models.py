#!/usr/bin/env python3
import torch
import numpy as np
from douzero.env import Env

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

device = torch.device('cuda:0')

# 加载模型
agents = {
    'landlord': AgentNet(279).to(device),
    'farmer': AgentNet(216).to(device)
}

agents['landlord'].load_state_dict(torch.load('models_simple/landlord_1000.pth'))
agents['farmer'].load_state_dict(torch.load('models_simple/farmer_1000.pth'))

for agent in agents.values():
    agent.eval()

# 测试100局
env = Env(objective='train')
wins = {'landlord': 0, 'farmer': 0}

print("测试100局...")
for i in range(100):
    obs = env.reset()
    
    while True:
        legal_actions = obs['legal_actions']
        if not legal_actions:
            break
        
        # 使用模型选择最佳动作
        position = obs['position']
        x_input = torch.FloatTensor(obs['x_no_action']).unsqueeze(0).to(device)
        
        with torch.no_grad():
            values = []
            for action in legal_actions:
                value = agents[position](x_input)
                values.append(value.item())
            
            best_idx = np.argmax(values)
            action = legal_actions[best_idx]
        
        obs, reward, done, info = env.step(action)
        
        if done:
            winner = 'landlord' if reward > 0 else 'farmer'
            wins[winner] += 1
            break
    
    if (i + 1) % 20 == 0:
        print(f"  已测试 {i+1}/100 局")

print("=" * 80)
print(f"胜率统计:")
print(f"  地主: {wins['landlord']}/100 = {wins['landlord']}%")
print(f"  农民: {wins['farmer']}/100 = {wins['farmer']}%")
