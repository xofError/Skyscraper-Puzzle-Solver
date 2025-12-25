import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
from solver import SkyscraperSolver

# Configuration Constants
GRID_SIZE = 6  # Standard size as per project requirements 
CELL_SIZE = 50
PADDING = 10

class SkyscraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Skyscraper AI Solver")
        self.root.geometry("1200x900")
        
        # Style configuration
        self.style = ttk.Style()
        self.style.configure("TEntry", font=('Arial', 14), justify='center')
        self.style.configure("TLabel", font=('Arial', 12))
        
        # Data storage for UI inputs
        # We store references to Entry widgets to read/write data later
        self.top_clues = []
        self.bottom_clues = []
        self.left_clues = []
        self.right_clues = []
        self.grid_cells = [] # 2D array for the main grid

        self.create_ui()

    def create_ui(self):
        """Builds the complete UI layout."""
        
        # Main Container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")

        # 1. Control Panel (Top)
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.pack(fill="x", pady=(0, 20))

        # Diagonal Checkbox (New Feature)
        self.diag_var = tk.IntVar()
        ttk.Checkbutton(control_frame, text="Diagonals", variable=self.diag_var).pack(side="left", padx=10)

        # Time Limit Input
        tk.Label(control_frame, text="Time Limit (s):").pack(side="left", padx=5)
        self.time_limit_var = tk.StringVar(value="5")  # Default 5 seconds
        tk.Entry(control_frame, textvariable=self.time_limit_var, width=5).pack(side="left", padx=5)

        solve_btn = ttk.Button(control_frame, text="Solve (Backtracking + MRV)", command=self.on_solve)
        solve_btn.pack(side="left", padx=5)
        
        clear_btn = ttk.Button(control_frame, text="Clear Grid", command=self.clear_grid)
        clear_btn.pack(side="left", padx=5)

        test_btn = ttk.Button(control_frame, text="Run Performance Tests", command=self.run_tests)
        test_btn.pack(side="left", padx=5)

        # 2. Puzzle Area (Center)
        # We use a Grid layout to place Clues around the Central Board
        puzzle_frame = ttk.Frame(main_frame)
        puzzle_frame.pack(expand=True)

        # -- Top Clues --
        for col in range(GRID_SIZE):
            entry = self._create_clue_entry(puzzle_frame)
            entry.grid(row=0, column=col + 1, padx=2, pady=5)
            self.top_clues.append(entry)

        # -- Left Clues --
        for row in range(GRID_SIZE):
            entry = self._create_clue_entry(puzzle_frame)
            entry.grid(row=row + 1, column=0, padx=5, pady=2)
            self.left_clues.append(entry)

        # -- Central Grid (The Buildings) --
        # Modeled as a 6x6 grid [cite: 130]
        for row in range(GRID_SIZE):
            row_cells = []
            for col in range(GRID_SIZE):
                cell = tk.Entry(puzzle_frame, width=4, font=('Arial', 18, 'bold'), justify='center')
                cell.grid(row=row + 1, column=col + 1, padx=1, pady=1, ipady=8)
                # Validation can be added here later to ensure 1-6 input
                row_cells.append(cell)
            self.grid_cells.append(row_cells)

        # -- Right Clues --
        for row in range(GRID_SIZE):
            entry = self._create_clue_entry(puzzle_frame)
            entry.grid(row=row + 1, column=GRID_SIZE + 1, padx=5, pady=2)
            self.right_clues.append(entry)

        # -- Bottom Clues --
        for col in range(GRID_SIZE):
            entry = self._create_clue_entry(puzzle_frame)
            entry.grid(row=GRID_SIZE + 1, column=col + 1, padx=2, pady=5)
            self.bottom_clues.append(entry)

        # 3. Metrics/Status Panel (Bottom) 
        metrics_frame = ttk.LabelFrame(main_frame, text="Performance Metrics", padding="10")
        metrics_frame.pack(fill="x", pady=20)

        self.lbl_status = ttk.Label(metrics_frame, text="Status: Ready", foreground="blue")
        self.lbl_status.pack(anchor="w")
        
        self.lbl_time = ttk.Label(metrics_frame, text="Execution Time: 0.00s")
        self.lbl_time.pack(anchor="w")
        
        self.lbl_nodes = ttk.Label(metrics_frame, text="Nodes Visited: 0")
        self.lbl_nodes.pack(anchor="w")

    def _create_clue_entry(self, parent):
        """Helper to create consistent styling for clue inputs."""
        # Clues are usually 1 digit, so width=2 is enough
        return tk.Entry(parent, width=3, font=('Arial', 12), justify='center', bg="#f0f0f0")

    def get_constraints(self):
        """
        Gathers all clue inputs from the UI.
        Returns a dictionary suitable for the CSP solver.
        """
        try:
            constraints = {
                "top": [int(e.get()) if e.get() else 0 for e in self.top_clues],
                "bottom": [int(e.get()) if e.get() else 0 for e in self.bottom_clues],
                "left": [int(e.get()) if e.get() else 0 for e in self.left_clues],
                "right": [int(e.get()) if e.get() else 0 for e in self.right_clues]
            }
            return constraints
        except ValueError:
            messagebox.showerror("Input Error", "Clues must be integers.")
            return None

    def on_solve(self):
        """
        Connects the GUI to the Solver with pre-filled cells and optional diagonal constraints.
        """
        constraints = self.get_constraints()
        if not constraints:
            return

        # 1. Get Time Limit
        try:
            time_limit = float(self.time_limit_var.get()) if self.time_limit_var.get() else None
        except ValueError:
            messagebox.showerror("Input Error", "Time limit must be a number (in seconds).")
            return

        # 2. Get Diagonal Option
        use_diagonals = bool(self.diag_var.get())

        # 3. Get Initial Grid (Pre-filled cells from UI)
        initial_grid = []
        try:
            for r in range(GRID_SIZE):
                row_data = []
                for c in range(GRID_SIZE):
                    val_str = self.grid_cells[r][c].get()
                    if val_str:
                        val = int(val_str)
                        if val < 1 or val > GRID_SIZE:
                            raise ValueError(f"Cell ({r+1},{c+1}) must be 1-{GRID_SIZE}")
                        row_data.append(val)
                    else:
                        row_data.append(0)
                initial_grid.append(row_data)
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        self.lbl_status.config(text="Status: Solving...", foreground="orange")
        self.root.update()  # Force UI update

        # Initialize Solver with pre-filled grid and diagonal mode
        solver = SkyscraperSolver(GRID_SIZE, constraints, initial_grid, use_diagonals)
        
        # Run Algorithm with time limit
        status, solution_grid, duration, nodes = solver.solve(time_limit=time_limit)

        if status == 1:  # Solved completely
            self._update_grid_ui(solution_grid, color="#90EE90")  # Light green
            self.lbl_status.config(text="Status: Solved!", foreground="green")
            self.lbl_time.config(text=f"Execution Time: {duration:.4f}s")
            self.lbl_nodes.config(text=f"Nodes Visited: {nodes}")
            messagebox.showinfo("Success", f"Puzzle Solved in {duration:.4f}s!")
        elif status == 2:  # Approximate solution (timeout)
            self._update_grid_ui(solution_grid, color="#FFD700")  # Gold/orange
            self.lbl_status.config(text="Status: Approximate (Timeout)", foreground="orange")
            self.lbl_time.config(text=f"Execution Time: {duration:.4f}s (timeout)")
            self.lbl_nodes.config(text=f"Nodes Visited: {nodes}")
            messagebox.showwarning("Timeout", f"Search stopped after {duration:.4f}s.\nShowing best partial solution found.")
        else:  # No solution found
            self.lbl_status.config(text="Status: No Solution Found", foreground="red")
            if duration == 0:
                messagebox.showerror("Invalid Input", "Your pre-filled numbers conflict!\nPlease check and try again.")
            else:
                messagebox.showwarning("Failure", "No solution exists for these clues.")

    def _update_grid_ui(self, solution_grid, color="#90EE90"):
        """Fills the UI grid with solution numbers and custom color."""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                val = solution_grid[r][c]
                self.grid_cells[r][c].delete(0, tk.END)
                if val != 0:
                    self.grid_cells[r][c].insert(0, str(val))
                    self.grid_cells[r][c].config(bg=color)
                else:
                    # Keep empty cells white
                    self.grid_cells[r][c].config(bg="white")

    def clear_grid(self):
        """Resets the grid and clues."""
        # Clear clues
        for clue_list in [self.top_clues, self.bottom_clues, self.left_clues, self.right_clues]:
            for entry in clue_list:
                entry.delete(0, tk.END)
        
        # Clear grid
        for row in self.grid_cells:
            for cell in row:
                cell.delete(0, tk.END)
                cell.config(bg="white")
        
        self.lbl_status.config(text="Status: Ready", foreground="blue")

    def run_tests(self):
        """Runs the performance test suite dynamically."""
        try:
            # Dynamically get the current directory of the script
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # Use sys.executable to ensure we use the same Python interpreter running this app
            result = subprocess.run(
                [sys.executable, "test_runner.py"], 
                cwd=current_dir, 
                capture_output=True, 
                text=True, 
                timeout=300
            )
            
            if result.returncode == 0:
                self._show_test_results(result.stdout)
            else:
                messagebox.showerror("Test Error", f"Tests failed:\n{result.stderr}")
        except subprocess.TimeoutExpired:
            messagebox.showerror("Test Error", "Tests took too long (timeout)")
        except Exception as e:
            messagebox.showerror("Test Error", f"Could not run tests: {e}")

    def _show_test_results(self, output):
        """Helper to display test results in a popup window."""
        test_window = tk.Toplevel(self.root)
        test_window.title("Performance Test Results")
        test_window.geometry("900x600")
        
        text_frame = ttk.Frame(test_window)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")
        
        text_widget = tk.Text(text_frame, yscrollcommand=scrollbar.set, font=('Courier', 10))
        text_widget.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=text_widget.yview)
        
        text_widget.insert("1.0", output)
        text_widget.config(state="disabled")
        
        ttk.Button(test_window, text="Close", command=test_window.destroy).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = SkyscraperApp(root)
    root.mainloop()
