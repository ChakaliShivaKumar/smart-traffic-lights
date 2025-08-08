from __future__ import absolute_import
from __future__ import print_function

import os
import sys
import time
import optparse
import random
import serial
import numpy as np
import torch
import torch.optim as optim
import torch.nn.functional as F
import torch.nn as nn
import matplotlib.pyplot as plt

# SUMO environment setup
if "SUMO_HOME" in os.environ:
    tools = os.path.join(os.environ["SUMO_HOME"], "tools")
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

from sumolib import checkBinary
import traci


def get_vehicle_numbers(lanes):
    vehicle_per_lane = dict()
    for l in lanes:
        vehicle_per_lane[l] = 0
        for k in traci.lane.getLastStepVehicleIDs(l):
            if traci.vehicle.getLanePosition(k) > 10:
                vehicle_per_lane[l] += 1
    return vehicle_per_lane


def get_waiting_time(lanes):
    waiting_time = 0
    for lane in lanes:
        waiting_time += traci.lane.getWaitingTime(lane)
    return waiting_time


def phaseDuration(junction, phase_time, phase_state):
    traci.trafficlight.setRedYellowGreenState(junction, phase_state)
    traci.trafficlight.setPhaseDuration(junction, phase_time)


class Model(nn.Module):
    def __init__(self, lr, input_dims, fc1_dims, fc2_dims, n_actions):
        super(Model, self).__init__()
        self.linear1 = nn.Linear(input_dims, fc1_dims)
        self.linear2 = nn.Linear(fc1_dims, fc2_dims)
        self.linear3 = nn.Linear(fc2_dims, n_actions)
        self.optimizer = optim.Adam(self.parameters(), lr=lr)
        self.loss = nn.SmoothL1Loss()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.to(self.device)

    def forward(self, state):
        x = F.relu(self.linear1(state))
        x = F.relu(self.linear2(x))
        return self.linear3(x)


class Agent:
    def __init__(self, gamma, epsilon, lr, input_dims, fc1_dims, fc2_dims, batch_size,
                 n_actions, junctions, max_memory_size=100000, epsilon_dec=5e-4, epsilon_end=0.05):
        self.gamma = gamma
        self.epsilon = epsilon
        self.lr = lr
        self.batch_size = batch_size
        self.input_dims = input_dims
        self.fc1_dims = fc1_dims
        self.fc2_dims = fc2_dims
        self.n_actions = n_actions
        self.action_space = [i for i in range(n_actions)]
        self.junctions = junctions
        self.max_mem = max_memory_size
        self.epsilon_dec = epsilon_dec
        self.epsilon_end = epsilon_end
        self.iter_cntr = 0

        self.Q_eval = Model(lr, input_dims, fc1_dims, fc2_dims, n_actions)

        self.memory = {}
        for junction in junctions:
            self.memory[junction] = {
                "state_memory": np.zeros((self.max_mem, input_dims), dtype=np.float32),
                "new_state_memory": np.zeros((self.max_mem, input_dims), dtype=np.float32),
                "reward_memory": np.zeros(self.max_mem, dtype=np.float32),
                "action_memory": np.zeros(self.max_mem, dtype=np.int32),
                "terminal_memory": np.zeros(self.max_mem, dtype=bool),
                "mem_cntr": 0
            }

    def store_transition(self, state, state_, action, reward, done, junction):
        state = np.pad(state, (0, max(0, self.input_dims - len(state))))
        state_ = np.pad(state_, (0, max(0, self.input_dims - len(state_))))
        index = self.memory[junction]["mem_cntr"] % self.max_mem
        self.memory[junction]["state_memory"][index] = state
        self.memory[junction]["new_state_memory"][index] = state_
        self.memory[junction]['reward_memory'][index] = reward
        self.memory[junction]['terminal_memory'][index] = done
        self.memory[junction]["action_memory"][index] = action
        self.memory[junction]["mem_cntr"] += 1

    def choose_action(self, observation):
        state = torch.tensor([observation], dtype=torch.float).to(self.Q_eval.device)
        state = F.pad(state, (0, max(0, self.input_dims - state.size(1))))
        if np.random.random() > self.epsilon:
            actions = self.Q_eval.forward(state)
            return torch.argmax(actions).item()
        return np.random.choice(self.action_space)

    def learn(self, junction):
        self.Q_eval.optimizer.zero_grad()
        mem_cntr = min(self.memory[junction]['mem_cntr'], self.batch_size)
        batch = np.random.choice(mem_cntr, mem_cntr, replace=False)

        state_batch = torch.tensor(self.memory[junction]["state_memory"][batch]).to(self.Q_eval.device)
        new_state_batch = torch.tensor(self.memory[junction]["new_state_memory"][batch]).to(self.Q_eval.device)
        reward_batch = torch.tensor(self.memory[junction]['reward_memory'][batch]).to(self.Q_eval.device)
        terminal_batch = torch.tensor(self.memory[junction]['terminal_memory'][batch]).to(self.Q_eval.device)
        action_batch = self.memory[junction]["action_memory"][batch]

        q_eval = self.Q_eval.forward(state_batch)[np.arange(mem_cntr), action_batch]
        q_next = self.Q_eval.forward(new_state_batch)
        q_next[terminal_batch] = 0.0
        q_target = reward_batch + self.gamma * torch.max(q_next, dim=1)[0]
        loss = self.Q_eval.loss(q_target, q_eval).to(self.Q_eval.device)

        loss.backward()
        self.Q_eval.optimizer.step()
        self.epsilon = max(self.epsilon - self.epsilon_dec, self.epsilon_end)

    def save(self, model_name):
        os.makedirs("models", exist_ok=True)
        torch.save(self.Q_eval.state_dict(), f'models/{model_name}.bin')

    def load(self, model_name):
        self.Q_eval.load_state_dict(torch.load(f'{model_name}', map_location=self.Q_eval.device))


def run(train=True, model_name="model", epochs=50, steps=500, ard=False):
    if ard:
        arduino = serial.Serial(port='COM4', baudrate=9600, timeout=.1)

        def write_read(x):
            arduino.write(bytes(x, 'utf-8'))
            time.sleep(0.05)
            return arduino.readline()

    traci.start([
        checkBinary("sumo"), 
        "-c", "/Users/capshiv/Downloads/Smart-traffic-lights/complex/complex.sumocfg"
    ])
    all_junctions = traci.trafficlight.getIDList()
    junction_numbers = list(range(len(all_junctions)))
    traci.close()

    brain = Agent(
        gamma=0.99,
        epsilon=0.5 if train else 0.0,
        lr=0.001,
        input_dims=12,
        fc1_dims=256,
        fc2_dims=256,
        batch_size=64,
        n_actions=4,
        junctions=junction_numbers,
    )

    if not train:
        brain.load(model_name)

    total_time_list = []

    for e in range(epochs):
        traci.start([
            checkBinary("sumo-gui" if not train else "sumo"),
            "-c", "/Users/capshiv/Downloads/Smart-traffic-lights/complex/complex.sumocfg"
        ])
        print(f"Epoch {e + 1}/{epochs}")

        step = 0
        total_time = 0
        min_duration = 5

        select_lane = [
            ["yyyyyrrrrrrrrrrrrrrr", "GGGGGrrrrrrrrrrrrrrr"],
            ["rrrrryyyyyrrrrrrrrrr", "rrrrrGGGGGrrrrrrrrrr"],
            ["rrrrrrrrrryyyyyrrrrr", "rrrrrrrrrrGGGGGrrrrr"],
            ["rrrrrrrrrrrrrrryyyyy", "rrrrrrrrrrrrrrrGGGGG"],
        ]

        traffic_lights_time = {}
        prev_action = {}
        prev_vehicles_per_lane = {}
        for jn, junction in enumerate(all_junctions):
            traffic_lights_time[junction] = 0
            prev_action[jn] = 0
            prev_vehicles_per_lane[jn] = [0] * 4

        while step <= steps:
            traci.simulationStep()
            for jn, junction in enumerate(all_junctions):
                if traffic_lights_time[junction] == 0:
                    lanes = traci.trafficlight.getControlledLanes(junction)
                    waiting_time = get_waiting_time(lanes)
                    total_time += waiting_time
                    vehicles_per_lane = list(get_vehicle_numbers(lanes).values())
                    reward = -1 * waiting_time
                    state = prev_vehicles_per_lane[jn]
                    state_ = [max(0, min(x, 12)) for x in vehicles_per_lane]
                    prev_vehicles_per_lane[jn] = state_

                    if train:
                        brain.store_transition(state, state_, prev_action[jn], reward, step == steps, jn)
                        brain.learn(jn)

                    action = brain.choose_action(state_)
                    prev_action[jn] = action
                    phaseDuration(junction, 6, select_lane[action][0])
                    phaseDuration(junction, min_duration + 10, select_lane[action][1])
                    if ard:
                        value = write_read(str(traci.trafficlight.getPhase("0")))

                    traffic_lights_time[junction] = min_duration + 10
                else:
                    traffic_lights_time[junction] -= 1
            step += 1

        print("Total waiting time:", total_time)
        total_time_list.append(total_time)

        if train:
            brain.save(model_name)

        traci.close()
        if not train:
            break

    if train:
        plt.plot(range(epochs), total_time_list)
        plt.xlabel("Epochs")
        plt.ylabel("Total Waiting Time")
        plt.title("Training Performance")
        plt.savefig(f'plots/time_vs_epoch_{model_name}.png')
        plt.show()


def get_options():
    optParser = optparse.OptionParser()
    optParser.add_option("-m", dest='/Users/capshiv/Downloads/Smart-traffic-lights/ML/JaiShreeRam_50.bin', type='string', default="/Users/capshiv/Downloads/Smart-traffic-lights/ML/JaiShreeRam_50.bin", help="Name of the model")
    optParser.add_option("--train", action='store_true', default=False, help="Enable training mode")
    optParser.add_option("-e", dest='epochs', type='int', default=50, help="Number of training epochs")
    optParser.add_option("-s", dest='steps', type='int', default=500, help="Simulation steps per epoch")
    return optParser.parse_args()[0]


if __name__ == "__main__":
    options = get_options()
    run(train=options.train, model_name='/Users/capshiv/Downloads/Smart-traffic-lights/ML/JaiShreeRam_50.bin', epochs=options.epochs, steps=options.steps)
