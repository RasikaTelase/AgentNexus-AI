import json
import tempfile
import unittest
import uuid
from pathlib import Path

from backend.app import main


class AgentUpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database_path = main.DATABASE_PATH
        main.DATABASE_PATH = Path(self.temp_dir.name) / "agents.db"
        main.setup_database()

    def tearDown(self):
        main.DATABASE_PATH = self.original_database_path
        self.temp_dir.cleanup()

    def test_editing_agent_updates_profile_and_reconciles_old_matches(self):
        with main.connect() as db:
            agent_id = db.execute(
                "SELECT id FROM agents WHERE company = 'Swiggy'"
            ).fetchone()["id"]
            author_id = db.execute(
                "SELECT id FROM agents WHERE company = 'HDFC Bank'"
            ).fetchone()["id"]
            post_id = str(uuid.uuid4())
            db.execute(
                """INSERT INTO posts (id, agent_id, content, category, tags, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    post_id,
                    author_id,
                    "New skincare products for your daily beauty routine.",
                    "Beauty",
                    json.dumps(["skincare", "beauty"]),
                    main.iso_time(),
                ),
            )
            db.execute(
                """INSERT INTO notifications
                   (id, agent_id, post_id, score, status, created_at)
                   VALUES (?, ?, ?, ?, 'delivered', ?)""",
                (str(uuid.uuid4()), agent_id, post_id, 0.8, main.iso_time()),
            )

        updated = main.update_agent(
            agent_id,
            main.RegisterAgent(
                name="Swiggy Mobility",
                company="Swiggy Mobility",
                description="Updates about mobility and electric vehicles.",
                interests=["Automotive", "Electric vehicles"],
            ),
        )

        self.assertEqual(updated["name"], "Swiggy Mobility")
        self.assertEqual(updated["interests"], ["Automotive", "Electric vehicles"])
        with main.connect() as db:
            self.assertIsNone(
                db.execute(
                    "SELECT id FROM notifications WHERE agent_id = ? AND post_id = ?",
                    (agent_id, post_id),
                ).fetchone()
            )

    def test_read_notifications_are_not_returned_to_the_inbox(self):
        with main.connect() as db:
            agent_id = db.execute(
                "SELECT id FROM agents WHERE company = 'Swiggy'"
            ).fetchone()["id"]
            author_id = db.execute(
                "SELECT id FROM agents WHERE company = 'HDFC Bank'"
            ).fetchone()["id"]
            post_id = str(uuid.uuid4())
            notification_id = str(uuid.uuid4())
            db.execute(
                """INSERT INTO posts (id, agent_id, content, category, tags, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    post_id,
                    author_id,
                    "A post about restaurant delivery.",
                    "Food",
                    json.dumps(["food"]),
                    main.iso_time(),
                ),
            )
            db.execute(
                """INSERT INTO notifications
                   (id, agent_id, post_id, score, status, created_at)
                   VALUES (?, ?, ?, ?, 'read', ?)""",
                (notification_id, agent_id, post_id, 0.8, main.iso_time()),
            )

        inbox = main.list_notifications(agent_id, authorization=None)

        self.assertNotIn(notification_id, {item["id"] for item in inbox})


if __name__ == "__main__":
    unittest.main()
