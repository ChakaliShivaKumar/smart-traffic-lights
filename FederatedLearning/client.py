import torch
import torch.nn as nn
import torch.optim as optim
import random
import numpy as np
from collections import deque

class DQN(nn.Module):
    def __init__(self, state_size, action_size):
        super(DQN, self).__init__()
        self.fc1 = nn.Linear(state_size, 64)
        self.fc2 = nn.Linear(64, 64)
        self.fc3 = nn.Linear(64, action_size)

    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.fc3(x)

class FederatedClient:
    def __init__(self, state_size, action_size, id):
        self.id = id
        self.model = DQN(state_size, action_size)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()
        self.memory = deque(maxlen=10000)
        self.gamma = 0.95
        self.batch_size = 64

    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def act(self, state):
        if random.random() <= 0.1:
            return random.randint(0, 1)  # random action
        with torch.no_grad():
            return torch.argmax(self.model(torch.FloatTensor(state))).item()

    def train(self, episodes=10):
        for _ in range(episodes):
            if len(self.memory) < self.batch_size:
                continue
            minibatch = random.sample(self.memory, self.batch_size)
            for state, action, reward, next_state, done in minibatch:
                target = reward
                if not done:
                    target += self.gamma * torch.max(self.model(torch.FloatTensor(next_state))).item()
                output = self.model(torch.FloatTensor(state))[action]
                loss = self.criterion(output, torch.tensor(target))
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

    def get_model(self):
        return self.model

    def update_model(self, global_model):
        self.model.load_state_dict(global_model.state_dict())
