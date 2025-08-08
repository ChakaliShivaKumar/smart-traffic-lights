from client import FederatedClient
from federated_server import federated_avg
from sumo_env import SumoEnv

NUM_CLIENTS = 3
STATE_SIZE = 4
ACTION_SIZE = 2
ROUNDS = 5

sumo_cfgs = ["../complex/complex.sumocfg"] * NUM_CLIENTS
clients = [FederatedClient(STATE_SIZE, ACTION_SIZE, id=i) for i in range(NUM_CLIENTS)]
envs = [SumoEnv(cfg, state_size=STATE_SIZE) for cfg in sumo_cfgs]

for rnd in range(ROUNDS):
    print(f"🔁 Round {rnd + 1}")

    for i, client in enumerate(clients):
        state = envs[i].reset()
        done = False
        while not done:
            action = client.act(state)
            next_state, reward, done = envs[i].step_sim(action)
            client.remember(state, action, reward, next_state, done)
            state = next_state
        envs[i].close()
        client.train(episodes=5)

    global_model = federated_avg([c.get_model() for c in clients])
    for client in clients:
        client.update_model(global_model)
