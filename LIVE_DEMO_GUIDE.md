# 🚦 Smart Traffic Lights - Live Demo Guide

This guide will help you run the Smart Traffic Lights system live with real-time visualization and control.

## 🎯 Quick Start Options

### Option 1: Simple Live Demo (Recommended for first-time users)
```bash
cd FederatedLearning
python simple_live_demo.py
```
- **What you'll see**: SUMO GUI opens with real-time traffic simulation
- **Features**: AI-controlled traffic lights, real-time metrics display
- **Duration**: Runs for 1000 steps (about 2-3 minutes)

### Option 2: Interactive Demo
```bash
cd FederatedLearning
python simple_live_demo.py
# Choose option 2 when prompted
```
- **What you'll see**: Same as above, but with speed control
- **Controls**: 
  - `f` - Fast forward
  - `s` - Slow motion  
  - `n` - Normal speed
  - `q` - Quit

### Option 3: Web Dashboard (Most Advanced)
```bash
cd FederatedLearning
pip install -r ../requirements.txt
python web_dashboard.py
```
- **What you'll see**: Open browser to `http://localhost:5000`
- **Features**: Real-time charts, metrics, remote control
- **Best for**: Presentations, monitoring, analysis

### Option 4: Full Federated Learning Demo
```bash
cd FederatedLearning
python live_demo.py
```
- **What you'll see**: Real-time plots showing federated learning progress
- **Features**: Multiple AI agents learning collaboratively
- **Best for**: Understanding federated learning process

## 🔧 Prerequisites

### 1. Install SUMO
```bash
# macOS (using Homebrew)
brew install sumo

# Ubuntu/Debian
sudo apt-get install sumo sumo-tools sumo-doc

# Windows
# Download from https://sumo.dlr.de/docs/Downloads.php
```

### 2. Set SUMO_HOME Environment Variable
```bash
# macOS/Linux
export SUMO_HOME=/usr/local/share/sumo  # or your SUMO installation path

# Windows
set SUMO_HOME=C:\Program Files (x86)\Eclipse\Sumo
```

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

## 🎮 How to Use Each Demo

### Simple Live Demo
1. Run the script
2. SUMO GUI will open showing traffic simulation
3. Watch AI agents control traffic lights in real-time
4. Console shows performance metrics
5. Press Ctrl+C to stop

### Interactive Demo
1. Run the script and choose option 2
2. Use keyboard commands to control simulation speed
3. Monitor real-time performance
4. Type 'q' to quit

### Web Dashboard
1. Run the web server
2. Open browser to `http://localhost:5000`
3. Click "Start Simulation" button
4. Watch real-time charts and metrics
5. Use dashboard controls to manage simulation

## 📊 What You'll See

### Real-time Metrics
- **Vehicles**: Number of cars in the network
- **Average Speed**: Mean vehicle speed (m/s)
- **Waiting Time**: Total time vehicles spend waiting
- **Reward**: AI performance score (higher is better)
- **AI Action**: Current traffic light phase

### Visual Elements
- **SUMO GUI**: 2D traffic simulation with vehicles and lights
- **Charts**: Performance trends over time
- **Metrics Cards**: Current status indicators

## 🚀 Advanced Features

### Customizing the Simulation
Edit `simple_live_demo.py` to modify:
- Simulation duration (change `steps` parameter)
- Training frequency (modify `train` intervals)
- Traffic patterns (edit SUMO configuration)

### Adding More Intersections
1. Modify `complex_network.net.xml` to add more traffic lights
2. Update `sumo_env.py` to handle multiple intersections
3. Adjust client parameters in demo scripts

### Real-time Data Export
The web dashboard can export data to CSV:
```python
# Add to web_dashboard.py
import csv
# Export performance data every 100 steps
```

## 🔍 Troubleshooting

### Common Issues

**SUMO not found:**
```bash
# Check SUMO installation
which sumo-gui
echo $SUMO_HOME
```

**Python import errors:**
```bash
# Install missing packages
pip install torch numpy matplotlib
```

**Web dashboard not loading:**
```bash
# Check if port 5000 is available
lsof -i :5000
# Or change port in web_dashboard.py
```

### Performance Tips
- Close other applications for better performance
- Reduce simulation speed for smoother visualization
- Use headless mode for faster training (edit `sumo-gui` to `sumo`)

## 🎯 Next Steps

After running the demos, you can:

1. **Modify the AI model** in `client.py`
2. **Change traffic patterns** in `complex.rou.xml`
3. **Add more intersections** to the network
4. **Implement custom reward functions**
5. **Deploy to real traffic systems** (requires additional hardware)

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify SUMO installation and environment variables
3. Ensure all Python dependencies are installed
4. Check console output for error messages

---

**Enjoy your live Smart Traffic Lights demo! 🚦✨** 