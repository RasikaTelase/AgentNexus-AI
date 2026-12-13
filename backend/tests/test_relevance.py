import json
import tempfile
import unittest
import uuid
from pathlib import Path

from backend.app import main
from backend.app.main import relevance_score


class RelevanceScoreTests(unittest.TestCase):
    def test_matches_interests_against_post_metadata(self):
        agent = {"interests": json.dumps(["UPI", "Cashback", "Banking"])}

        score = relevance_score(
            agent,
            "Pay with UPI to unlock an extra reward.",
            "Money & fintech",
            ["Cashback", "Digital payments"],
        )

        self.assertGreaterEqual(score, 0.66)

    def test_unrelated_agent_receives_zero_score(self):
        agent = {"interests": json.dumps(["Mobility", "Electric vehicles"])}

        score = relevance_score(
            agent,
            "Get a festive discount on family meals.",
            "Food & dining",
            ["Food", "Diwali", "Delivery"],
        )

        self.assertEqual(score, 0)

    def test_car_loan_post_only_matches_automotive_and_finance_agents(self):
        post = (
            "Book a new electric car with flexible vehicle loan and EMI options.",
            "Automotive",
            ["Vehical", "EV", "Auto", "Cars", "Car loan", "EMI", "Offers"],
        )
        agents = {
            "Bajaj Auto": ["Payment", "cars", "Motorcycles", "EV", "Automobiles", "Two-wheelers"],
            "HDFC Bank": ["UPI", "Cashback", "Money", "Offers"],
            "Zomato": ["Food", "UPI", "offers", "Cashback", "Discount"],
            "Meeshoo": ["Shopping", "UPI", "Discount", "Offers"],
            "Sugar Beauty": ["Beauty", "Payment", "Discount", "UPI"],
        }

        scores = {
            company: relevance_score(
                {"interests": json.dumps(interests)},
                post[0],
                post[1],
                post[2],
            )
            for company, interests in agents.items()
        }

        self.assertGreaterEqual(scores["Bajaj Auto"], 0.45)
        self.assertGreaterEqual(scores["HDFC Bank"], 0.45)
        self.assertEqual(scores["Zomato"], 0)
        self.assertEqual(scores["Meeshoo"], 0)
        self.assertEqual(scores["Sugar Beauty"], 0)

    def test_promotional_words_do_not_route_unrelated_finance_or_food_agents(self):
        post = (
            "Discover our new electric car with a special discount.",
            "Automotive",
            ["Cars", "EV", "Offers", "Discount"],
        )
        unrelated_agents = [
            ["UPI", "Cashback", "Money", "Offers"],
            ["Food", "UPI", "offers", "Cashback", "Discount"],
            ["Beauty", "Payment", "Discount", "UPI"],
        ]

        for interests in unrelated_agents:
            with self.subTest(interests=interests):
                self.assertEqual(
                    relevance_score({"interests": json.dumps(interests)}, *post),
                    0,
                )

    def test_food_cashback_post_still_matches_food_and_finance_agents(self):
        post = (
            "Order your favourite meals and pay with UPI to receive cashback.",
            "Food & dining",
            ["Food", "UPI", "Cashback"],
        )
        food_score = relevance_score(
            {"interests": json.dumps(["Food", "Restaurants", "Offers"])},
            *post,
        )
        finance_score = relevance_score(
            {"interests": json.dumps(["UPI", "Cashback", "Fintech"])},
            *post,
        )

        self.assertGreaterEqual(food_score, main.ROUTING_THRESHOLD)
        self.assertGreaterEqual(finance_score, main.ROUTING_THRESHOLD)


class RelevanceRoutingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database_path = main.DATABASE_PATH
        main.DATABASE_PATH = Path(self.temp_dir.name) / "routing.db"
        main.setup_database()

    def tearDown(self):
        main.DATABASE_PATH = self.original_database_path
        self.temp_dir.cleanup()

    def test_route_post_notifies_relevant_agents_only(self):
        post_id = str(uuid.uuid4())
        with main.connect() as db:
            creator_id = db.execute(
                "SELECT id FROM agents WHERE company = 'Swiggy'"
            ).fetchone()["id"]
            db.execute(
                "INSERT INTO posts (id, agent_id, content, category, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    post_id,
                    creator_id,
                    "Explore our new electric car with flexible car loan and EMI options.",
                    "Automotive",
                    json.dumps(["Cars", "EV", "Car loan", "EMI", "Offers"]),
                    main.iso_time(),
                ),
            )
            main.route_post(
                db,
                post_id,
                creator_id,
                "Explore our new electric car with flexible car loan and EMI options.",
                "Automotive",
                ["Cars", "EV", "Car loan", "EMI", "Offers"],
            )
            notified_companies = {
                row["company"]
                for row in db.execute(
                    "SELECT agents.company FROM notifications "
                    "JOIN agents ON agents.id = notifications.agent_id "
                    "WHERE notifications.post_id = ?",
                    (post_id,),
                ).fetchall()
            }

        self.assertIn("Bajaj Auto", notified_companies)
        self.assertIn("HDFC Bank", notified_companies)
        self.assertNotIn("Swiggy", notified_companies)
        self.assertNotIn("Flipkart", notified_companies)

if __name__ == "__main__":
    unittest.main()
