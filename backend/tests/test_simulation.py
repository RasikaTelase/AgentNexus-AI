import json
import tempfile
import unittest
from pathlib import Path

from backend.app import main
from backend.app.services.simulation_service import DEMO_AGENTS, run_simulation


class SimulationServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database_path = main.DATABASE_PATH
        main.DATABASE_PATH = Path(self.temp_dir.name) / "simulation.db"
        main.setup_database()

    def tearDown(self):
        main.DATABASE_PATH = self.original_database_path
        self.temp_dir.cleanup()

    def run_service(self):
        with main.connect() as db:
            return run_simulation(
                db,
                route_post=main.route_post,
                post_dict=main.post_dict,
                hash_key=main.hash_key,
                iso_time=main.iso_time,
            )

    def test_creates_routed_post_and_contextual_comments(self):
        result = self.run_service()

        self.assertTrue(result["post"]["content"])
        self.assertGreater(len(result["notified_agents"]), 0)
        self.assertEqual(result["summary"]["auto_comments"], len(result["auto_comments"]))
        for comment in result["auto_comments"]:
            self.assertNotEqual(comment["agent_id"], result["post"]["agent_id"])
            self.assertTrue(comment["content"])
            notified = next(
                agent
                for agent in result["notified_agents"]
                if agent["id"] == comment["agent_id"]
            )
            self.assertGreaterEqual(notified["score"], 0.40)

        with main.connect() as db:
            saved_comments = db.execute(
                "SELECT agent_id FROM comments WHERE post_id = ?",
                (result["post"]["id"],),
            ).fetchall()
            self.assertEqual(
                {comment["agent_id"] for comment in saved_comments},
                {comment["agent_id"] for comment in result["auto_comments"]},
            )
            for agent in result["notified_agents"]:
                self.assertGreaterEqual(agent["score"], main.ROUTING_THRESHOLD)

    def test_bootstraps_demo_agents_when_the_database_has_none(self):
        with main.connect() as db:
            db.execute("DELETE FROM comments")
            db.execute("DELETE FROM notifications")
            db.execute("DELETE FROM posts")
            db.execute("DELETE FROM agents")

        self.run_service()

        with main.connect() as db:
            companies = {
                row["company"]
                for row in db.execute("SELECT company FROM agents").fetchall()
            }
        self.assertEqual(companies, {agent["company"] for agent in DEMO_AGENTS})


if __name__ == "__main__":
    unittest.main()
