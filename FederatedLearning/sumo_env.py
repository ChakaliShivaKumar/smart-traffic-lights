import traci
import numpy as np
import os
import subprocess
import time

class SumoEnv:
    def __init__(self, sumo_cfg_path, state_size=4, max_steps=500):
        self.sumo_cfg = sumo_cfg_path
        self.state_size = state_size
        self.max_steps = max_steps
        self.current_step = 0

        self.sumo_binary = "sumo-gui"  # use "sumo-gui" for visualization
        self.sumo_cmd = [
            self.sumo_binary,
            "-c", self.sumo_cfg,
            "--no-step-log", "true",
            "--time-to-teleport", "-1",
            "--tripinfo-output", "tripinfo.xml"
        ]

    def reset(self):
        if traci.isLoaded():
            traci.close()
        traci.start(self.sumo_cmd)
        self.current_step = 0
        return self._get_state()

    def step_sim(self, action):
        self._apply_action(action)
        traci.simulationStep()
        self.current_step += 1

        state = self._get_state()
        reward = self._calculate_reward(state)
        done = self.current_step >= self.max_steps

        return state, reward, done

    def _get_state(self):
        # Customize this state depending on your model's needs
        tls_ids = traci.trafficlight.getIDList()
        vehicles = traci.vehicle.getIDList()

        num_vehicles = len(vehicles)
        avg_speed = np.mean([traci.vehicle.getSpeed(vid) for vid in vehicles]) if vehicles else 0
        halting_vehicles = sum([1 for vid in vehicles if traci.vehicle.getSpeed(vid) < 0.1])
        waiting_time = sum([traci.vehicle.getWaitingTime(vid) for vid in vehicles])

        state = np.array([num_vehicles, avg_speed, waiting_time, halting_vehicles], dtype=np.float32)
        return state

    def _calculate_reward(self, state):
        # Simple negative waiting time as penalty
        return -state[2]  # -waiting_time

    def _apply_action(self, action):
        tls_ids = traci.trafficlight.getIDList()
        if tls_ids:
            tls_id = tls_ids[0]  # handle one junction for now
            phase = int(action[0]) if isinstance(action, (list, np.ndarray)) else int(action)
            
            # Correct way to get number of phases
            max_phases = len(traci.trafficlight.getAllProgramLogics(tls_id)[0].phases)
            
            traci.trafficlight.setPhase(tls_id, phase % max_phases)


    def close(self):
        if traci.isLoaded():
            traci.close()
