"""
Simple validation test to verify the solver works correctly.
"""

from solver import SkyscraperSolver

# Very simple 4x4 puzzle with known solution
# Solution grid should be:
# [2, 1, 4, 3]
# [1, 4, 3, 2]
# [4, 3, 2, 1]
# [3, 2, 1, 4]

simple_clues = {
    "top":    [1, 4, 2, 2],
    "bottom": [2, 1, 4, 2],
    "left":   [2, 2, 4, 1],
    "right":  [2, 2, 1, 3]
}

print("Testing 4x4 puzzle solver...")
print("Clues:", simple_clues)
print()

solver = SkyscraperSolver(4, simple_clues)
success, grid, time_taken, nodes = solver.solve()

print(f"Solved: {success}")
print(f"Time: {time_taken:.4f}s")
print(f"Nodes visited: {nodes}")
print()

if success:
    print("Solution grid:")
    for row in grid:
        print(row)
else:
    print("No solution found!")
