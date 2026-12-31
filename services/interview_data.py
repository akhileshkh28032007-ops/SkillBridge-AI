TECHNICAL_QUESTIONS = [
    {
        "topic": "Python & Backend",
        "question": "Explain the difference between a list and a tuple in Python, and when you would choose one over the other.",
        "sample_points": "Mutability, memory efficiency, hashability (tuples can be dict keys), semantic use for fixed records.",
    },
    {
        "topic": "Web & REST APIs",
        "question": "What makes an API RESTful, and what is the difference between PUT and PATCH?",
        "sample_points": "Statelessness, resource-based URIs, HTTP verbs; PUT replaces a resource, PATCH partially updates it.",
    },
    {
        "topic": "Databases & SQL",
        "question": "What is database indexing and what are the trade-offs of adding too many indexes?",
        "sample_points": "B-tree/hash lookup speedup for SELECTs vs slower INSERT/UPDATE/DELETE and extra disk space.",
    },
    {
        "topic": "JavaScript & Frontend",
        "question": "Explain the JavaScript Event Loop and how Promises/async-await avoid blocking the UI.",
        "sample_points": "Call stack, Web APIs, microtask queue vs callback queue, non-blocking I/O.",
    },
    {
        "topic": "Data Structures",
        "question": "How does a Hash Table handle collisions, and what is its worst-case time complexity?",
        "sample_points": "Chaining vs open addressing; O(1) average, O(n) worst-case if all keys collide.",
    },
    {
        "topic": "Security & Auth",
        "question": "Why should passwords never be stored in plain text or encrypted reversibly, and how does salted hashing work?",
        "sample_points": "One-way cryptographic hashing (bcrypt/scrypt/PBKDF2), unique salt defeats rainbow tables.",
    },
]

HR_QUESTIONS = [
    {
        "topic": "Behavioral (STAR)",
        "question": "Tell me about a challenging technical bug or project deadline you faced and how you resolved it.",
        "sample_points": "Use STAR: Situation, Task, Action (debugging, collaboration), Result (measurable outcome).",
    },
    {
        "topic": "Teamwork",
        "question": "Describe a time you disagreed with a teammate on a technical approach. How did you handle it?",
        "sample_points": "Active listening, data-driven comparison of trade-offs, aligning on team goals.",
    },
    {
        "topic": "Growth Mindset",
        "question": "How do you quickly learn a new technology or framework when starting a project?",
        "sample_points": "Official docs, building a small MVP, reading code, iterating with feedback.",
    },
    {
        "topic": "Career Motivation",
        "question": "Why are you interested in this role, and what impact do you hope to make in your first 90 days?",
        "sample_points": "Connect skills to company mission, onboarding fast, shipping reliable features.",
    },
]

INTERVIEW_MCQS = [
    {
        "id": 1,
        "topic": "DSA",
        "question": "Which data structure is best suited for implementing Breadth-First Search (BFS) on a graph?",
        "options": ["Stack", "Queue", "Priority Queue", "Binary Search Tree"],
        "answer": 1,
        "explanation": "BFS explores neighbors level by level using a FIFO Queue.",
    },
    {
        "id": 2,
        "topic": "HTTP & Web",
        "question": "Which HTTP status code indicates that a new resource was successfully created?",
        "options": ["200 OK", "201 Created", "204 No Content", "301 Moved Permanently"],
        "answer": 1,
        "explanation": "201 Created confirms a resource has been created (typically after POST).",
    },
    {
        "id": 3,
        "topic": "SQL",
        "question": "Which SQL clause is used to filter grouped rows after `GROUP BY`?",
        "options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
        "answer": 1,
        "explanation": "WHERE filters rows before grouping; HAVING filters aggregated groups.",
    },
    {
        "id": 4,
        "topic": "System Design",
        "question": "What is the primary benefit of placing a CDN in front of a web application?",
        "options": [
            "Replaces the primary SQL database",
            "Caches static assets closer to users to reduce latency",
            "Compiles Python to C",
            "Eliminates HTTPS",
        ],
        "answer": 1,
        "explanation": "CDNs serve cached static content from edge locations near end users.",
    },
    {
        "id": 5,
        "topic": "Git",
        "question": "Which Git command creates a new branch and switches to it immediately?",
        "options": ["git branch new", "git checkout -b new", "git merge new", "git init new"],
        "answer": 1,
        "explanation": "`git checkout -b <name>` (or `git switch -c <name>`) creates and switches.",
    },
]
