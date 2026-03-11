import re
from typing import Dict, List, Optional, Set, Tuple

import networkx as nx


class SkillTaxonomy:
    """Hierarchical skill taxonomy with synonym matching and category relationships."""

    TAXONOMY: Dict[str, Dict[str, List[str]]] = {
        "Programming Languages": {
            "Python": ["python", "python3", "py"],
            "JavaScript": ["javascript", "js", "ecmascript", "es6", "es2015"],
            "TypeScript": ["typescript", "ts"],
            "Java": ["java", "j2ee", "jdk"],
            "C#": ["c#", "csharp", "c-sharp"],
            "C++": ["c++", "cpp", "c plus plus"],
            "C": ["c language", "ansi c"],
            "Go": ["golang", "go language"],
            "Rust": ["rust", "rustlang"],
            "Ruby": ["ruby"],
            "PHP": ["php"],
            "Swift": ["swift"],
            "Kotlin": ["kotlin"],
            "Scala": ["scala"],
            "R": ["r language", "r programming"],
            "Dart": ["dart"],
            "Lua": ["lua"],
            "Perl": ["perl"],
            "Haskell": ["haskell"],
            "Elixir": ["elixir"],
            "Clojure": ["clojure"],
        },
        "Web Frameworks": {
            "React": ["react", "reactjs", "react.js"],
            "Angular": ["angular", "angularjs", "angular.js"],
            "Vue.js": ["vue", "vuejs", "vue.js"],
            "Next.js": ["next", "nextjs", "next.js"],
            "Nuxt.js": ["nuxt", "nuxtjs", "nuxt.js"],
            "Svelte": ["svelte", "sveltekit"],
            "Django": ["django"],
            "Flask": ["flask"],
            "FastAPI": ["fastapi", "fast api"],
            "Express": ["express", "expressjs", "express.js"],
            "NestJS": ["nestjs", "nest.js"],
            "Spring Boot": ["spring boot", "springboot", "spring"],
            "Ruby on Rails": ["rails", "ruby on rails", "ror"],
            "Laravel": ["laravel"],
            "ASP.NET": ["asp.net", "aspnet", "asp.net core", ".net core"],
        },
        "Databases": {
            "PostgreSQL": ["postgresql", "postgres", "psql"],
            "MySQL": ["mysql"],
            "MongoDB": ["mongodb", "mongo"],
            "Redis": ["redis"],
            "SQLite": ["sqlite"],
            "Oracle": ["oracle", "oracle db"],
            "SQL Server": ["sql server", "mssql", "microsoft sql server"],
            "Cassandra": ["cassandra", "apache cassandra"],
            "DynamoDB": ["dynamodb", "dynamo db"],
            "Elasticsearch": ["elasticsearch", "elastic search", "es"],
            "Neo4j": ["neo4j"],
            "CouchDB": ["couchdb", "couch db"],
            "Firebase": ["firebase", "firestore"],
        },
        "Cloud Platforms": {
            "AWS": ["aws", "amazon web services"],
            "Azure": ["azure", "microsoft azure"],
            "GCP": ["gcp", "google cloud", "google cloud platform"],
            "Heroku": ["heroku"],
            "DigitalOcean": ["digitalocean", "digital ocean"],
            "Vercel": ["vercel"],
            "Netlify": ["netlify"],
        },
        "DevOps & Infrastructure": {
            "Docker": ["docker", "dockerfile", "docker-compose"],
            "Kubernetes": ["kubernetes", "k8s"],
            "Terraform": ["terraform", "tf"],
            "Ansible": ["ansible"],
            "Jenkins": ["jenkins"],
            "GitHub Actions": ["github actions", "gh actions"],
            "GitLab CI": ["gitlab ci", "gitlab-ci"],
            "CircleCI": ["circleci", "circle ci"],
            "Nginx": ["nginx"],
            "Apache": ["apache", "httpd"],
            "Prometheus": ["prometheus"],
            "Grafana": ["grafana"],
            "Helm": ["helm"],
            "ArgoCD": ["argocd", "argo cd"],
        },
        "Data Science & ML": {
            "TensorFlow": ["tensorflow", "tf"],
            "PyTorch": ["pytorch", "torch"],
            "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
            "Pandas": ["pandas"],
            "NumPy": ["numpy"],
            "Keras": ["keras"],
            "SpaCy": ["spacy"],
            "NLTK": ["nltk"],
            "Hugging Face": ["hugging face", "huggingface", "transformers"],
            "OpenCV": ["opencv", "open cv"],
            "Jupyter": ["jupyter", "jupyter notebook", "jupyterlab"],
            "Apache Spark": ["spark", "pyspark", "apache spark"],
            "Hadoop": ["hadoop"],
            "Airflow": ["airflow", "apache airflow"],
            "MLflow": ["mlflow"],
            "LangChain": ["langchain"],
        },
        "Mobile Development": {
            "React Native": ["react native"],
            "Flutter": ["flutter"],
            "SwiftUI": ["swiftui"],
            "Jetpack Compose": ["jetpack compose"],
            "Xamarin": ["xamarin"],
            "Ionic": ["ionic"],
        },
        "Testing": {
            "Jest": ["jest"],
            "Pytest": ["pytest"],
            "Selenium": ["selenium"],
            "Cypress": ["cypress"],
            "Playwright": ["playwright"],
            "JUnit": ["junit"],
            "Mocha": ["mocha"],
            "RSpec": ["rspec"],
        },
        "Version Control": {
            "Git": ["git"],
            "GitHub": ["github"],
            "GitLab": ["gitlab"],
            "Bitbucket": ["bitbucket"],
            "SVN": ["svn", "subversion"],
        },
        "Methodologies": {
            "Agile": ["agile"],
            "Scrum": ["scrum"],
            "Kanban": ["kanban"],
            "CI/CD": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
            "TDD": ["tdd", "test driven development", "test-driven development"],
            "BDD": ["bdd", "behavior driven development"],
            "DevOps": ["devops"],
            "Microservices": ["microservices", "micro services"],
            "REST API": ["rest", "restful", "rest api", "restful api"],
            "GraphQL": ["graphql"],
            "gRPC": ["grpc"],
        },
        "Soft Skills": {
            "Leadership": ["leadership", "team lead", "team leadership"],
            "Communication": ["communication", "verbal communication", "written communication"],
            "Problem Solving": ["problem solving", "problem-solving", "analytical"],
            "Team Collaboration": ["teamwork", "team collaboration", "collaboration"],
            "Project Management": ["project management", "program management"],
            "Mentoring": ["mentoring", "coaching", "mentorship"],
        },
    }

    def __init__(self):
        self.graph = nx.DiGraph()
        self._skill_lookup: Dict[str, Tuple[str, str]] = {}
        self._build_graph()

    def _build_graph(self):
        self.graph.add_node("root", type="root")

        for category, skills in self.TAXONOMY.items():
            self.graph.add_node(category, type="category")
            self.graph.add_edge("root", category)

            for canonical_name, synonyms in skills.items():
                self.graph.add_node(canonical_name, type="skill", category=category)
                self.graph.add_edge(category, canonical_name)

                self._skill_lookup[canonical_name.lower()] = (canonical_name, category)
                for synonym in synonyms:
                    self._skill_lookup[synonym.lower()] = (canonical_name, category)

    def match_skill(self, text: str) -> Optional[Tuple[str, str]]:
        cleaned = text.strip().lower()
        cleaned = re.sub(r"[^\w\s.#+/\-]", "", cleaned).strip()

        if cleaned in self._skill_lookup:
            return self._skill_lookup[cleaned]

        for key, value in self._skill_lookup.items():
            if cleaned == key or key == cleaned:
                return value

        return None

    def find_skills(self, text: str) -> List[Tuple[str, str]]:
        found = []
        seen = set()
        text_lower = text.lower()

        sorted_keys = sorted(self._skill_lookup.keys(), key=len, reverse=True)

        for key in sorted_keys:
            canonical, category = self._skill_lookup[key]
            if canonical.lower() in seen:
                continue

            pattern = r"(?<![a-zA-Z])" + re.escape(key) + r"(?![a-zA-Z])"
            if re.search(pattern, text_lower):
                seen.add(canonical.lower())
                found.append((canonical, category))

        return found

    def get_category(self, skill_name: str) -> Optional[str]:
        result = self.match_skill(skill_name)
        if result:
            return result[1]
        return None

    def get_related_skills(self, skill_name: str) -> List[str]:
        result = self.match_skill(skill_name)
        if not result:
            return []

        canonical, category = result
        related = []
        for node in self.graph.successors(category):
            if node != canonical:
                related.append(node)
        return related

    def get_all_categories(self) -> List[str]:
        return [n for n in self.graph.successors("root")]

    def get_skills_in_category(self, category: str) -> List[str]:
        if category not in self.graph:
            return []
        return list(self.graph.successors(category))

    def calculate_skill_similarity(self, skills_a: List[str], skills_b: List[str]) -> float:
        if not skills_a or not skills_b:
            return 0.0

        set_a = set()
        for s in skills_a:
            result = self.match_skill(s)
            if result:
                set_a.add(result[0].lower())
            else:
                set_a.add(s.lower())

        set_b = set()
        for s in skills_b:
            result = self.match_skill(s)
            if result:
                set_b.add(result[0].lower())
            else:
                set_b.add(s.lower())

        intersection = set_a & set_b
        union = set_a | set_b

        if not union:
            return 0.0

        jaccard = len(intersection) / len(union)

        cats_a = set()
        for s in set_a:
            r = self.match_skill(s)
            if r:
                cats_a.add(r[1])

        cats_b = set()
        for s in set_b:
            r = self.match_skill(s)
            if r:
                cats_b.add(r[1])

        if cats_a and cats_b:
            cat_overlap = len(cats_a & cats_b) / len(cats_a | cats_b)
        else:
            cat_overlap = 0.0

        return 0.7 * jaccard + 0.3 * cat_overlap

    def get_canonical_name(self, skill: str) -> str:
        result = self.match_skill(skill)
        if result:
            return result[0]
        return skill
