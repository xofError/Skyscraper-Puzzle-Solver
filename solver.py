"""
Model Layer: Skyscraper Puzzle Solver
Implements CSP with Backtracking, MRV, Fail-Fast Constraint Checking, and Time-Limited Approximate Search.
"""

import time


class SkyscraperSolver:
    def __init__(self, size, clues, initial_grid=None, diagonals=False):
        """
        Initializes the solver with optional pre-filled cells and diagonal constraints.
        
        :param size: Size of the grid (e.g., 6)
        :param clues: Dictionary containing 'top', 'bottom', 'left', 'right' lists
        :param initial_grid: 2D list of pre-filled values (0 for empty)
        :param diagonals: Boolean, if True, enforces unique values on main diagonals
        """
        self.size = size
        self.clues = clues
        self.diagonals = diagonals
        
        # Load initial grid or create empty one
        if initial_grid:
            self.grid = [row[:] for row in initial_grid]
        else:
            self.grid = [[0 for _ in range(size)] for _ in range(size)]
            
        self.nodes_visited = 0
        
        # For Time-Limited Approximate Search
        self.start_time = 0
        self.time_limit = None
        self.best_grid = None
        self.max_filled_cells = -1

    def solve(self, time_limit=None):
        """
        Starts the solving process with optional time limit.
        
        :param time_limit: Max seconds to run. If exceeded, returns best partial solution.
        :return: (status_code, grid, execution_time, nodes_visited)
                 status_code: 0=Failed, 1=Solved, 2=Approximate/Timeout
        """
        self.start_time = time.time()
        self.time_limit = time_limit
        self.nodes_visited = 0
        self.max_filled_cells = -1
        self.best_grid = [row[:] for row in self.grid]

        # Validate initial state before starting
        if not self._validate_initial_grid():
            return 0, self.grid, 0, 0

        try:
            success = self._backtrack()
            status = 1 if success else 0
        except TimeoutError:
            # Time limit exceeded, return best partial result
            self.grid = self.best_grid
            status = 2  # Approximate solution
            
        end_time = time.time()
        return status, self.grid, end_time - self.start_time, self.nodes_visited

    def _validate_initial_grid(self):
        """
        Checks if the user's pre-filled numbers are valid (row/col uniqueness).
        Visibility constraints are checked during solving.
        Returns False if any conflicts are found.
        """
        for r in range(self.size):
            for c in range(self.size):
                val = self.grid[r][c]
                if val != 0:
                    # Check row uniqueness
                    for c2 in range(self.size):
                        if c2 != c and self.grid[r][c2] == val:
                            return False
                    
                    # Check column uniqueness
                    for r2 in range(self.size):
                        if r2 != r and self.grid[r2][c] == val:
                            return False
                    
                    # Check diagonal constraints if enabled
                    if self.diagonals:
                        # Main diagonal uniqueness
                        if r == c:
                            for i in range(self.size):
                                if i != r and self.grid[i][i] == val:
                                    return False
                        # Anti-diagonal uniqueness
                        if r + c == self.size - 1:
                            for i in range(self.size):
                                if i != r and self.grid[i][self.size - 1 - i] == val:
                                    return False
        return True

    def _backtrack(self):
        """
        The core Backtracking algorithm with MRV heuristic and time-limit checking.
        """
        self.nodes_visited += 1
        
        # 1. Time Limit Check (check every 100 nodes for performance)
        if self.nodes_visited % 100 == 0 and self.time_limit:
            if (time.time() - self.start_time) > self.time_limit:
                raise TimeoutError("Time limit exceeded")

        # 2. Track "Best" Partial Solution (Most filled cells)
        filled_count = self._count_filled_cells()
        if filled_count > self.max_filled_cells:
            self.max_filled_cells = filled_count
            self.best_grid = [row[:] for row in self.grid]

        # 3. Select Variable (MRV Heuristic)
        row, col = self._select_unassigned_variable_mrv()
        
        # If no empty cell is found, the puzzle is solved!
        if row == -1:
            return True

        # 4. Try values 1 to N
        for height in range(1, self.size + 1):
            if self._is_safe(row, col, height):
                # Assign value
                self.grid[row][col] = height
                
                # Recursive call
                if self._backtrack():
                    return True
                
                # Backtrack: undo assignment
                self.grid[row][col] = 0
        
        return False

    def _select_unassigned_variable_mrv(self):
        """
        MRV Heuristic: Finds the empty cell with the fewest legal moves.
        Returns: (row, col) or (-1, -1) if full.
        """
        min_options = float('inf')
        best_cell = (-1, -1)
        
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == 0:
                    # Count how many valid numbers can go here
                    options = 0
                    for val in range(1, self.size + 1):
                        if self._is_safe(r, c, val):
                            options += 1
                    
                    if options < min_options:
                        min_options = options
                        best_cell = (r, c)
                        
                        # Optimization: If 0 or 1 option, pick immediately
                        if min_options <= 1:
                            return best_cell
                            
        return best_cell

    def _is_safe(self, row, col, height):
        """
        Checks all constraints: Row/Col uniqueness, Diagonals (optional), and Visibility clues.
        """
        # 1. Check Row/Column Uniqueness
        for i in range(self.size):
            if self.grid[row][i] == height or self.grid[i][col] == height:
                return False

        # 2. Check Diagonal Uniqueness (New Constraint)
        if self.diagonals:
            # Main diagonal (top-left to bottom-right)
            if row == col:
                for i in range(self.size):
                    if self.grid[i][i] == height:
                        return False
            
            # Anti-diagonal (top-right to bottom-left)
            if row + col == self.size - 1:
                for i in range(self.size):
                    if self.grid[i][self.size - 1 - i] == height:
                        return False

        # 3. Check Visibility Constraints (Fail-Fast)
        self.grid[row][col] = height
        valid = self._check_visibility(row, col)
        self.grid[row][col] = 0  # Reset immediately after check
        
        return valid

    def _check_visibility(self, row, col):
        """
        OPTIMIZED: Checks visibility constraints with Fail-Fast pruning.
        Validates both FULL rows/cols and PARTIAL rows/cols to prune early.
        """
        # --- Check ROW visibility (Left <-> Right) ---
        row_vals = self.grid[row]
        
        # 1. Left Clue Check (can check partial rows for pruning)
        left_clue = self.clues['left'][row]
        if left_clue != 0:
            visible_count = self._count_visible_partial(row_vals)
            # If the row is full, count must match exactly
            if 0 not in row_vals and visible_count != left_clue:
                return False
            # If partial, we must not have ALREADY exceeded the clue (Fail-Fast)
            if visible_count > left_clue:
                return False
            
        # 2. Right Clue Check (Only check if row is full for simplicity)
        right_clue = self.clues['right'][row]
        if right_clue != 0 and 0 not in row_vals:
            if self._count_visible_partial(row_vals[::-1]) != right_clue:
                return False

        # --- Check COLUMN visibility (Top <-> Bottom) ---
        col_vals = [self.grid[i][col] for i in range(self.size)]
        
        # 3. Top Clue Check (can check partial columns for pruning)
        top_clue = self.clues['top'][col]
        if top_clue != 0:
            visible_count = self._count_visible_partial(col_vals)
            if 0 not in col_vals and visible_count != top_clue:
                return False
            if visible_count > top_clue:
                return False

        # 4. Bottom Clue Check (Only if col is full)
        bottom_clue = self.clues['bottom'][col]
        if bottom_clue != 0 and 0 not in col_vals:
            if self._count_visible_partial(col_vals[::-1]) != bottom_clue:
                return False
                    
        return True

    def _count_visible_partial(self, line):
        """
        Helper: Counts visible skyscrapers in a list (ignoring 0s as 'empty').
        This allows checking partial rows/columns and pruning branches early.
        
        Returns: The count of visible buildings (skipping empty cells).
        """
        visible = 0
        max_h = 0
        for h in line:
            if h == 0: 
                continue  # Skip empty cells for partial check
            if h > max_h:
                visible += 1
                max_h = h
        return visible

    def _count_filled_cells(self):
        """Count how many cells are currently filled (non-zero)."""
        count = 0
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != 0:
                    count += 1
        return count

