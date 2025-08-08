#!/usr/bin/env python3
"""
Web-based Live Traffic Lights Dashboard
Access via browser for real-time monitoring
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import threading
import time
import json
import numpy as np
from client import FederatedClient
from sumo_env import SumoEnv

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart_traffic_lights_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables for simulation state
simulation_data = {
    'running': False,
    'step': 0,
    'total_vehicles': 0,
    'avg_speed': 0,
    'waiting_time': 0,
    'reward': 0,
    'action': 0,
    'performance_history': []
}

class WebTrafficSimulator:
    def __init__(self):
        self.env = None
        self.client = None
        self.running = False
        
    def start_simulation(self):
        """Start the traffic simulation"""
        if self.running:
            return
            
        self.running = True
        self.env = SumoEnv("../complex/complex.sumocfg", state_size=4)
        self.client = FederatedClient(4, 2, id=0)
        
        # Start simulation thread
        sim_thread = threading.Thread(target=self.run_simulation)
        sim_thread.daemon = True
        sim_thread.start()
        
    def stop_simulation(self):
        """Stop the traffic simulation"""
        self.running = False
        if self.env:
            self.env.close()
            
    def run_simulation(self):
        """Run the simulation loop"""
        try:
            state = self.env.reset()
            step = 0
            
            while self.running and step < 5000:
                # Get AI action
                action = self.client.act(state)
                
                # Apply action and get new state
                next_state, reward, done = self.env.step_sim(action)
                
                # Store experience
                self.client.remember(state, action, reward, next_state, done)
                
                # Update simulation data
                simulation_data['step'] = step
                simulation_data['total_vehicles'] = int(state[0])
                simulation_data['avg_speed'] = float(state[1])
                simulation_data['waiting_time'] = float(state[2])
                simulation_data['reward'] = float(reward)
                simulation_data['action'] = int(action)
                
                # Add to performance history
                if step % 10 == 0:
                    simulation_data['performance_history'].append({
                        'step': step,
                        'vehicles': simulation_data['total_vehicles'],
                        'speed': simulation_data['avg_speed'],
                        'waiting': simulation_data['waiting_time'],
                        'reward': simulation_data['reward']
                    })
                    
                    # Keep only last 100 entries
                    if len(simulation_data['performance_history']) > 100:
                        simulation_data['performance_history'] = simulation_data['performance_history'][-100:]
                
                # Train occasionally
                if step % 100 == 0:
                    self.client.train(episodes=3)
                
                # Emit data to web clients
                socketio.emit('simulation_update', simulation_data)
                
                state = next_state
                step += 1
                time.sleep(0.1)  # Control simulation speed
                
                if done:
                    state = self.env.reset()
                    
        except Exception as e:
            print(f"Simulation error: {e}")
        finally:
            self.running = False

# Create simulator instance
simulator = WebTrafficSimulator()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get current simulation status"""
    return jsonify(simulation_data)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('status', {'message': 'Connected to Smart Traffic Lights Dashboard'})

@socketio.on('start_simulation')
def handle_start_simulation():
    """Start the simulation"""
    simulation_data['running'] = True
    simulator.start_simulation()
    emit('status', {'message': 'Simulation started'})

@socketio.on('stop_simulation')
def handle_stop_simulation():
    """Stop the simulation"""
    simulation_data['running'] = False
    simulator.stop_simulation()
    emit('status', {'message': 'Simulation stopped'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

if __name__ == '__main__':
    print("🌐 Starting Web Dashboard...")
    print("📱 Open your browser and go to: http://localhost:8080")
    print("🎮 Use the dashboard to control the simulation")
    
    # Create templates directory and HTML file
    import os
    os.makedirs('templates', exist_ok=True)
    
    # Create the HTML template
    html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Smart Traffic Lights Dashboard</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .controls {
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-bottom: 30px;
        }
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .btn-start {
            background: #4CAF50;
            color: white;
        }
        .btn-stop {
            background: #f44336;
            color: white;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .metric-card {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            backdrop-filter: blur(10px);
        }
        .metric-value {
            font-size: 2.5em;
            font-weight: bold;
            margin: 10px 0;
        }
        .metric-label {
            font-size: 1.1em;
            opacity: 0.8;
        }
        .charts {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        .chart-container {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 12px;
            backdrop-filter: blur(10px);
        }
        .status {
            text-align: center;
            margin: 20px 0;
            padding: 10px;
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚦 Smart Traffic Lights Dashboard</h1>
            <p>Real-time AI-powered traffic control monitoring</p>
        </div>
        
        <div class="controls">
            <button class="btn btn-start" onclick="startSimulation()">▶️ Start Simulation</button>
            <button class="btn btn-stop" onclick="stopSimulation()">⏹️ Stop Simulation</button>
        </div>
        
        <div class="status" id="status">
            Ready to start simulation...
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-label">Current Step</div>
                <div class="metric-value" id="step">0</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Vehicles</div>
                <div class="metric-value" id="vehicles">0</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Avg Speed (m/s)</div>
                <div class="metric-value" id="speed">0</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Waiting Time</div>
                <div class="metric-value" id="waiting">0</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Reward</div>
                <div class="metric-value" id="reward">0</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">AI Action</div>
                <div class="metric-value" id="action">0</div>
            </div>
        </div>
        
        <div class="charts">
            <div class="chart-container">
                <h3>Performance Over Time</h3>
                <canvas id="performanceChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>Traffic Flow</h3>
                <canvas id="trafficChart"></canvas>
            </div>
        </div>
    </div>

    <script>
        const socket = io();
        let performanceChart, trafficChart;
        
        // Initialize charts
        function initCharts() {
            const ctx1 = document.getElementById('performanceChart').getContext('2d');
            const ctx2 = document.getElementById('trafficChart').getContext('2d');
            
            performanceChart = new Chart(ctx1, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'Reward',
                        data: [],
                        borderColor: '#4CAF50',
                        backgroundColor: 'rgba(76, 175, 80, 0.1)',
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(255,255,255,0.1)'
                            },
                            ticks: { color: 'white' }
                        },
                        x: {
                            grid: {
                                color: 'rgba(255,255,255,0.1)'
                            },
                            ticks: { color: 'white' }
                        }
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white' }
                        }
                    }
                }
            });
            
            trafficChart = new Chart(ctx2, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'Vehicles',
                        data: [],
                        borderColor: '#2196F3',
                        backgroundColor: 'rgba(33, 150, 243, 0.1)',
                        tension: 0.4
                    }, {
                        label: 'Speed',
                        data: [],
                        borderColor: '#FF9800',
                        backgroundColor: 'rgba(255, 152, 0, 0.1)',
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(255,255,255,0.1)'
                            },
                            ticks: { color: 'white' }
                        },
                        x: {
                            grid: {
                                color: 'rgba(255,255,255,0.1)'
                            },
                            ticks: { color: 'white' }
                        }
                    },
                    plugins: {
                        legend: {
                            labels: { color: 'white' }
                        }
                    }
                }
            });
        }
        
        // Update metrics
        function updateMetrics(data) {
            document.getElementById('step').textContent = data.step;
            document.getElementById('vehicles').textContent = data.total_vehicles;
            document.getElementById('speed').textContent = data.avg_speed.toFixed(1);
            document.getElementById('waiting').textContent = data.waiting_time.toFixed(1);
            document.getElementById('reward').textContent = data.reward.toFixed(2);
            document.getElementById('action').textContent = data.action;
        }
        
        // Update charts
        function updateCharts(data) {
            if (data.performance_history && data.performance_history.length > 0) {
                const history = data.performance_history;
                
                // Update performance chart
                performanceChart.data.labels = history.map(h => h.step);
                performanceChart.data.datasets[0].data = history.map(h => h.reward);
                performanceChart.update();
                
                // Update traffic chart
                trafficChart.data.labels = history.map(h => h.step);
                trafficChart.data.datasets[0].data = history.map(h => h.vehicles);
                trafficChart.data.datasets[1].data = history.map(h => h.speed);
                trafficChart.update();
            }
        }
        
        // Socket event handlers
        socket.on('connect', function() {
            document.getElementById('status').textContent = 'Connected to server';
        });
        
        socket.on('simulation_update', function(data) {
            updateMetrics(data);
            updateCharts(data);
        });
        
        socket.on('status', function(data) {
            document.getElementById('status').textContent = data.message;
        });
        
        // Control functions
        function startSimulation() {
            socket.emit('start_simulation');
        }
        
        function stopSimulation() {
            socket.emit('stop_simulation');
        }
        
        // Initialize on page load
        window.onload = function() {
            initCharts();
        };
    </script>
</body>
</html>
    '''
    
    with open('templates/dashboard.html', 'w') as f:
        f.write(html_template)
    
    print("✅ Dashboard ready!")
    socketio.run(app, host='0.0.0.0', port=8080, debug=True) 