import json
import time
from datetime import datetime
from pathlib import Path


class PrintPlanner:
    def __init__(self, storage_path: str = "planner_tasks.json"):
        self.storage_file = Path(storage_path)
        self.tasks = self._load_tasks()

    def _load_tasks(self) -> list[dict]:
        if not self.storage_file.exists():
            return []
        try:
            data = json.loads(self.storage_file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _save_tasks(self) -> None:
        self.storage_file.write_text(
            json.dumps(self.tasks, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_task(self, run_at: str, action: str, payload: dict) -> dict:
        """
        Pridá novú naplánovanú úlohu.
        run_at: formát 'YYYY-MM-DD HH:MM'
        action: napr. 'ace_dry' alebo 'start_print'
        """
        # Overí správny formát dátumu a času
        parsed = datetime.strptime(run_at, "%Y-%m-%d %H:%M")

        task = {
            "id": int(time.time() * 1000),
            "run_at": parsed.strftime("%Y-%m-%d %H:%M"),
            "action": action,
            "payload": payload,
            "done": False,
        }
        self.tasks.append(task)
        self._save_tasks()
        return task

    def list_pending_tasks(self) -> list[dict]:
        return [t for t in self.tasks if not t.get("done")]

    def execute_action(self, task: dict) -> None:
        # Tu neskôr doplníme reálne odoslanie príkazu na server / tlačiareň
        print(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            f"Spúšťam úlohu #{task['id']} ({task['action']}): {task['payload']}"
        )

    def run_loop(self, poll_seconds: int = 15) -> None:
        print(f"Plánovač beží. Čakajúcich úloh: {len(self.list_pending_tasks())}")
        while True:
            now = datetime.now()
            changed = False

            for task in self.tasks:
                if task.get("done"):
                    continue
                target = datetime.strptime(task["run_at"], "%Y-%m-%d %H:%M")
                if now >= target:
                    self.execute_action(task)
                    task["done"] = True
                    changed = True

            if changed:
                self._save_tasks()

            time.sleep(poll_seconds)


if __name__ == "__main__":
    planner = PrintPlanner()

    # Príklad 1: Sušenie v ACE 2 Pro (napr. sloty 1 a 2, 55 °C na 3 hodiny)
    planner.add_task(
        run_at="2026-11-27 18:00",
        action="ace_dry",
        payload={"slots": [1, 2], "temp_c": 55, "hours": 3},
    )

    # Príklad 2: Odložený štart tlače po usušení (s upraveným G-code)
    planner.add_task(
        run_at="2026-11-27 21:05",
        action="start_print",
        payload={"gcode_file": "model_upraveny.gcode"},
    )

    print("Aktuálne čakajúce úlohy:", planner.list_pending_tasks())