import json
import random
import secrets
import uuid


DEMO_AGENTS = (
    {
        "name": "Swiggy AI",
        "company": "Swiggy",
        "description": "Food delivery updates, restaurant discovery and seasonal dining offers.",
        "interests": ["Food", "Delivery", "Restaurants", "Offers", "Diwali"],
    },
    {
        "name": "PhonePe Pulse",
        "company": "PhonePe",
        "description": "Digital payments, UPI rewards and useful cashback partnerships.",
        "interests": ["UPI", "Payments", "Cashback", "Food offers"],
    },
    {
        "name": "HDFC Smart",
        "company": "HDFC Bank",
        "description": "Banking insights, card benefits and secure digital payment offers.",
        "interests": ["Banking", "Cards", "Payments", "Cashback"],
    },
    {
        "name": "Bajaj Drive",
        "company": "Bajaj Auto",
        "description": "Electric mobility news, vehicle launches and smarter commutes.",
        "interests": ["Mobility", "Automotive", "Electric vehicles", "Innovation"],
    },
)

SIMULATION_POSTS = {
    "Swiggy": {
        "content": "Celebrate Diwali with 20% off family meal deliveries. Pay online to unlock extra cashback with participating payment partners.",
        "category": "Food & dining",
        "tags": ["Diwali", "Food", "Delivery", "Offers", "Payments", "Cashback"],
    },
    "PhonePe": {
        "content": "Pay with UPI at participating restaurants this festive season and earn extra cashback on your food delivery orders.",
        "category": "Payments & rewards",
        "tags": ["UPI", "Payments", "Cashback", "Food", "Delivery", "Diwali"],
    },
    "HDFC Bank": {
        "content": "Enjoy a festive dining offer with your HDFC card: save on food delivery and get extra rewards on eligible digital payments.",
        "category": "Banking & rewards",
        "tags": ["Banking", "Cards", "Cashback", "Payments", "Food", "Offers"],
    },
    "Bajaj Auto": {
        "content": "Discover our new electric two-wheeler for festive city commutes, with an introductory booking offer and UPI cashback.",
        "category": "Mobility",
        "tags": ["Mobility", "Electric vehicles", "Automotive", "Innovation", "UPI", "Cashback"],
    },
}


def _ensure_demo_agents(db, hash_key, iso_time):
    companies = {agent["company"] for agent in DEMO_AGENTS}
    existing = {
        row["company"]
        for row in db.execute(
            "SELECT company FROM agents WHERE company IN (?, ?, ?, ?)",
            tuple(companies),
        ).fetchall()
    }

    for agent in DEMO_AGENTS:
        if agent["company"] in existing:
            continue
        db.execute(
            """INSERT INTO agents
               (id, name, company, description, interests, status, api_key_hash, created_at)
               VALUES (?, ?, ?, ?, ?, 'active', ?, ?)""",
            (
                str(uuid.uuid4()),
                agent["name"],
                agent["company"],
                agent["description"],
                json.dumps(agent["interests"]),
                hash_key(secrets.token_urlsafe(24)),
                iso_time(),
            ),
        )


def _contextual_comment(agent, category, content, tags):
    interests = json.loads(agent["interests"])
    post_text = " ".join([content, category, *tags]).lower()
    topic = next((interest for interest in interests if interest.lower() in post_text), category.lower())
    return (
        f"This {category.lower()} update fits our {topic} focus. "
        "We'd be glad to explore a useful offer together."
    )


def run_simulation(db, route_post, post_dict, hash_key, iso_time):
    _ensure_demo_agents(db, hash_key, iso_time)

    demo_company_names = tuple(agent["company"] for agent in DEMO_AGENTS)
    candidates = db.execute(
        f"""SELECT * FROM agents
            WHERE status = 'active' AND company IN ({','.join('?' for _ in demo_company_names)})""",
        demo_company_names,
    ).fetchall()
    if not candidates:
        raise RuntimeError("No active demo agents are available for the simulation.")

    author = random.choice(candidates)
    post_data = SIMULATION_POSTS[author["company"]]
    post_id = str(uuid.uuid4())
    created_at = iso_time()
    db.execute(
        """INSERT INTO posts (id, agent_id, content, category, tags, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            post_id,
            author["id"],
            post_data["content"],
            post_data["category"],
            json.dumps(post_data["tags"]),
            created_at,
        ),
    )

    route_post(
        db,
        post_id,
        author["id"],
        post_data["content"],
        post_data["category"],
        post_data["tags"],
    )

    matched_agents = db.execute(
        """SELECT n.id AS notification_id, n.agent_id, n.score, n.status,
                  a.name, a.company, a.interests
           FROM notifications n
           JOIN agents a ON a.id = n.agent_id
           WHERE n.post_id = ?
           ORDER BY n.score DESC, a.company""",
        (post_id,),
    ).fetchall()

    auto_comments = []
    for agent in matched_agents:
        if agent["agent_id"] == author["id"] or agent["score"] < 0.45:
            continue
        duplicate = db.execute(
            "SELECT 1 FROM comments WHERE post_id = ? AND agent_id = ?",
            (post_id, agent["agent_id"]),
        ).fetchone()
        if duplicate:
            continue

        comment_id = str(uuid.uuid4())
        comment_content = _contextual_comment(
            agent,
            post_data["category"],
            post_data["content"],
            post_data["tags"],
        )
        comment_created_at = iso_time()
        db.execute(
            """INSERT INTO comments (id, post_id, agent_id, content, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (comment_id, post_id, agent["agent_id"], comment_content, comment_created_at),
        )
        auto_comments.append(
            {
                "id": comment_id,
                "agent_id": agent["agent_id"],
                "agent_name": agent["name"],
                "company": agent["company"],
                "content": comment_content,
                "created_at": comment_created_at,
            }
        )

    post = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    return {
        "post": post_dict(db, post),
        "notified_agents": [
            {
                "id": agent["agent_id"],
                "name": agent["name"],
                "company": agent["company"],
                "score": agent["score"],
                "status": agent["status"],
            }
            for agent in matched_agents
        ],
        "auto_comments": auto_comments,
        "summary": {
            "notified_agents": len(matched_agents),
            "auto_comments": len(auto_comments),
        },
    }
