#!/usr/bin/env python3
"""
Live Smart Traffic Lights Demo
Run this to see the system in action with real-time visualization
"""

import time
import threading
from client import FederatedClient
from federated_server import federated_avg
from sumo_env import SumoEnv
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np

class LiveTrafficDemo:
    def __init__(self, num_clients=3, rounds=10, steps_per_round=100):
        self.num_clients = num_clients
        self.rounds = rounds
        self.steps_per_round = steps_per_round
        
        # Initialize clients and environments
        self.clients = [FederatedClient(4, 2, id=i) for i in range(num_clients)]
        self.envs = [SumoEnv("../complex/complex.sumocfg", state_size=4) for _ in range(num_clients)]
        
        # Performance tracking
        self.performance_history = []
        self.current_round = 0
        
        # Setup real-time plotting
        self.fig, self.ax = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.suptitle('Live Smart Traffic Lights Performance', fontsize=16)
        
    def run_live_demo(self):
        """Run the live demo with real-time visualization"""
        print("🚦 Starting Live Smart Traffic Lights Demo")
        print("📊 Real-time performance metrics will be displayed")
        print("🖱️  Close the plot window to stop the demo")
        
        # Start the animation
        ani = FuncAnimation(self.fig, self.update_plot, interval=1000, blit=False)
        
        # Run the federated learning in a separate thread
        demo_thread = threading.Thread(target=self.run_federated_learning)
        demo_thread.daemon = True
        demo_thread.start()
        
        plt.show()
        
    def run_federated_learning(self):
        """Run the federated learning process"""
        for rnd in range(self.rounds):
            self.current_round = rnd
            print(f"🔁 Round {rnd + 1}/{self.rounds}")
            
            round_performance = []
            
            for i, client in enumerate(self.clients):
                state = self.envs[i].reset()
                total_reward = 0
                
                for step in range(self.steps_per_round):
                    action = client.act(state)
                    next_state, reward, done = self.envs[i].step_sim(action)
                    client.remember(state, action, reward, next_state, done)
                    state = next_state
                    total_reward += reward
                    
                    if done:
                        break
                
                # Train the client
                client.train(episodes=5)
                round_performance.append(total_reward)
                
                # Add small delay for visualization
                time.sleep(0.1)
            
            # Federated averaging
            global_model = federated_avg([c.get_model() for c in self.clients])
            for client in self.clients:
                client.update_model(global_model)
            
            # Store performance metrics
            avg_performance = np.mean(round_performance)
            self.performance_history.append({
                'round': rnd,
                'avg_reward': avg_performance,
                'client_rewards': round_performance
            })
            
            print(f"📈 Average Reward: {avg_performance:.2f}")
            
        print("✅ Demo completed!")
    
    def update_plot(self, frame):
        """Update the real-time plots"""
        if not self.performance_history:
            return
        
        # Clear previous plots
        for ax in self.ax.flat:
            ax.clear()
        
        # Extract data
        rounds = [p['round'] for p in self.performance_history]
        avg_rewards = [p['avg_reward'] for p in self.performance_history]
        client_rewards = [p['client_rewards'] for p in self.performance_history]
        
        # Plot 1: Average Reward over Rounds
        self.ax[0, 0].plot(rounds, avg_rewards, 'b-o', linewidth=2, markersize=6)
        self.ax[0, 0].set_title('Average Reward per Round')
        self.ax[0, 0].set_xlabel('Round')
        self.ax[0, 0].set_ylabel('Average Reward')
        self.ax[0, 0].grid(True, alpha=0.3)
        
        # Plot 2: Individual Client Performance
        for i in range(self.num_clients):
            client_data = [rewards[i] for rewards in client_rewards]
            self.ax[0, 1].plot(rounds, client_data, f'C{i}-o', 
                              label=f'Client {i+1}', linewidth=2, markersize=4)
        self.ax[0, 1].set_title('Individual Client Performance')
        self.ax[0, 1].set_xlabel('Round')
        self.ax[0, 1].set_ylabel('Reward')
        self.ax[0, 1].legend()
        self.ax[0, 1].grid(True, alpha=0.3)
        
        # Plot 3: Current Round Status
        if self.performance_history:
            latest = self.performance_history[-1]
            self.ax[1, 0].bar(range(self.num_clients), latest['client_rewards'], 
                             color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            self.ax[1, 0].set_title(f'Current Round {latest["round"]+1} Performance')
            self.ax[1, 0].set_xlabel('Client')
            self.ax[1, 0].set_ylabel('Reward')
            self.ax[1, 0].set_xticks(range(self.num_clients))
            self.ax[1, 0].set_xticklabels([f'Client {i+1}' for i in range(self.num_clients)])
        
        # Plot 4: Performance Trend
        if len(avg_rewards) > 1:
            improvements = np.diff(avg_rewards)
            self.ax[1, 1].plot(rounds[1:], improvements, 'g-o', linewidth=2, markersize=4)
            self.ax[1, 1].axhline(y=0, color='r', linestyle='--', alpha=0.5)
            self.ax[1, 1].set_title('Performance Improvement')
            self.ax[1, 1].set_xlabel('Round')
            self.ax[1, 1].set_ylabel('Improvement')
            self.ax[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()

def main():
    """Main function to run the live demo"""
    print("🎯 Smart Traffic Lights - Live Demo")
    print("=" * 50)
    
    # Create and run the demo
    demo = LiveTrafficDemo(num_clients=3, rounds=15, steps_per_round=80)
    
    try:
        demo.run_live_demo()
    except KeyboardInterrupt:
        print("\n🛑 Demo stopped by user")
    finally:
        # Clean up
        for env in demo.envs:
            env.close()
        print("🧹 Cleanup completed")

if __name__ == "__main__":
    main() 