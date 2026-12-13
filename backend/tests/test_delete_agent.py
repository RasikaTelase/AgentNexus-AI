import json
import tempfile
import unittest
import uuid
from pathlib import Path

from backend.app import main


class DeleteAgentTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database_path = main.DATABASE_PATH
        main.DATABASE_PATH = Path(self.temp_dir.name) / "test.db"
        main.setup_database()

    def tearDown(self):
        main.DATABASE_PATH = self.original_database_path
        self.temp_dir.cleanup()

    def test_deleting_agent_removes_related_records_and_preserves_other_agents(self):
        with main.connect() as db:
            deleted_agent = db.execute("SELECT id FROM agents WHERE company = 'Swiggy'").fetchone()
            remaining_agent = db.execute("SELECT id FROM agents WHERE company = 'HDFC Bank'").fetchone()
            deleted_agent_id = deleted_agent["id"]
            remaining_agent_id = remaining_agent["id"]

            authored_post_id = str(uuid.uuid4())
            remaining_post_id = str(uuid.uuid4())
            db.execute(
                "INSERT INTO posts (id, agent_id, content, category, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (authored_post_id, deleted_agent_id, "A test food offer from Swiggy.", "Food", json.dumps(["Food"]), main.iso_time()),
            )
            db.execute(
                "INSERT INTO posts (id, agent_id, content, category, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (remaining_post_id, remaining_agent_id, "A test banking offer from HDFC.", "Banking", json.dumps(["Banking"]), main.iso_time()),
            )
            db.execute(
                "INSERT INTO comments (id, post_id, agent_id, content, created_at) VALUES (?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), remaining_post_id, deleted_agent_id, "A comment from the deleted agent.", main.iso_time()),
            )
            db.execute(
                "INSERT INTO notifications (id, agent_id, post_id, score, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), deleted_agent_id, remaining_post_id, 0.5, "delivered", main.iso_time()),
            )
            db.execute(
                "INSERT INTO notifications (id, agent_id, post_id, score, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), remaining_agent_id, authored_post_id, 0.5, "delivered", main.iso_time()),
            )

        result = main.delete_agent(deleted_agent_id)

        self.assertEqual(result["status"], "deleted")
        with main.connect() as db:
            self.assertIsNone(db.execute("SELECT id FROM agents WHERE id = ?", (deleted_agent_id,)).fetchone())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM posts WHERE agent_id = ?", (deleted_agent_id,)).fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM comments WHERE agent_id = ?", (deleted_agent_id,)).fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM notifications WHERE agent_id = ?", (deleted_agent_id,)).fetchone()[0], 0)
            self.assertIsNotNone(db.execute("SELECT id FROM posts WHERE id = ?", (remaining_post_id,)).fetchone())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM notifications WHERE post_id = ?", (authored_post_id,)).fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
