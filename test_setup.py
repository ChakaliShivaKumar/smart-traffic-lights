#!/usr/bin/env python3
"""
Test script to verify Smart Traffic Lights setup
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import torch
        print("✅ PyTorch imported successfully")
    except ImportError:
        print("❌ PyTorch not found. Install with: pip3 install torch")
        return False
    
    try:
        import numpy as np
        print("✅ NumPy imported successfully")
    except ImportError:
        print("❌ NumPy not found. Install with: pip3 install numpy")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("✅ Matplotlib imported successfully")
    except ImportError:
        print("❌ Matplotlib not found. Install with: pip3 install matplotlib")
        return False
    
    return True

def test_sumo():
    """Test SUMO installation"""
    print("\n🔍 Testing SUMO...")
    
    try:
        import subprocess
        result = subprocess.run(['sumo-gui', '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ SUMO GUI found and working")
            return True
        else:
            print("❌ SUMO GUI not working properly")
            return False
    except Exception as e:
        print(f"❌ SUMO test failed: {e}")
        return False

def test_project_files():
    """Test if project files exist"""
    print("\n🔍 Testing project files...")
    
    required_files = [
        'client.py',
        'federated_server.py', 
        'sumo_env.py',
        '../complex/complex.sumocfg',
        '../complex/complex_network.net.xml',
        '../complex/complex.rou.xml'
    ]
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing!")
            all_exist = False
    
    return all_exist

def test_simple_simulation():
    """Test a simple simulation"""
    print("\n🔍 Testing simple simulation...")
    
    try:
        # Test basic components
        from client import FederatedClient
        from sumo_env import SumoEnv
        
        print("✅ Project modules imported successfully")
        
        # Test client creation
        client = FederatedClient(4, 2, id=0)
        print("✅ FederatedClient created successfully")
        
        # Test environment creation (without starting SUMO)
        env = SumoEnv("../complex/complex.sumocfg", state_size=4)
        print("✅ SumoEnv created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Simulation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚦 Smart Traffic Lights - Setup Test")
    print("=" * 40)
    
    tests = [
        ("Imports", test_imports),
        ("SUMO", test_sumo),
        ("Project Files", test_project_files),
        ("Simulation", test_simple_simulation)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 Test Results Summary:")
    print("=" * 40)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! You're ready to run the live demos.")
        print("\nQuick start:")
        print("  python3 simple_live_demo.py")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above before running demos.")
        print("\nCommon fixes:")
        print("  pip3 install torch numpy matplotlib")
        print("  brew install sumo  # if SUMO not found")

if __name__ == "__main__":
    main() 