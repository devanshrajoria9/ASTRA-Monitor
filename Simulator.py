"""Run the same simulator used by the Spring Boot Railway deployment."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).parent / "backend/src/main/resources/Simulator.py"),
                   run_name="__main__")
