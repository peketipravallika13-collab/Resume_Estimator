"""
nlp_engine.py
Core NLP logic:
  - PDF / DOCX text extraction
  - Skill keyword extraction from a curated skills dictionary
  - Match score + level-aware gap analysis
  - Rich multi-platform course + certification recommendations
"""
import re
import io
import json
from typing import Tuple, Dict, List, Set

import pdfplumber
from docx import Document

# ─────────────────────────────────────────────────────────────────────────────
# 1. COMPREHENSIVE SKILL DICTIONARY  (100 + skills, multi-alias)
# ─────────────────────────────────────────────────────────────────────────────
SKILLS_DB: Dict[str, List[str]] = {
    # ── Programming Languages ──────────────────────────────────────────────
    "Python":          ["python", "py", "python3", "python 3"],
    "JavaScript":      ["javascript", "js", "es6", "es2015", "ecmascript"],
    "TypeScript":      ["typescript", "ts"],
    "Java":            ["java", "jvm", "java 8", "java 11", "java 17"],
    "C++":             ["c\\+\\+", "cpp", "c plus plus"],
    "C#":              ["c#", "c sharp", "csharp", "dotnet c#"],
    "Go":              ["golang", "go lang", r"\bgo\b"],
    "Rust":            ["rust", "rustlang"],
    "PHP":             ["php", "php7", "php8"],
    "Swift":           ["swift", "swiftui"],
    "Kotlin":          ["kotlin"],
    "R":               [r"\br\b", "r language", "r programming", "rstudio"],
    "Scala":           ["scala"],
    "Ruby":            ["ruby", "ruby on rails", "rails"],
    "MATLAB":          ["matlab"],
    "Perl":            ["perl"],
    "Dart":            ["dart", "dart lang"],
    "Julia":           ["julia", "julialang"],
    "Haskell":         ["haskell"],
    "Lua":             ["lua"],

    # ── SQL & Databases ────────────────────────────────────────────────────
    "SQL":             ["sql", "structured query language", "t-sql", "plsql", "pl/sql"],
    "MySQL":           ["mysql"],
    "PostgreSQL":      ["postgresql", "postgres", "psql"],
    "SQLite":          ["sqlite"],
    "Oracle DB":       ["oracle", "oracle db", "oracle database"],
    "Microsoft SQL Server": ["sql server", "mssql", "microsoft sql"],
    "MongoDB":         ["mongodb", "mongo"],
    "Redis":           ["redis"],
    "Cassandra":       ["cassandra", "apache cassandra"],
    "Elasticsearch":   ["elasticsearch", "elastic search", "opensearch"],
    "Firebase":        ["firebase", "firestore", "firebase realtime"],
    "DynamoDB":        ["dynamodb", "dynamo db"],
    "Neo4j":           ["neo4j", "graph database"],
    "InfluxDB":        ["influxdb"],

    # ── Web Frameworks ────────────────────────────────────────────────────
    "React":           ["react", "react.js", "reactjs", "react native"],
    "Angular":         ["angular", "angularjs", "angular 2+"],
    "Vue.js":          ["vue", "vue.js", "vuejs", "vue 3"],
    "Next.js":         ["next.js", "nextjs", "next js"],
    "Svelte":          ["svelte", "sveltekit"],
    "Node.js":         ["node.js", "nodejs", "node js"],
    "Express.js":      ["express", "express.js", "expressjs"],
    "Django":          ["django", "django rest framework", "drf"],
    "FastAPI":         ["fastapi", "fast api"],
    "Flask":           ["flask"],
    "Spring Boot":     ["spring", "spring boot", "spring mvc", "spring framework"],
    "ASP.NET":         ["asp.net", "asp.net core", "dotnet", ".net core"],
    "Laravel":         ["laravel"],
    "NestJS":          ["nestjs", "nest.js"],
    "GraphQL":         ["graphql", "apollo graphql"],
    "REST API":        ["rest", "restful", "rest api", "api development", "http api"],
    "gRPC":            ["grpc", "protobuf", "protocol buffers"],

    # ── AI / ML / Data Science ────────────────────────────────────────────
    "Machine Learning":      ["machine learning", r"\bml\b", "predictive modeling", "supervised learning", "unsupervised learning"],
    "Deep Learning":         ["deep learning", r"\bdl\b", "neural network", "neural networks", "backpropagation"],
    "NLP":                   ["nlp", "natural language processing", "text analytics", "text mining", "text classification"],
    "Computer Vision":       ["computer vision", "image recognition", "object detection", "image classification", "opencv"],
    "Data Analysis":         ["data analysis", "data analytics", "eda", "exploratory data analysis", "statistical analysis"],
    "Data Science":          ["data science", "data scientist"],
    "Data Engineering":      ["data engineering", "data pipeline", "etl", "elt", "data warehouse"],
    "Generative AI":         ["generative ai", "gen ai", "large language model", "llm", "gpt", "chatgpt", "openai", "gemini", "claude"],
    "Reinforcement Learning":["reinforcement learning", r"\brl\b", "q-learning", "ppo", "dqn"],
    "Time Series":           ["time series", "forecasting", "arima", "lstm forecasting"],
    "Feature Engineering":   ["feature engineering", "feature selection", "dimensionality reduction"],
    "MLOps":                 ["mlops", "ml pipeline", "model deployment", "model serving", "model monitoring"],
    "RAG":                   ["rag", "retrieval augmented generation", "vector search", "vector database"],
    "LangChain":             ["langchain", "lang chain"],
    "Prompt Engineering":    ["prompt engineering", "prompt design", "few-shot", "chain of thought"],

    # ── ML Libraries ───────────────────────────────────────────────────────
    "TensorFlow":      ["tensorflow", r"\btf\b", "keras tensorflow"],
    "PyTorch":         ["pytorch", "torch"],
    "Keras":           ["keras"],
    "Scikit-learn":    ["scikit-learn", "sklearn", "scikit learn"],
    "Pandas":          ["pandas"],
    "NumPy":           ["numpy"],
    "Matplotlib":      ["matplotlib"],
    "Seaborn":         ["seaborn"],
    "OpenCV":          ["opencv", "cv2"],
    "NLTK":            ["nltk", "natural language toolkit"],
    "spaCy":           ["spacy", "spacy nlp"],
    "Hugging Face":    ["hugging face", "huggingface", "transformers", "bert", "gpt2 huggingface"],
    "XGBoost":         ["xgboost", "xgb"],
    "LightGBM":        ["lightgbm", "lgbm"],
    "Streamlit":       ["streamlit"],
    "Plotly":          ["plotly", "plotly dash", "dash"],

    # ── Cloud Platforms ────────────────────────────────────────────────────
    "AWS":             ["aws", "amazon web services", "ec2", "s3", "lambda", "sagemaker", "aws cloud"],
    "Azure":           ["azure", "microsoft azure", "azure cloud", "azure devops"],
    "GCP":             ["gcp", "google cloud", "google cloud platform", "bigquery", "vertex ai"],
    "Kubernetes":      ["kubernetes", "k8s", "eks", "aks", "gke"],
    "Docker":          ["docker", "containerization", "dockerfile", "docker compose"],
    "Terraform":       ["terraform", "iac", "infrastructure as code", "hashicorp"],
    "Ansible":         ["ansible", "configuration management"],
    "CI/CD":           ["ci/cd", "github actions", "jenkins", "gitlab ci", "circleci", "devops pipeline", "continuous integration"],
    "Serverless":      ["serverless", "faas", "aws lambda", "cloud functions"],

    # ── Frontend Tools ─────────────────────────────────────────────────────
    "HTML":            ["html", "html5"],
    "CSS":             ["css", "css3", "scss", "sass"],
    "Tailwind CSS":    ["tailwind", "tailwindcss", "tailwind css"],
    "Bootstrap":       ["bootstrap"],
    "Redux":           ["redux", "redux toolkit", "zustand", "state management"],
    "Webpack":         ["webpack", "bundler", "vite", "rollup"],
    "TypeScript":      ["typescript", "ts"],

    # ── DevOps & Tools ─────────────────────────────────────────────────────
    "Git":             ["git", "github", "gitlab", "bitbucket", "version control"],
    "Linux":           ["linux", "unix", "bash scripting", "shell scripting"],
    "Microservices":   ["microservices", "micro services", "service mesh", "istio"],
    "Kafka":           ["kafka", "apache kafka", "message queue", "event streaming"],
    "Spark":           ["apache spark", "pyspark", "spark streaming"],
    "Hadoop":          ["hadoop", "hdfs", "mapreduce", "hive"],
    "Airflow":         ["airflow", "apache airflow", "workflow orchestration"],
    "dbt":             ["dbt", "data build tool"],

    # ── BI & Analytics ─────────────────────────────────────────────────────
    "Power BI":        ["power bi", "powerbi", "microsoft power bi"],
    "Tableau":         ["tableau", "tableau desktop"],
    "Excel":           ["excel", "ms excel", "microsoft excel", "vba", "pivot table"],
    "Looker":          ["looker", "looker studio", "google data studio"],

    # ── Soft Skills ────────────────────────────────────────────────────────
    "Communication":   ["communication", "presentation skills", "stakeholder management"],
    "Leadership":      ["leadership", "team lead", "people management", "team management"],
    "Agile":           ["agile", "scrum", "kanban", "jira", "sprint", "retrospective"],
    "Problem Solving": ["problem solving", "analytical thinking", "critical thinking"],
    "Project Management": ["project management", "pmp", "prince2"],

    # ── Cybersecurity ──────────────────────────────────────────────────────
    "Cybersecurity":   ["cybersecurity", "cyber security", "penetration testing", "owasp", "ethical hacking"],
    "Network Security":["network security", "firewall", "vpn", "zero trust"],
    "Cryptography":    ["cryptography", "encryption", "ssl", "tls"],

    # ── Mobile ────────────────────────────────────────────────────────────
    "React Native":    ["react native", "expo"],
    "Flutter":         ["flutter", "flutter dart"],
    "Android":         ["android", "android development", "android studio"],
    "iOS":             ["ios", "xcode", "swiftui", "objective-c"],

    # ── Web Architecture Categories ────────────────────────────────────────
    "Frontend":        ["frontend", "front-end", "front end", "client-side", "ui development"],
    "Backend":         ["backend", "back-end", "back end", "server-side"],
    "Database":        ["database", "databases", "rdbms", "dbms", "nosql"],

    # ── Blockchain ────────────────────────────────────────────────────────
    "Blockchain":      ["blockchain", "smart contract", "solidity", "web3", "ethereum", "defi"],
}

# Category equivalents: if JD asks for a broad category ("Frontend", "Backend", "Database"),
# having concrete technologies in that category satisfies the requirement.
CATEGORY_EQUIVALENTS: Dict[str, Set[str]] = {
    "Frontend": {
        "HTML", "CSS", "JavaScript", "TypeScript", "React", "Angular",
        "Vue.js", "Next.js", "Svelte", "Tailwind CSS", "Bootstrap", "Redux", "Webpack",
    },
    "Backend": {
        "Node.js", "Express.js", "Django", "FastAPI", "Flask", "Spring Boot",
        "ASP.NET", "Laravel", "NestJS", "REST API", "GraphQL", "gRPC",
        "Python", "Java", "Go", "PHP", "Ruby",
    },
    "Database": {
        "SQL", "MySQL", "PostgreSQL", "SQLite", "Oracle DB",
        "Microsoft SQL Server", "MongoDB", "Redis", "Cassandra",
        "Elasticsearch", "Firebase", "DynamoDB", "Neo4j", "InfluxDB",
    },
}

# Role-to-required-skills mapping when a user enters a target role (or short JD)
ROLE_SKILLS_MAP: List[Tuple[str, List[str]]] = [
    (r"\b(full\s*-?\s*stack)\b", [
        "HTML", "CSS", "JavaScript", "TypeScript", "Frontend", "Backend", "Database",
        "React", "Node.js", "Express.js", "SQL", "MongoDB", "REST API", "Git", "Docker",
    ]),
    (r"\b(web\s*dev(elopment|eloper)?|web\s*engineer)\b", [
        "HTML", "CSS", "JavaScript", "Frontend", "Backend", "Database",
        "React", "Node.js", "REST API", "SQL", "Git",
    ]),
    (r"\b(front\s*-?\s*end)\b", [
        "HTML", "CSS", "JavaScript", "TypeScript", "Frontend",
        "React", "Tailwind CSS", "Redux", "REST API", "Git",
    ]),
    (r"\b(back\s*-?\s*end)\b", [
        "Python", "Node.js", "Backend", "Database", "SQL",
        "PostgreSQL", "MongoDB", "REST API", "Docker", "Git", "CI/CD",
    ]),
    (r"\b(ml\s*engineer|machine\s*learning)\b", [
        "Python", "Machine Learning", "Deep Learning", "Scikit-learn",
        "TensorFlow", "PyTorch", "Pandas", "NumPy", "NLP", "MLOps", "SQL", "Docker", "Git",
    ]),
    (r"\b(gen(erative)?\s*ai|llm\s*engineer|ai\s*engineer)\b", [
        "Python", "Generative AI", "Machine Learning", "Deep Learning",
        "NLP", "LangChain", "RAG", "Prompt Engineering", "Hugging Face", "FastAPI", "Docker",
    ]),
    (r"\b(data\s*scien(ce|tist))\b", [
        "Python", "SQL", "Machine Learning", "Data Science", "Data Analysis",
        "Pandas", "NumPy", "Scikit-learn", "Matplotlib", "Seaborn", "Feature Engineering",
    ]),
    (r"\b(data\s*analy(st|tics)|business\s*analy(st|tics))\b", [
        "SQL", "Excel", "Python", "Data Analysis", "Power BI", "Tableau", "Pandas", "Matplotlib",
    ]),
    (r"\b(data\s*engineer)\b", [
        "Python", "SQL", "Data Engineering", "Spark", "Airflow", "Kafka", "dbt", "AWS", "Docker", "PostgreSQL",
    ]),
    (r"\b(devops|sre|site\s*reliability|cloud\s*engineer)\b", [
        "Linux", "Docker", "Kubernetes", "AWS", "Terraform", "CI/CD", "Git", "Python", "Ansible",
    ]),
    (r"\b(mobile\s*dev(elopment|eloper)?|android\s*dev|ios\s*dev|flutter\s*dev)\b", [
        "React Native", "Flutter", "Android", "iOS", "JavaScript", "Kotlin", "Swift", "REST API", "Git",
    ]),
    (r"\b(cyber\s*security|security\s*engineer|security\s*analyst)\b", [
        "Cybersecurity", "Network Security", "Cryptography", "Linux", "Python", "AWS",
    ]),
    (r"\b(python\s*dev(eloper)?)\b", [
        "Python", "Django", "FastAPI", "Flask", "SQL", "PostgreSQL", "REST API", "Docker", "Git",
    ]),
    (r"\b(java\s*dev(eloper)?)\b", [
        "Java", "Spring Boot", "SQL", "MySQL", "REST API", "Microservices", "Docker", "Git",
    ]),
]


# ─────────────────────────────────────────────────────────────────────────────
# 2. RICH MULTI-PLATFORM COURSE + CERTIFICATION MAP
# ─────────────────────────────────────────────────────────────────────────────
# Each entry: list of resources with keys:
#   platform, url, title, free (bool), duration, level, has_cert (bool), cert_url
# ─────────────────────────────────────────────────────────────────────────────
RICH_COURSE_MAP: Dict[str, List[Dict]] = {
    "Python": [
        {"platform": "Python.org", "title": "Official Python Tutorial", "url": "https://docs.python.org/3/tutorial/", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "Python for Everybody", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "free": True, "duration": "40 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"},
        {"platform": "Coursera", "title": "Python for Everybody Specialization", "url": "https://www.coursera.org/specializations/python", "free": False, "duration": "8 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/python"},
        {"platform": "Kaggle", "title": "Python (Free)", "url": "https://www.kaggle.com/learn/python", "free": True, "duration": "5 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.kaggle.com/learn/python"},
        {"platform": "YouTube", "title": "Python Full Course – Mosh", "url": "https://www.youtube.com/watch?v=_uQrJ0TkZlc", "free": True, "duration": "6 hrs", "level": "Beginner", "has_cert": False},
    ],
    "Machine Learning": [
        {"platform": "Coursera", "title": "Machine Learning Specialization – Andrew Ng", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "free": False, "duration": "3 months", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/machine-learning-introduction"},
        {"platform": "Google", "title": "Machine Learning Crash Course", "url": "https://developers.google.com/machine-learning/crash-course", "free": True, "duration": "15 hrs", "level": "Intermediate", "has_cert": False},
        {"platform": "Kaggle", "title": "Intro to Machine Learning", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "free": True, "duration": "3 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.kaggle.com/learn/intro-to-machine-learning"},
        {"platform": "fast.ai", "title": "Practical Machine Learning", "url": "https://course.fast.ai/", "free": True, "duration": "7 weeks", "level": "Intermediate", "has_cert": False},
        {"platform": "edX", "title": "Professional Certificate in ML – MITx", "url": "https://www.edx.org/certificates/professional-certificate/mitx-machine-learning-with-python-from-linear-models-to-deep-learning", "free": False, "duration": "6 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.edx.org/certificates/professional-certificate/mitx-machine-learning-with-python-from-linear-models-to-deep-learning"},
    ],
    "Deep Learning": [
        {"platform": "Coursera", "title": "Deep Learning Specialization – Andrew Ng", "url": "https://www.coursera.org/specializations/deep-learning", "free": False, "duration": "5 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/deep-learning"},
        {"platform": "fast.ai", "title": "Practical Deep Learning for Coders", "url": "https://course.fast.ai/", "free": True, "duration": "7 weeks", "level": "Intermediate", "has_cert": False},
        {"platform": "YouTube", "title": "Neural Networks: Zero to Hero – Andrej Karpathy", "url": "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ", "free": True, "duration": "10 hrs", "level": "Advanced", "has_cert": False},
        {"platform": "PyTorch", "title": "PyTorch Deep Learning (Official)", "url": "https://pytorch.org/tutorials/", "free": True, "duration": "Self-paced", "level": "Advanced", "has_cert": False},
    ],
    "NLP": [
        {"platform": "Hugging Face", "title": "NLP Course (Free)", "url": "https://huggingface.co/learn/nlp-course/chapter1/1", "free": True, "duration": "4 weeks", "level": "Intermediate", "has_cert": True, "cert_url": "https://huggingface.co/learn/nlp-course"},
        {"platform": "Coursera", "title": "Natural Language Processing Specialization", "url": "https://www.coursera.org/specializations/natural-language-processing", "free": False, "duration": "4 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/natural-language-processing"},
        {"platform": "Stanford", "title": "CS224N: NLP with Deep Learning", "url": "https://web.stanford.edu/class/cs224n/", "free": True, "duration": "10 weeks", "level": "Advanced", "has_cert": False},
        {"platform": "Kaggle", "title": "Natural Language Processing", "url": "https://www.kaggle.com/learn/natural-language-processing", "free": True, "duration": "3 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.kaggle.com/learn/natural-language-processing"},
    ],
    "Data Science": [
        {"platform": "Kaggle", "title": "Data Science Path (Free)", "url": "https://www.kaggle.com/learn", "free": True, "duration": "20+ hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.kaggle.com/learn"},
        {"platform": "Coursera", "title": "IBM Data Science Professional Certificate", "url": "https://www.coursera.org/professional-certificates/ibm-data-science", "free": False, "duration": "5 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/ibm-data-science"},
        {"platform": "DataCamp", "title": "Data Scientist with Python Track", "url": "https://www.datacamp.com/tracks/data-scientist-with-python", "free": False, "duration": "88 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.datacamp.com/certificate/DS0019765"},
        {"platform": "edX", "title": "Harvard Data Science Professional Cert", "url": "https://www.edx.org/professional-certificate/harvardx-data-science", "free": False, "duration": "1 year", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.edx.org/professional-certificate/harvardx-data-science"},
    ],
    "SQL": [
        {"platform": "SQLZoo", "title": "Interactive SQL Tutorial", "url": "https://sqlzoo.net/", "free": True, "duration": "10 hrs", "level": "Beginner", "has_cert": False},
        {"platform": "Mode Analytics", "title": "SQL Tutorial for Data Analysis", "url": "https://mode.com/sql-tutorial/", "free": True, "duration": "5 hrs", "level": "Beginner", "has_cert": False},
        {"platform": "Kaggle", "title": "Intro to SQL + Advanced SQL", "url": "https://www.kaggle.com/learn/intro-to-sql", "free": True, "duration": "4 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.kaggle.com/learn/intro-to-sql"},
        {"platform": "freeCodeCamp", "title": "Relational Database Certification", "url": "https://www.freecodecamp.org/learn/relational-database/", "free": True, "duration": "300 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/relational-database/"},
        {"platform": "Coursera", "title": "SQL for Data Science – UCDavis", "url": "https://www.coursera.org/learn/sql-for-data-science", "free": False, "duration": "4 weeks", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/learn/sql-for-data-science"},
    ],
    "React": [
        {"platform": "React Docs", "title": "Official React Tutorial (Beta)", "url": "https://react.dev/learn", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "Front End Development Libraries", "url": "https://www.freecodecamp.org/learn/front-end-development-libraries/", "free": True, "duration": "300 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/front-end-development-libraries/"},
        {"platform": "Scrimba", "title": "The React Bootcamp", "url": "https://scrimba.com/learn/react", "free": False, "duration": "12 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://scrimba.com/learn/react"},
        {"platform": "YouTube", "title": "React Course – Dave Gray", "url": "https://www.youtube.com/watch?v=RVFAyFWO4go", "free": True, "duration": "9 hrs", "level": "Beginner", "has_cert": False},
    ],
    "TypeScript": [
        {"platform": "TypeScript", "title": "Official TypeScript Handbook", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
        {"platform": "Udemy", "title": "Understanding TypeScript – Maximilian", "url": "https://www.udemy.com/course/understanding-typescript/", "free": False, "duration": "22 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.udemy.com/course/understanding-typescript/"},
        {"platform": "freeCodeCamp", "title": "TypeScript Tutorial – Full Course", "url": "https://www.youtube.com/watch?v=30LWjhZzg50", "free": True, "duration": "3 hrs", "level": "Beginner", "has_cert": False},
    ],
    "AWS": [
        {"platform": "AWS", "title": "AWS Skill Builder (Free Tier)", "url": "https://explore.skillbuilder.aws/", "free": True, "duration": "Self-paced", "level": "All levels", "has_cert": True, "cert_url": "https://aws.amazon.com/certification/"},
        {"platform": "AWS Certification", "title": "AWS Cloud Practitioner (CLF-C02)", "url": "https://aws.amazon.com/certification/certified-cloud-practitioner/", "free": False, "duration": "6 weeks prep", "level": "Beginner", "has_cert": True, "cert_url": "https://aws.amazon.com/certification/certified-cloud-practitioner/"},
        {"platform": "AWS Certification", "title": "AWS Solutions Architect Associate", "url": "https://aws.amazon.com/certification/certified-solutions-architect-associate/", "free": False, "duration": "3 months prep", "level": "Intermediate", "has_cert": True, "cert_url": "https://aws.amazon.com/certification/certified-solutions-architect-associate/"},
        {"platform": "freeCodeCamp", "title": "AWS Certified Cloud Practitioner – Full Course", "url": "https://www.youtube.com/watch?v=NhDYbskXRgc", "free": True, "duration": "14 hrs", "level": "Beginner", "has_cert": False},
    ],
    "Azure": [
        {"platform": "Microsoft Learn", "title": "Azure Fundamentals (AZ-900)", "url": "https://learn.microsoft.com/en-us/certifications/azure-fundamentals/", "free": True, "duration": "8 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://learn.microsoft.com/en-us/certifications/azure-fundamentals/"},
        {"platform": "Microsoft Learn", "title": "Azure Developer Associate (AZ-204)", "url": "https://learn.microsoft.com/en-us/certifications/azure-developer/", "free": True, "duration": "40 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://learn.microsoft.com/en-us/certifications/azure-developer/"},
        {"platform": "Microsoft Learn", "title": "Azure AI Fundamentals (AI-900)", "url": "https://learn.microsoft.com/en-us/certifications/azure-ai-fundamentals/", "free": True, "duration": "6 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://learn.microsoft.com/en-us/certifications/azure-ai-fundamentals/"},
    ],
    "GCP": [
        {"platform": "Google Cloud", "title": "Google Cloud Skills Boost", "url": "https://www.cloudskillsboost.google/", "free": True, "duration": "Self-paced", "level": "All levels", "has_cert": True, "cert_url": "https://cloud.google.com/certification"},
        {"platform": "Google Cloud", "title": "Associate Cloud Engineer Cert", "url": "https://cloud.google.com/certification/cloud-engineer", "free": False, "duration": "3 months prep", "level": "Intermediate", "has_cert": True, "cert_url": "https://cloud.google.com/certification/cloud-engineer"},
        {"platform": "Coursera", "title": "Google Cloud Professional Data Engineer", "url": "https://www.coursera.org/professional-certificates/gcp-data-engineering", "free": False, "duration": "6 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/gcp-data-engineering"},
    ],
    "Docker": [
        {"platform": "Docker", "title": "Docker Getting Started (Official)", "url": "https://docs.docker.com/get-started/", "free": True, "duration": "3 hrs", "level": "Beginner", "has_cert": False},
        {"platform": "Play With Docker", "title": "Interactive Docker Playground", "url": "https://labs.play-with-docker.com/", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "Docker Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=fqMOX6JJhGo", "free": True, "duration": "3 hrs", "level": "Beginner", "has_cert": False},
        {"platform": "Udemy", "title": "Docker & Kubernetes: The Practical Guide", "url": "https://www.udemy.com/course/docker-kubernetes-the-practical-guide/", "free": False, "duration": "24 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.udemy.com/course/docker-kubernetes-the-practical-guide/"},
    ],
    "Kubernetes": [
        {"platform": "Kubernetes.io", "title": "Kubernetes Interactive Tutorials", "url": "https://kubernetes.io/docs/tutorials/", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
        {"platform": "KodeKloud", "title": "CKA – Certified Kubernetes Administrator", "url": "https://kodekloud.com/courses/certified-kubernetes-administrator-cka/", "free": False, "duration": "6 weeks", "level": "Advanced", "has_cert": True, "cert_url": "https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/"},
        {"platform": "Linux Foundation", "title": "CKA Official Certification", "url": "https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/", "free": False, "duration": "3 months prep", "level": "Advanced", "has_cert": True, "cert_url": "https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/"},
    ],
    "Generative AI": [
        {"platform": "Google", "title": "Generative AI Learning Path", "url": "https://www.cloudskillsboost.google/journeys/118", "free": True, "duration": "3 weeks", "level": "Beginner", "has_cert": True, "cert_url": "https://www.cloudskillsboost.google/journeys/118"},
        {"platform": "DeepLearning.AI", "title": "Generative AI with LLMs", "url": "https://www.coursera.org/learn/generative-ai-with-llms", "free": False, "duration": "3 weeks", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.coursera.org/learn/generative-ai-with-llms"},
        {"platform": "Hugging Face", "title": "LLM Course (Free)", "url": "https://huggingface.co/learn/llm-course/chapter1/1", "free": True, "duration": "Self-paced", "level": "Advanced", "has_cert": False},
        {"platform": "Microsoft Learn", "title": "Generative AI Fundamentals", "url": "https://learn.microsoft.com/en-us/training/paths/introduction-generative-ai/", "free": True, "duration": "5 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://learn.microsoft.com/en-us/certifications/azure-ai-fundamentals/"},
        {"platform": "Prompt Engineering Guide", "title": "Prompt Engineering Guide (Free)", "url": "https://www.promptingguide.ai/", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
    ],
    "MLOps": [
        {"platform": "Coursera", "title": "MLOps Specialization – DeepLearning.AI", "url": "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops", "free": False, "duration": "4 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops"},
        {"platform": "MLflow", "title": "MLflow Documentation & Tutorials", "url": "https://mlflow.org/docs/latest/tutorials-and-examples/index.html", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
        {"platform": "Weights & Biases", "title": "MLOps Course (Free)", "url": "https://www.wandb.courses/courses/effective-mlops-model-development", "free": True, "duration": "6 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.wandb.courses/"},
    ],
    "Hugging Face": [
        {"platform": "Hugging Face", "title": "NLP Course (Free Cert)", "url": "https://huggingface.co/learn/nlp-course/", "free": True, "duration": "4 weeks", "level": "Intermediate", "has_cert": True, "cert_url": "https://huggingface.co/learn/nlp-course"},
        {"platform": "Hugging Face", "title": "Deep RL Course (Free)", "url": "https://huggingface.co/learn/deep-rl-course/unit0/introduction", "free": True, "duration": "5 weeks", "level": "Advanced", "has_cert": True, "cert_url": "https://huggingface.co/learn/deep-rl-course"},
    ],
    "Data Engineering": [
        {"platform": "DataTalks.Club", "title": "Data Engineering Zoomcamp (Free)", "url": "https://github.com/DataTalksClub/data-engineering-zoomcamp", "free": True, "duration": "9 weeks", "level": "Intermediate", "has_cert": True, "cert_url": "https://github.com/DataTalksClub/data-engineering-zoomcamp"},
        {"platform": "Coursera", "title": "IBM Data Engineering Professional Cert", "url": "https://www.coursera.org/professional-certificates/ibm-data-engineer", "free": False, "duration": "8 months", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/ibm-data-engineer"},
        {"platform": "DataCamp", "title": "Data Engineer Career Track", "url": "https://www.datacamp.com/tracks/data-engineer-with-python", "free": False, "duration": "57 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.datacamp.com/"},
    ],
    "Spark": [
        {"platform": "Databricks", "title": "Apache Spark Fundamentals (Free)", "url": "https://www.databricks.com/learn/training/learning-paths", "free": True, "duration": "8 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.databricks.com/learn/certification/apache-spark-developer-associate"},
        {"platform": "Coursera", "title": "Big Data with Spark – Berkeley", "url": "https://www.coursera.org/specializations/big-data", "free": False, "duration": "6 months", "level": "Advanced", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/big-data"},
    ],
    "Power BI": [
        {"platform": "Microsoft Learn", "title": "Power BI Learning Path (Free)", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi", "free": True, "duration": "12 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://learn.microsoft.com/en-us/certifications/power-bi-data-analyst-associate/"},
        {"platform": "YouTube", "title": "Power BI Full Course – Guy in a Cube", "url": "https://www.youtube.com/c/GuyInACube", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
    ],
    "Tableau": [
        {"platform": "Tableau", "title": "Tableau eLearning (Official)", "url": "https://www.tableau.com/learn/training/elearning", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": True, "cert_url": "https://www.tableau.com/learn/certification"},
        {"platform": "Coursera", "title": "Data Visualization with Tableau Specialization", "url": "https://www.coursera.org/specializations/data-visualization", "free": False, "duration": "5 months", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/data-visualization"},
    ],
    "Agile": [
        {"platform": "Atlassian", "title": "Agile Coach (Free)", "url": "https://www.atlassian.com/agile", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "Scrum.org", "title": "Professional Scrum Master (PSM I)", "url": "https://www.scrum.org/assessments/professional-scrum-master-i-certification", "free": False, "duration": "2 days prep", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.scrum.org/assessments/professional-scrum-master-i-certification"},
        {"platform": "PMI", "title": "PMI Agile Certified Practitioner (PMI-ACP)", "url": "https://www.pmi.org/certifications/agile-acp", "free": False, "duration": "21 hrs contact", "level": "Advanced", "has_cert": True, "cert_url": "https://www.pmi.org/certifications/agile-acp"},
    ],
    "Cybersecurity": [
        {"platform": "Google", "title": "Google Cybersecurity Certificate", "url": "https://www.coursera.org/professional-certificates/google-cybersecurity", "free": False, "duration": "6 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/google-cybersecurity"},
        {"platform": "CompTIA", "title": "CompTIA Security+ Certification", "url": "https://www.comptia.org/certifications/security", "free": False, "duration": "3 months prep", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.comptia.org/certifications/security"},
        {"platform": "TryHackMe", "title": "Free Cybersecurity Learning Paths", "url": "https://tryhackme.com/", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": True, "cert_url": "https://tryhackme.com/"},
    ],
    "JavaScript": [
        {"platform": "MDN Web Docs", "title": "JavaScript Guide (Official)", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "JavaScript Algorithms & Data Structures", "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/", "free": True, "duration": "300 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"},
        {"platform": "The Odin Project", "title": "Full Stack JavaScript Path (Free)", "url": "https://www.theodinproject.com/paths/full-stack-javascript", "free": True, "duration": "Self-paced", "level": "All levels", "has_cert": False},
        {"platform": "Coursera", "title": "Meta Front-End Developer Professional Cert", "url": "https://www.coursera.org/professional-certificates/meta-front-end-developer", "free": False, "duration": "7 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/meta-front-end-developer"},
    ],
    "Git": [
        {"platform": "GitHub Skills", "title": "GitHub Skills (Interactive, Free)", "url": "https://skills.github.com/", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "Atlassian", "title": "Git Tutorials & Workflows (Free)", "url": "https://www.atlassian.com/git/tutorials", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "Git & GitHub Crash Course", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk", "free": True, "duration": "1 hr", "level": "Beginner", "has_cert": False},
    ],
    "Linux": [
        {"platform": "Linux Foundation", "title": "Intro to Linux (Free – edX)", "url": "https://www.edx.org/learn/linux/the-linux-foundation-introduction-to-linux", "free": True, "duration": "14 weeks", "level": "Beginner", "has_cert": True, "cert_url": "https://training.linuxfoundation.org/certification/"},
        {"platform": "OverTheWire", "title": "Linux Wargames (Free Interactive)", "url": "https://overthewire.org/wargames/bandit/", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
    ],
    "Flutter": [
        {"platform": "Flutter.dev", "title": "Flutter Official Docs & Codelabs", "url": "https://docs.flutter.dev/get-started/codelab", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "Coursera", "title": "Google Flutter & Dart – Udemy", "url": "https://www.udemy.com/course/flutter-bootcamp-with-dart/", "free": False, "duration": "27 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.udemy.com/course/flutter-bootcamp-with-dart/"},
    ],
    "Blockchain": [
        {"platform": "Coursera", "title": "Blockchain Specialization – University at Buffalo", "url": "https://www.coursera.org/specializations/blockchain", "free": False, "duration": "4 months", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.coursera.org/specializations/blockchain"},
        {"platform": "CryptoZombies", "title": "Learn Solidity (Free, Interactive)", "url": "https://cryptozombies.io/", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": True, "cert_url": "https://cryptozombies.io/"},
    ],
    "CI/CD": [
        {"platform": "GitHub Actions", "title": "GitHub Actions Documentation (Free)", "url": "https://docs.github.com/en/actions", "free": True, "duration": "Self-paced", "level": "Intermediate", "has_cert": False},
        {"platform": "Linux Foundation", "title": "Jenkins Essentials", "url": "https://www.edx.org/learn/devops/the-linux-foundation-introduction-to-jenkins", "free": True, "duration": "14 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://training.linuxfoundation.org/certification/"},
    ],
    "Project Management": [
        {"platform": "PMI", "title": "PMP Certification", "url": "https://www.pmi.org/certifications/project-management-pmp", "free": False, "duration": "35 hrs + exam", "level": "Advanced", "has_cert": True, "cert_url": "https://www.pmi.org/certifications/project-management-pmp"},
        {"platform": "Coursera", "title": "Google Project Management Certificate", "url": "https://www.coursera.org/professional-certificates/google-project-management", "free": False, "duration": "6 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/google-project-management"},
    ],
    "HTML": [
        {"platform": "MDN Web Docs", "title": "HTML: HyperText Markup Language", "url": "https://developer.mozilla.org/en-US/docs/Web/HTML", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "freeCodeCamp", "title": "Responsive Web Design Certification", "url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/", "free": True, "duration": "300 hrs", "level": "Beginner", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/"},
    ],
    "CSS": [
        {"platform": "MDN Web Docs", "title": "CSS: Cascading Style Sheets", "url": "https://developer.mozilla.org/en-US/docs/Web/CSS", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
        {"platform": "web.dev", "title": "Learn CSS (Google)", "url": "https://web.dev/learn/css", "free": True, "duration": "Self-paced", "level": "Beginner", "has_cert": False},
    ],
    "Frontend": [
        {"platform": "roadmap.sh", "title": "Frontend Developer Roadmap", "url": "https://roadmap.sh/frontend", "free": True, "duration": "Self-paced", "level": "All levels", "has_cert": False},
        {"platform": "Meta / Coursera", "title": "Meta Front-End Developer Certificate", "url": "https://www.coursera.org/professional-certificates/meta-front-end-developer", "free": False, "duration": "7 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/meta-front-end-developer"},
    ],
    "Backend": [
        {"platform": "roadmap.sh", "title": "Backend Developer Roadmap", "url": "https://roadmap.sh/backend", "free": True, "duration": "Self-paced", "level": "All levels", "has_cert": False},
        {"platform": "Meta / Coursera", "title": "Meta Back-End Developer Certificate", "url": "https://www.coursera.org/professional-certificates/meta-back-end-developer", "free": False, "duration": "8 months", "level": "Beginner", "has_cert": True, "cert_url": "https://www.coursera.org/professional-certificates/meta-back-end-developer"},
    ],
    "Database": [
        {"platform": "freeCodeCamp", "title": "Relational Database Certification", "url": "https://www.freecodecamp.org/learn/relational-database/", "free": True, "duration": "300 hrs", "level": "Intermediate", "has_cert": True, "cert_url": "https://www.freecodecamp.org/learn/relational-database/"},
        {"platform": "Mode Analytics", "title": "SQL & Database Tutorial", "url": "https://mode.com/sql-tutorial/", "free": True, "duration": "5 hrs", "level": "Beginner", "has_cert": False},
    ],
}

# Default fallback for skills not in the map
def _default_resources(skill: str) -> List[Dict]:
    query = skill.replace(" ", "+")
    return [
        {"platform": "Coursera", "title": f"Search: {skill} on Coursera", "url": f"https://www.coursera.org/search?query={query}", "free": False, "duration": "Varies", "level": "Varies", "has_cert": True, "cert_url": f"https://www.coursera.org/search?query={query}+certificate"},
        {"platform": "YouTube", "title": f"Search: {skill} Tutorial on YouTube", "url": f"https://www.youtube.com/results?search_query={query}+tutorial", "free": True, "duration": "Varies", "level": "Varies", "has_cert": False},
        {"platform": "Udemy", "title": f"Search: {skill} on Udemy", "url": f"https://www.udemy.com/courses/search/?q={query}", "free": False, "duration": "Varies", "level": "Varies", "has_cert": True, "cert_url": f"https://www.udemy.com/courses/search/?q={query}"},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 3. TEXT EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────
def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(para.text for para in doc.paragraphs if para.text.strip())


# ─────────────────────────────────────────────────────────────────────────────
# 4. SKILL EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────
def extract_skills(text: str) -> Set[str]:
    text_lower = text.lower()
    found: Set[str] = set()

    for skill_name, aliases in SKILLS_DB.items():
        for alias in aliases:
            try:
                # Support raw regex aliases (marked with special chars) and plain strings
                if any(c in alias for c in [r'\b', r'\\', r'+']):
                    pattern = alias
                else:
                    pattern = (r"(?<![a-zA-Z0-9\-\.])" +
                               re.escape(alias) +
                               r"(?![a-zA-Z0-9\-\.])")
                if re.search(pattern, text_lower):
                    found.add(skill_name)
                    break
            except re.error:
                if alias in text_lower:
                    found.add(skill_name)
                    break
    return found


def extract_role_skills(job_title: str, jd_text: str) -> Set[str]:
    """Infer standard required skills when a known role is specified in job_title or short jd_text."""
    combined_lower = f"{job_title} {jd_text}".lower()
    inferred: Set[str] = set()
    for pattern, skills in ROLE_SKILLS_MAP:
        if re.search(pattern, combined_lower):
            inferred.update(skills)
    return inferred


# ─────────────────────────────────────────────────────────────────────────────
# 5. SCORING
# ─────────────────────────────────────────────────────────────────────────────
def calculate_match(resume_skills: set[str], jd_skills: set[str]):
    if not jd_skills:
        return 0.0, set(), set()
    matched = set()
    for req in jd_skills:
        if req in resume_skills:
            matched.add(req)
        elif req in CATEGORY_EQUIVALENTS and (resume_skills & CATEGORY_EQUIVALENTS[req]):
            matched.add(req)
    missing = jd_skills - matched
    score = round(float(len(matched)) / len(jd_skills) * 100.0, 1)
    return score, matched, missing


# ─────────────────────────────────────────────────────────────────────────────
# 6. RICH RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────────────────────
HIGH_PRIORITY_SKILLS = {
    "Python", "Machine Learning", "SQL", "Data Science", "Deep Learning",
    "HTML", "CSS", "JavaScript", "Frontend", "Backend", "Database", "React", "Node.js",
}


def get_recommendations(missing_skills: Set[str]) -> List[Dict]:
    recs = []
    for skill in sorted(missing_skills):
        resources = RICH_COURSE_MAP.get(skill, _default_resources(skill))
        recs.append({
            "skill": skill,
            "resources": resources,
            "priority": "high" if skill in HIGH_PRIORITY_SKILLS else "medium",
        })
    return recs


# ─────────────────────────────────────────────────────────────────────────────
# 7. SMART ADDITIONAL SUGGESTIONS based on resume skills
# ─────────────────────────────────────────────────────────────────────────────
COMPLEMENTARY_SKILLS: Dict[str, List[str]] = {
    "Python":          ["Machine Learning", "Data Science", "FastAPI", "Django", "NLP"],
    "Machine Learning":["Deep Learning", "MLOps", "Data Engineering", "NLP", "Feature Engineering"],
    "Deep Learning":   ["NLP", "Computer Vision", "Hugging Face", "Generative AI"],
    "React":           ["TypeScript", "Next.js", "Node.js", "Redux", "Tailwind CSS"],
    "JavaScript":      ["TypeScript", "React", "Node.js", "Next.js"],
    "Node.js":         ["Express.js", "MongoDB", "Docker", "REST API"],
    "Data Science":    ["SQL", "Python", "Machine Learning", "Power BI", "Tableau"],
    "SQL":             ["Data Engineering", "PostgreSQL", "MongoDB", "Data Science"],
    "AWS":             ["Docker", "Kubernetes", "Terraform", "CI/CD"],
    "Docker":          ["Kubernetes", "CI/CD", "AWS", "Terraform"],
    "Java":            ["Spring Boot", "Kubernetes", "Microservices", "Docker"],
    "NLP":             ["Hugging Face", "Generative AI", "LangChain", "Prompt Engineering"],
    "Generative AI":   ["LangChain", "Prompt Engineering", "RAG", "Hugging Face"],
    "Data Engineering":["Spark", "Kafka", "Airflow", "dbt", "SQL"],
    "Django":          ["REST API", "PostgreSQL", "Docker", "Redis"],
    "FastAPI":         ["Docker", "PostgreSQL", "Redis", "Kubernetes"],
}

def get_additional_suggestions(resume_skills: Set[str], missing_skills: Set[str]) -> List[Dict]:
    """Based on what the candidate already knows, suggest complementary skills they don't yet have."""
    suggested = {}
    for skill in resume_skills:
        for complementary in COMPLEMENTARY_SKILLS.get(skill, []):
            if complementary not in resume_skills and complementary not in missing_skills:
                if complementary not in suggested:
                    suggested[complementary] = []
                suggested[complementary].append(skill)

    result = []
    for skill, because_of in suggested.items():
        resources = RICH_COURSE_MAP.get(skill, _default_resources(skill))
        result.append({
            "skill": skill,
            "because_of": because_of,
            "resources": resources[:2],  # Top 2 resources for suggestions
        })
    return result[:10]  # Top 10 suggestions


# ─────────────────────────────────────────────────────────────────────────────
# 8. MAIN ORCHESTRATOR
# ─────────────────────────────────────────────────────────────────────────────
def analyze(resume_bytes: bytes, filename: str, jd_text: str, job_title: str = "") -> dict:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext == "pdf":
        resume_text = extract_text_from_pdf(resume_bytes)
    elif ext in ("docx", "doc"):
        resume_text = extract_text_from_docx(resume_bytes)
    else:
        resume_text = resume_bytes.decode("utf-8", errors="ignore")

    resume_skills = extract_skills(resume_text)
    jd_input = f"{job_title}\n{jd_text}" if job_title and job_title.strip() else jd_text
    jd_skills = extract_skills(jd_input)

    # If the user entered a role (or a brief JD with few explicit tech keywords),
    # enrich jd_skills with standard required skills for that role.
    if len(jd_skills) < 4 or len(jd_text.split()) < 25:
        jd_skills |= extract_role_skills(job_title, jd_text)

    score, matched, missing = calculate_match(resume_skills, jd_skills)
    recommendations = get_recommendations(missing)
    additional_suggestions = get_additional_suggestions(resume_skills, missing)

    return {
        "match_score": score,
        "resume_skills": sorted(resume_skills),
        "jd_skills": sorted(jd_skills),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "recommendations": recommendations,
        "additional_suggestions": additional_suggestions,
        "job_title": job_title,
        "resume_filename": filename,
    }
