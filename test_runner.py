"""
Performance Testing Module: test_runner.py

This module runs the Skyscraper solver on multiple hard-coded test cases
and generates a performance report with execution times and nodes visited.

This fulfills the PDF requirement: "A report containing Execution Time and 
Nodes Visited for multiple different game configurations."
"""

import sys
from solver import SkyscraperSolver


# Test Cases: Designed to demonstrate solver performance with various constraint densities
TEST_CASES = [
    {
        "name": "Test Case 1: Unconstrained 4x4 Grid",
        "size": 4,
        "clues": {
            "top":    [0, 0, 0, 0],
            "bottom": [0, 0, 0, 0],
            "left":   [0, 0, 0, 0],
            "right":  [0, 0, 0, 0]
        }
    },
    {
        "name": "Test Case 2: Minimal Constraints 4x4",
        "size": 4,
        "clues": {
            "top":    [1, 0, 0, 0],
            "bottom": [0, 0, 0, 4],
            "left":   [0, 0, 0, 0],
            "right":  [0, 0, 0, 1]
        }
    },
    {
        "name": "Test Case 3: Partial Constraints 4x4",
        "size": 4,
        "clues": {
            "top":    [2, 0, 0, 0],
            "bottom": [0, 0, 0, 2],
            "left":   [0, 1, 0, 0],
            "right":  [0, 0, 2, 0]
        }
    },
    {
        "name": "Test Case 4: Medium Density Constraints 5x5",
        "size": 5,
        "clues": {
            "top":    [1, 0, 0, 0, 0],
            "bottom": [0, 0, 0, 0, 5],
            "left":   [0, 0, 0, 0, 0],
            "right":  [0, 0, 0, 0, 1]
        }
    },
    {
        "name": "Test Case 5: Higher Density 5x5",
        "size": 5,
        "clues": {
            "top":    [2, 0, 0, 0, 0],
            "bottom": [0, 0, 0, 0, 2],
            "left":   [0, 2, 0, 0, 0],
            "right":  [0, 0, 2, 0, 0]
        }
    }
]


def run_performance_report():
    """
    Runs all test cases and generates a performance report.
    """
    print("=" * 80)
    print("SKYSCRAPER SOLVER - PERFORMANCE REPORT")
    print("=" * 80)
    print()
    
    results = []
    total_time = 0
    total_nodes = 0
    solved_count = 0
    approximate_count = 0
    
    for i, test_case in enumerate(TEST_CASES, 1):
        name = test_case["name"]
        size = test_case["size"]
        clues = test_case["clues"]
        
        print(f"[Test {i}/{len(TEST_CASES)}] Running: {name}...")
        
        # Create solver and run (with no time limit for testing)
        solver = SkyscraperSolver(size, clues)
        status, solution_grid, exec_time, nodes_visited = solver.solve(time_limit=None)
        
        # Collect statistics
        # status: 0=Failed, 1=Solved, 2=Approximate
        if status == 1:
            status_str = "SOLVED"
            solved_count += 1
        elif status == 2:
            status_str = "APPROXIMATE"
            approximate_count += 1
        else:
            status_str = "UNSOLVABLE"
            
        results.append([
            name,
            status_str,
            f"{exec_time:.4f}s",
            nodes_visited
        ])
        
        total_time += exec_time
        total_nodes += nodes_visited
        
        print(f"   Status: {status_str} | Time: {exec_time:.4f}s | Nodes: {nodes_visited}")
        print()
    
    # Print table
    print()
    print("SUMMARY TABLE:")
    print("-" * 80)
    headers = ["Test Case", "Status", "Execution Time", "Nodes Visited"]
    
    # Format and print results as a table
    print(f"{headers[0]:<30} {headers[1]:<12} {headers[2]:<18} {headers[3]:<15}")
    print("-" * 80)
    for result in results:
        print(f"{result[0]:<30} {result[1]:<12} {result[2]:<18} {result[3]:<15}")
    
    # Overall statistics
    print()
    print("OVERALL STATISTICS:")
    print("-" * 80)
    print(f"Total Test Cases:     {len(TEST_CASES)}")
    print(f"Successfully Solved:  {solved_count}/{len(TEST_CASES)}")
    print(f"Approximate Results:  {approximate_count}/{len(TEST_CASES)}")
    print(f"Total Execution Time: {total_time:.4f}s")
    print(f"Total Nodes Visited:  {total_nodes}")
    print(f"Average Time/Case:    {total_time/len(TEST_CASES):.4f}s")
    print(f"Average Nodes/Case:   {total_nodes//len(TEST_CASES)}")
    print()
    print("=" * 80)


if __name__ == "__main__":
    try:
        run_performance_report()
    except Exception as e:
        print(f"Error during performance testing: {e}")
        sys.exit(1)
