#!/usr/bin/env python3
"""
Simple Live Traffic Lights Demo
Shows real-time traffic simulation with AI control
"""

import time
import traci
import numpy as np
from client import FederatedClient
from sumo_env import SumoEnv

def run_simple_live_demo():
    """Run a simple live demo with real-time traffic control"""
    
    print("🚦 Simple Live Traffic Lights Demo")
    print("=" * 40)
    print("📺 SUMO GUI will open showing traffic simulation")
    print("🤖 AI agents will control traffic lights in real-time")
    print("⏹️  Press Ctrl+C to stop")
    print()
    
    # Initialize environment and client
    env = SumoEnv("../complex/complex.sumocfg", state_size=4)
    client = FederatedClient(4, 2, id=0)
    
    try:
        # Reset environment
        state = env.reset()
        step = 0
        
        print("🎬 Starting simulation...")
        
        while step < 1000:  # Run for 1000 steps
            # Get AI action
            action = client.act(state)
            
            # Apply action and get new state
            next_state, reward, done = env.step_sim(action)
            
            # Store experience for training
            client.remember(state, action, reward, next_state, done)
            
            # Update state
            state = next_state
            step += 1
            
            # Print progress every 50 steps
            if step % 50 == 0:
                print(f"⏱️  Step {step}: Reward = {reward:.2f}, Vehicles = {int(state[0])}")
            
            # Train occasionally
            if step % 100 == 0:
                client.train(episodes=3)
                print(f"🧠 Training completed at step {step}")
            
            # Small delay for visualization
            time.sleep(0.1)
            
            if done:
                print("✅ Episode completed!")
                break
                
    except KeyboardInterrupt:
        print("\n🛑 Demo stopped by user")
    finally:
        env.close()
        print("🧹 Cleanup completed")

def run_interactive_demo():
    """Run an interactive demo where user can control simulation speed"""
    
    print("🎮 Interactive Traffic Lights Demo")
    print("=" * 40)
    print("Commands:")
    print("  'f' - Fast forward (no delay)")
    print("  's' - Slow motion (0.5s delay)")
    print("  'n' - Normal speed (0.1s delay)")
    print("  'q' - Quit")
    print()
    
    # Initialize environment and client
    env = SumoEnv("../complex/complex.sumocfg", state_size=4)
    client = FederatedClient(4, 2, id=0)
    
    # Simulation settings
    delay = 0.1  # Default delay
    state = env.reset()
    step = 0
    
    try:
        while step < 2000:
            # Get AI action
            action = client.act(state)
            
            # Apply action and get new state
            next_state, reward, done = env.step_sim(action)
            
            # Store experience
            client.remember(state, action, reward, next_state, done)
            state = next_state
            step += 1
            
            # Print status
            if step % 20 == 0:
                print(f"⏱️  Step {step} | 🚗 Vehicles: {int(state[0])} | "
                      f"⚡ Speed: {state[1]:.1f} | ⏳ Wait: {state[2]:.1f} | "
                      f"🎯 Action: {action}")
            
            # Train periodically
            if step % 200 == 0:
                client.train(episodes=5)
                print(f"🧠 Training completed")
            
            # Check for user input
            if step % 10 == 0:  # Check every 10 steps
                try:
                    import sys
                    import select
                    if select.select([sys.stdin], [], [], 0)[0]:
                        cmd = sys.stdin.readline().strip().lower()
                        if cmd == 'f':
                            delay = 0.0
                            print("🚀 Fast forward mode")
                        elif cmd == 's':
                            delay = 0.5
                            print("🐌 Slow motion mode")
                        elif cmd == 'n':
                            delay = 0.1
                            print("👟 Normal speed mode")
                        elif cmd == 'q':
                            print("👋 Goodbye!")
                            break
                except:
                    pass
            
            time.sleep(delay)
            
            if done:
                print("✅ Episode completed!")
                break
                
    except KeyboardInterrupt:
        print("\n🛑 Demo stopped by user")
    finally:
        env.close()
        print("🧹 Cleanup completed")

if __name__ == "__main__":
    print("Choose demo mode:")
    print("1. Simple live demo")
    print("2. Interactive demo")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "2":
        run_interactive_demo()
    else:
        run_simple_live_demo() 