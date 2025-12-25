"""
Integration Test: Time-Limited Approximate Search
Demonstrates the new time-limit feature with various timeout scenarios.
"""

import sys
from solver import SkyscraperSolver


def test_timeout_scenarios():
    """Test the solver with different time limits."""
    
    print("=" * 80)
    print("TIME-LIMITED APPROXIMATE SEARCH - INTEGRATION TEST")
    print("=" * 80)
    print()
    
    # Test case: Simple puzzle that should solve quickly
    easy_puzzle = {
        "size": 4,
        "clues": {
            "top":    [0, 0, 0, 0],
            "bottom": [0, 0, 0, 0],
            "left":   [0, 0, 0, 0],
            "right":  [0, 0, 0, 0]
        }
    }
    
    # Test case: Harder puzzle for timeout testing
    hard_puzzle = {
        "size": 5,
        "clues": {
            "top":    [1, 0, 0, 0, 0],
            "bottom": [0, 0, 0, 0, 5],
            "left":   [0, 0, 0, 0, 0],
            "right":  [0, 0, 0, 0, 1]
        }
    }
    
    # Test 1: No time limit (unlimited)
    print("[Test 1] Easy puzzle with NO time limit")
    solver = SkyscraperSolver(easy_puzzle["size"], easy_puzzle["clues"])
    status, grid, duration, nodes = solver.solve(time_limit=None)
    print(f"  Status: {['Failed', 'Solved', 'Approximate'][status]}")
    print(f"  Time: {duration:.4f}s | Nodes: {nodes}")
    print()
    
    # Test 2: Generous time limit (should solve)
    print("[Test 2] Easy puzzle with 10s time limit (generous)")
    solver = SkyscraperSolver(easy_puzzle["size"], easy_puzzle["clues"])
    status, grid, duration, nodes = solver.solve(time_limit=10.0)
    print(f"  Status: {['Failed', 'Solved', 'Approximate'][status]}")
    print(f"  Time: {duration:.4f}s | Nodes: {nodes}")
    print()
    
    # Test 3: Tight time limit (may timeout)
    print("[Test 3] Hard puzzle with 0.1s time limit (tight)")
    solver = SkyscraperSolver(hard_puzzle["size"], hard_puzzle["clues"])
    status, grid, duration, nodes = solver.solve(time_limit=0.1)
    print(f"  Status: {['Failed', 'Solved', 'Approximate'][status]}")
    print(f"  Time: {duration:.4f}s | Nodes: {nodes}")
    
    # Count filled cells in grid
    filled = sum(1 for r in grid for c in r if c != 0)
    print(f"  Filled cells: {filled}/{hard_puzzle['size']*hard_puzzle['size']}")
    print()
    
    # Test 4: Very tight time limit (likely timeout)
    print("[Test 4] Hard puzzle with 0.01s time limit (very tight)")
    solver = SkyscraperSolver(hard_puzzle["size"], hard_puzzle["clues"])
    status, grid, duration, nodes = solver.solve(time_limit=0.01)
    print(f"  Status: {['Failed', 'Solved', 'Approximate'][status]}")
    print(f"  Time: {duration:.4f}s | Nodes: {nodes}")
    
    # Count filled cells in grid
    filled = sum(1 for r in grid for c in r if c != 0)
    print(f"  Filled cells: {filled}/{hard_puzzle['size']*hard_puzzle['size']}")
    print()
    
    print("=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    print()
    print("STATUS CODES:")
    print("  0 = Failed (no solution found)")
    print("  1 = Solved (complete solution)")
    print("  2 = Approximate (timeout, partial solution)")
    print()


if __name__ == "__main__":
    try:
        test_timeout_scenarios()
    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
