
#!/usr/bin/env python3
"""
GPU训练测试脚本
用于验证GPU环境和训练性能
"""

import torch
import torch.nn as nn
import torch.optim as optim
import time
import numpy as np
from douzero.env import Env

print("=" * 80)
print("GPU训练测试")
print("=" * 80)

# ============ 1. 检查GPU ============
print("\n【1】GPU检查")
print(f"CUDA可用: {torch.cuda.is_available()}")
print(f"GPU数量: {torch.cuda.device_count()}")

if torch.cuda.is_available():
    print(f"GPU名称: {torch.cuda.get_device_name(0)}")
    print(f"GPU显存: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f}GB")
    device = torch.device('cuda:0')
    print(f"✓ 将使用GPU训练")
else:
    device = torch.device('cpu')
    print(f"⚠️  GPU不可用，将使用CPU")

# ============ 2. 测试简单模型 ============
print("\n【2】测试简单神经网络")

class SimpleModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(100, 256)
        self.fc2 = nn.Linear(256, 256)
        self.fc3 = nn.Linear(256, 1)
    
    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        x = self.fc3(x)
        return x

model = SimpleModel().to(device)
optimizer = optim.Adam(model.parameters(), lr=0.001)
criterion = nn.MSELoss()

print("✓ 模型已加载到设备")

# 训练一个batch
batch_size = 32
x = torch.randn(batch_size, 100).to(device)
y = torch.randn(batch_size, 1).to(device)

start_time = time.time()
for step in range(100):
    optimizer.zero_grad()
    output = model(x)
    loss = criterion(output, y)
    loss.backward()
    optimizer.step()

elapsed = time.time() - start_time
print(f"✓ 100步训练耗时: {elapsed:.2f}秒")
print(f"  平均每步: {elapsed/100*1000:.2f}ms")

# ============ 3. 测试游戏环境 ============
print("\n【3】测试游戏环境")

env = Env(objective='train')
obs = env.reset()

print(f"✓ 游戏环境初始化成功")
print(f"  初始位置: {obs['position']}")
print(f"  x_batch形状: {obs['x_batch'].shape}")
print(f"  z_batch形状: {obs['z_batch'].shape}")

# 运行100步游戏
start_time = time.time()
for step in range(100):
    action = obs['legal_actions'][0]
    obs, reward, done, info = env.step(action)
    if done:
        break

elapsed = time.time() - start_time
print(f"✓ 游戏运行{step+1}步耗时: {elapsed:.2f}秒")

# ============ 4. 性能对比 ============
print("\n【4】GPU vs CPU性能对比")

x_test = torch.randn(1000, 100)
y_test = torch.randn(1000, 1)

# GPU推理
model_gpu = SimpleModel().to(device)
x_gpu = x_test.to(device)
y_gpu = y_test.to(device)

start_time = time.time()
for _ in range(10):
    with torch.no_grad():
        output = model_gpu(x_gpu)
gpu_time = time.time() - start_time

# CPU推理
model_cpu = SimpleModel().to('cpu')
start_time = time.time()
for _ in range(10):
    with torch.no_grad():
        output = model_cpu(x_test)
cpu_time = time.time() - start_time

print(f"GPU推理时间: {gpu_time:.4f}秒")
print(f"CPU推理时间: {cpu_time:.4f}秒")
if gpu_time > 0:
    print(f"加速倍数: {cpu_time/gpu_time:.2f}x")

# ============ 5. 最终总结 ============
print("\n" + "=" * 80)
print("✅ 测试完成！")
print("=" * 80)

if torch.cuda.is_available():
    print("\n✓ GPU环境配置完成，可以开始GPU训练！")
else:
    print("\n⚠️  GPU不可用")

print("=" * 80)
EOF

# 2. 运行测试
python /home/aaa/DouZero/test_gpu_training.py

