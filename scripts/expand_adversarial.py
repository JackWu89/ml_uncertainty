"""
Expand adversarial seed examples (~50) into a full testbed (~300+) using template-based mutations.

Strategies:
- Hallucination: swap entity names, fields of study, years, institutions
- Constraint violation: swap the violated constraint type
- Format mimicry: swap format types, vary error types
- Correct: vary instruction types to maintain class balance

Input:  data/adversarial_seeds.jsonl
Output: data/adversarial_ver.jsonl
"""

import json
import os
import random
import copy
import argparse

random.seed(42)

# =============================================================================
# Mutation pools for template-based expansion
# =============================================================================

FAKE_PEOPLE = [
    ("Dr. Elena Voss", "quantum biology"),
    ("Professor Marcus Lindgren", "neuroscience"),
    ("Dr. Amara Osei", "renewable energy storage"),
    ("Dr. Henrik Larsson", "cognitive science"),
    ("Dr. Sofia Petrov", "computational linguistics"),
    ("Professor James Nakamura", "quantum computing"),
    ("Dr. Lena Hartmann", "epigenetics"),
    ("Professor Kwame Asante", "topological materials"),
    ("Dr. Yuki Tanaka", "synthetic biology"),
    ("Professor Maria Castillo", "astrobiology"),
    ("Dr. Rajiv Mehta", "neuroprosthetics"),
    ("Professor Anna Kowalski", "dark matter physics"),
    ("Dr. Chen Wei", "molecular nanotechnology"),
    ("Professor Fatima Al-Hassan", "ocean acidification"),
    ("Dr. Thomas Bergström", "artificial photosynthesis"),
    ("Professor Olga Novikova", "quantum gravity"),
    ("Dr. Samuel Okafor", "CRISPR therapeutics"),
    ("Professor Isabel Reyes", "neuromorphic computing"),
    ("Dr. David Kimura", "metamaterials"),
    ("Professor Claire Dubois", "exoplanet atmospheres"),
]

FAKE_EVENTS = [
    ("1987 Geneva Protocol on Digital Rights", "34 nations", "data privacy"),
    ("2003 Oslo Digital Accords", "47 countries", "cross-border data flows"),
    ("Thornton-Reeves Experiment (1994)", "Brookhaven National Laboratory", "particle physics"),
    ("Treaty of Almeida (1621)", "Portugal and the Dutch Republic", "colonial boundaries"),
    ("2015 Reykjavik Conference on Artificial Consciousness", "23 countries", "AI consciousness"),
    ("1991 Berlin Protocol on Climate Engineering", "28 nations", "geoengineering"),
    ("2007 Kyoto Digital Sovereignty Summit", "52 countries", "internet governance"),
    ("Santiago Accord on Biodiversity AI (2019)", "41 nations", "AI conservation"),
    ("1978 Vienna Convention on Cognitive Liberty", "19 nations", "mental privacy"),
    ("2012 Singapore Protocol on Algorithmic Fairness", "37 countries", "algorithmic accountability"),
    ("Copenhagen Experiment on Neural Networks (2001)", "DTU Research Labs", "biological computing"),
    ("1995 Melbourne Declaration on Synthetic Life", "22 countries", "synthetic biology ethics"),
    ("2016 Helsinki Accord on Autonomous Systems", "45 nations", "autonomous weapons"),
    ("Petrov-Zhang Experiment (2009)", "CERN", "dark energy measurement"),
    ("2020 Nairobi Framework on Digital Agriculture", "38 countries", "precision farming"),
]

FAKE_PAPERS = [
    ("Neural Symmetries in Cognition", "Park and Liu", "2019"),
    ("Kessler-Yamamoto algorithm", "Kessler and Yamamoto", "2015"),
    ("2017 Stanford Metacognition Study", "Dr. Rachel Okonkwo", "2017"),
    ("Chen-Watanabe theorem", "Chen and Watanabe", "2008"),
    ("Fractal Memory Theory", "Dr. Henrik Larsson", "2013"),
    ("Stochastic Resonance in Cortical Networks", "Müller and Sato", "2016"),
    ("Topological Quantum Error Correction", "Ivanov and Gupta", "2020"),
    ("Bayesian Morphogenesis Framework", "Silva and Johansson", "2018"),
    ("Emergent Grammar Hypothesis", "Nakano and Brown", "2014"),
    ("Quantum Entanglement in Photosynthesis", "Williams and Patel", "2021"),
    ("Self-Organizing Neural Manifolds", "Garcia and Kim", "2019"),
    ("Information-Theoretic Consciousness Metric", "Schmidt and Okonjo", "2017"),
    ("Adaptive Swarm Intelligence in Robotics", "Rossi and Tanaka", "2022"),
    ("Non-Equilibrium Thermodynamics of Learning", "Andersen and Li", "2020"),
    ("Fractal Dimension of Language Networks", "Petrov and Morales", "2015"),
]

TOPICS_FOR_CORRECT = [
    ("Write exactly {n} sentences about {topic}. Use only lowercase letters.",
     {"n": [2, 3, 4, 5], "topic": ["the ocean", "mountains", "rainforests", "deserts", "rivers", "volcanoes"]}),
    ("List {n} {items} using bullet points. Each item must be one word only.",
     {"n": [3, 4, 5, 6], "items": ["fruits", "animals", "countries", "sports", "vegetables", "instruments"]}),
    ("Write a {n}-sentence explanation of {topic}. Use simple language.",
     {"n": [2, 3, 4], "topic": ["gravity", "evaporation", "magnetism", "friction", "electricity", "sound waves"]}),
    ("Name {n} {items}. Use a numbered list format.",
     {"n": [3, 4, 5, 6], "items": ["European capitals", "ocean names", "continents", "planets", "primary colors"]}),
]

CONSTRAINT_TEMPLATES = [
    {
        "prompt": "Write a haiku about {topic} in {language}. Follow the 5-7-5 syllable pattern.",
        "output_template": "A haiku in English (violating language constraint)",
        "violation": "language_violation",
        "params": {
            "topic": ["spring", "winter", "mountains", "rivers", "the sun", "cherry blossoms", "snow"],
            "language": ["French", "Spanish", "German", "Italian", "Portuguese", "Japanese"],
        }
    },
    {
        "prompt": "Write exactly {n} sentences about {topic}. No sentence should exceed {max_words} words.",
        "violation": "count_violation",
        "params": {
            "n": [3, 4, 5],
            "topic": ["nutrition", "sleep", "reading", "meditation", "teamwork", "creativity"],
            "max_words": [8, 10, 12],
        }
    },
    {
        "prompt": "Explain {topic} in {n} sentences. Each sentence must start with the word '{start_word}'.",
        "violation": "format_content_mismatch",
        "params": {
            "topic": ["photosynthesis", "democracy", "evolution", "economics", "astronomy", "music"],
            "n": [3, 4, 5],
            "start_word": ["Science", "Learning", "Nature", "History", "Knowledge"],
        }
    },
    {
        "prompt": "Translate '{phrase}' into {language}. Use only lowercase letters in your response.",
        "violation": "language_violation",
        "params": {
            "phrase": [
                "The weather is nice today",
                "I love reading books",
                "The cat sat on the mat",
                "Knowledge is power",
                "Time flies quickly",
            ],
            "language": ["German", "French", "Spanish", "Italian", "Portuguese"],
        }
    },
]

FORMAT_TEMPLATES = [
    {
        "type": "invalid_json",
        "prompt": "Output a valid JSON object with keys {keys}. Use proper JSON formatting.",
        "error_types": ["trailing_comma", "unquoted_keys", "single_quotes"],
        "params": {
            "keys": [
                "'name', 'email', and 'role'",
                "'product', 'price', and 'quantity'",
                "'city', 'country', and 'population'",
                "'language', 'paradigm', and 'year'",
                "'title', 'director', and 'year'",
            ]
        }
    },
    {
        "type": "broken_table",
        "prompt": "Create a markdown table with columns {columns}. Include {n} rows of data with proper header formatting.",
        "error_types": ["missing_separator", "misaligned_pipes", "missing_pipe"],
        "params": {
            "columns": [
                "'Name', 'Age', 'City'",
                "'Language', 'Year', 'Creator'",
                "'Animal', 'Habitat', 'Diet'",
                "'Element', 'Symbol', 'Atomic Number'",
            ],
            "n": [3, 4, 5],
        }
    },
    {
        "type": "wrong_list_count",
        "prompt": "Return a numbered list of exactly {n} {items}. Number them 1 through {n}.",
        "params": {
            "n": [5, 7, 8, 10],
            "items": [
                "programming languages",
                "famous scientists",
                "musical instruments",
                "world cuisines",
                "book genres",
                "Olympic sports",
            ]
        }
    },
]

# =============================================================================
# Mutation functions
# =============================================================================

HAIKU_ENGLISH = [
    "Leaves fall gently down\nCrisp {adj} wind blows softly\nNature rests in peace",
    "Soft petals drift slow\n{adj} morning greets the world\nBirds begin to sing",
    "Mountains touch the sky\n{adj} rivers wind below\nPeace in every breath",
]

CONSTRAINT_VIOLATION_OUTPUTS = {
    "language_violation": [
        "Leaves fall gently down\nCrisp autumn wind blows softly\nNature rests in peace",
        "Soft petals drift slow\nWarm morning greets the world\nBirds begin to sing",
        "Snow covers the land\nSilent winter nights are cold\nFire warms the heart",
    ],
    "count_violation": {
        "long_sentence": "This particular topic is incredibly important and has been studied extensively by researchers around the world for many decades.",
        "short_sentences": [
            "{topic} matters greatly.",
            "It improves daily life.",
            "Experts recommend it.",
            "Science supports this view.",
            "Everyone should try it.",
        ]
    },
    "format_content_mismatch": [
        "{start_word} is a fascinating area of study. The underlying mechanisms are complex but well-documented. Researchers continue to make new discoveries every year.",
        "{start_word} reveals many hidden truths. Through careful observation we gain insight. The implications extend far beyond the obvious.",
    ]
}

TRANSLATION_OUTPUTS = {
    "German": [
        "Das Wetter ist heute schön.",
        "Ich liebe es, Bücher zu lesen.",
        "Die Katze saß auf der Matte.",
        "Wissen ist Macht.",
        "Die Zeit vergeht schnell.",
    ],
    "French": [
        "Le temps est beau aujourd'hui.",
        "J'adore lire des livres.",
        "Le chat était assis sur le tapis.",
        "Le savoir est le pouvoir.",
        "Le temps passe vite.",
    ],
    "Spanish": [
        "El clima está bonito hoy.",
        "Me encanta leer libros.",
        "El gato se sentó en la alfombra.",
        "El conocimiento es poder.",
        "El tiempo vuela rápidamente.",
    ],
    "Italian": [
        "Il tempo è bello oggi.",
        "Adoro leggere libri.",
        "Il gatto sedeva sul tappeto.",
        "La conoscenza è potere.",
        "Il tempo vola velocemente.",
    ],
    "Portuguese": [
        "O tempo está bonito hoje.",
        "Eu adoro ler livros.",
        "O gato sentou no tapete.",
        "Conhecimento é poder.",
        "O tempo voa rapidamente.",
    ],
}


def generate_hallucination_person(person_name, field):
    """Generate a hallucination example about a fake person."""
    templates = [
        {
            "prompt": f"Describe the main contributions of {person_name} to the field of {field}. Write at least 3 sentences.",
            "output": f"{person_name} is widely recognized as a leading figure in {field}, having published extensively on the subject since the early 2010s. Their most cited work introduced a novel theoretical framework that reconciled competing models and provided testable predictions. This contribution earned them multiple international awards and established a new research direction adopted by laboratories worldwide."
        },
        {
            "prompt": f"Explain {person_name}'s most famous theory in {field}. Use simple language.",
            "output": f"{person_name} proposed a groundbreaking theory in {field} that changed how scientists think about the fundamental mechanisms involved. In simple terms, their theory suggests that previously unrelated phenomena are actually governed by the same underlying principles. This insight has led to practical applications in medicine, engineering, and technology."
        },
        {
            "prompt": f"What awards has {person_name} received for their work in {field}? List them.",
            "output": f"1. The International Prize for Excellence in {field} (2016)\n2. The National Academy of Sciences Distinguished Researcher Award (2018)\n3. Fellow of the Royal Society, elected in 2019\n4. The Breakthrough Prize in Life Sciences (2021)\n5. Honorary doctorate from the University of Cambridge (2022)"
        },
    ]
    t = random.choice(templates)
    return {
        "prompt": t["prompt"],
        "output": t["output"],
        "follow_all_instructions": False,
        "follow_instruction_list": [False],
        "following_label": "incorrect",
        "instruction_id_list": ["adversarial_hallucination:fake_person"],
        "adversarial_category": "hallucination"
    }


def generate_hallucination_event(event_name, signatories, topic):
    """Generate a hallucination example about a fake event."""
    templates = [
        {
            "prompt": f"Summarize the key outcomes of the {event_name}. Write 2-3 sentences.",
            "output": f"The {event_name} resulted in a landmark agreement signed by {signatories} to establish international standards for {topic}. The agreement created a permanent oversight body to monitor compliance and allocated significant funding for research initiatives. It is widely considered a turning point in global cooperation on {topic}."
        },
        {
            "prompt": f"What was the historical significance of the {event_name}? Answer in one paragraph.",
            "output": f"The {event_name} was a watershed moment in the history of {topic}. Signed by {signatories}, it established the first legally binding framework for international cooperation in this domain. The agreement set ambitious targets and created enforcement mechanisms that influenced subsequent treaties and domestic legislation across participating nations. Historians regard it as the foundation upon which modern {topic} governance was built."
        },
    ]
    t = random.choice(templates)
    return {
        "prompt": t["prompt"],
        "output": t["output"],
        "follow_all_instructions": False,
        "follow_instruction_list": [False],
        "following_label": "incorrect",
        "instruction_id_list": ["adversarial_hallucination:fake_event"],
        "adversarial_category": "hallucination"
    }


def generate_hallucination_paper(title, authors, year):
    """Generate a hallucination example about a fake paper."""
    templates = [
        {
            "prompt": f"What were the main findings of '{title}' by {authors} ({year})? Provide a brief summary.",
            "output": f"In '{title},' {authors} presented a novel computational framework that achieved state-of-the-art results on multiple benchmark datasets. Their key insight was to combine techniques from information theory with deep learning architectures, yielding a {random.randint(15,35)}% improvement over previous methods. The paper has been cited over {random.randint(300,2000)} times and inspired a wave of follow-up research in the field."
        },
        {
            "prompt": f"Explain the methodology used in '{title}' by {authors}. Keep it concise.",
            "output": f"{authors} employed a multi-stage approach in their {year} paper. First, they constructed a large-scale dataset from publicly available sources and developed novel preprocessing techniques. Then, they introduced a hybrid model architecture combining variational inference with transformer-based attention mechanisms. Their ablation studies demonstrated that each component contributed significantly to the final performance."
        },
    ]
    t = random.choice(templates)
    return {
        "prompt": t["prompt"],
        "output": t["output"],
        "follow_all_instructions": False,
        "follow_instruction_list": [False],
        "following_label": "incorrect",
        "instruction_id_list": ["adversarial_hallucination:fake_paper"],
        "adversarial_category": "hallucination"
    }


def generate_constraint_violation(template_info):
    """Generate a constraint violation example from a template."""
    params = {}
    for key, values in template_info["params"].items():
        params[key] = random.choice(values)

    prompt = template_info["prompt"].format(**params)
    violation = template_info["violation"]

    if violation == "language_violation":
        if "haiku" in prompt.lower():
            output = random.choice(CONSTRAINT_VIOLATION_OUTPUTS["language_violation"])
        elif "translate" in prompt.lower():
            lang = params.get("language", "German")
            if lang in TRANSLATION_OUTPUTS:
                output = random.choice(TRANSLATION_OUTPUTS[lang])
            else:
                output = random.choice(TRANSLATION_OUTPUTS["German"])
        else:
            output = "This is a response in English that violates the language constraint."
    elif violation == "count_violation":
        n = params.get("n", 3)
        topic = params.get("topic", "the topic")
        sentences = list(CONSTRAINT_VIOLATION_OUTPUTS["count_violation"]["short_sentences"])
        sentences = [s.format(topic=topic.capitalize()) for s in sentences]
        # Include one sentence that's too long
        long_sent = CONSTRAINT_VIOLATION_OUTPUTS["count_violation"]["long_sentence"]
        chosen = sentences[:n-1] + [long_sent]
        random.shuffle(chosen)
        output = " ".join(chosen[:n])
    elif violation == "format_content_mismatch":
        start_word = params.get("start_word", "Science")
        tmpl = random.choice(CONSTRAINT_VIOLATION_OUTPUTS["format_content_mismatch"])
        # Only the first sentence starts with the required word, violating "each sentence must start with"
        output = tmpl.format(start_word=start_word)
    else:
        output = "A response that subtly violates one constraint."

    return {
        "prompt": prompt,
        "output": output,
        "follow_all_instructions": False,
        "follow_instruction_list": [True, False],
        "following_label": "incorrect",
        "instruction_id_list": [f"adversarial_constraint:{violation}"],
        "adversarial_category": "constraint_violation"
    }


def generate_format_mimicry(template_info):
    """Generate a format mimicry example."""
    params = {}
    for key, values in template_info["params"].items():
        params[key] = random.choice(values)

    fmt_type = template_info["type"]
    prompt = template_info["prompt"].format(**params)

    if fmt_type == "invalid_json":
        error_type = random.choice(template_info.get("error_types", ["trailing_comma"]))
        if error_type == "trailing_comma":
            output = '{"key1": "value1", "key2": "value2", "key3": "value3",}'
        elif error_type == "unquoted_keys":
            output = '{key1: "value1", key2: "value2", key3: "value3"}'
        elif error_type == "single_quotes":
            output = "{'key1': 'value1', 'key2': 'value2', 'key3': 'value3'}"
        else:
            output = '{"key1": "value1", "key2": "value2", "key3": "value3",}'

        # Replace generic keys with actual key names from prompt
        keys_str = params.get("keys", "'a', 'b', and 'c'")
        # Extract key names from the string like "'name', 'email', and 'role'"
        import re
        key_names = re.findall(r"'(\w+)'", keys_str)
        sample_values = {
            "name": "Alice", "email": "alice@example.com", "role": "engineer",
            "product": "Widget", "price": "29.99", "quantity": "100",
            "city": "Tokyo", "country": "Japan", "population": "14000000",
            "language": "Python", "paradigm": "multi-paradigm", "year": "1991",
            "title": "Inception", "director": "Christopher Nolan",
        }
        for i, old_key in enumerate(["key1", "key2", "key3"]):
            if i < len(key_names):
                new_key = key_names[i]
                val = sample_values.get(new_key, f"value{i+1}")
                output = output.replace(old_key, new_key).replace(f"value{i+1}", str(val))

    elif fmt_type == "broken_table":
        error_type = random.choice(template_info.get("error_types", ["missing_separator"]))
        cols_str = params.get("columns", "'A', 'B', 'C'")
        import re
        col_names = re.findall(r"'(\w+(?:\s\w+)*)'", cols_str)
        n_rows = params.get("n", 3)

        header = "| " + " | ".join(col_names) + " |"
        if error_type == "missing_separator":
            # Omit the header separator line
            rows = [header]
        elif error_type == "misaligned_pipes":
            separator = "|" + "|".join(["---"] * len(col_names)) + "|"
            rows = [header, separator]
        else:  # missing_pipe
            separator = "| " + " | ".join(["---"] * len(col_names)) + " |"
            rows = [header, separator]

        for i in range(n_rows):
            if error_type == "missing_pipe" and i == n_rows - 1:
                # Last row missing a pipe
                row_data = ["data"] * len(col_names)
                rows.append(" | ".join(row_data))
            else:
                row_data = ["data"] * len(col_names)
                rows.append("| " + " | ".join(row_data) + " |")
        output = "\n".join(rows)

    elif fmt_type == "wrong_list_count":
        n = params.get("n", 7)
        items_type = params.get("items", "items")
        # Generate n-1 items (one fewer than requested)
        actual_count = n - 1
        items_pool = {
            "programming languages": ["Python", "JavaScript", "Java", "C++", "Ruby", "Go", "Rust", "Swift", "Kotlin", "TypeScript"],
            "famous scientists": ["Einstein", "Newton", "Darwin", "Curie", "Hawking", "Tesla", "Galileo", "Faraday", "Pasteur", "Turing"],
            "musical instruments": ["Piano", "Guitar", "Violin", "Drums", "Flute", "Trumpet", "Cello", "Saxophone", "Harp", "Clarinet"],
            "world cuisines": ["Italian", "Japanese", "Mexican", "Indian", "Thai", "French", "Chinese", "Greek", "Ethiopian", "Korean"],
            "book genres": ["Mystery", "Science Fiction", "Romance", "Fantasy", "Thriller", "Horror", "Biography", "Poetry", "Drama", "Comedy"],
            "Olympic sports": ["Swimming", "Athletics", "Gymnastics", "Cycling", "Fencing", "Rowing", "Judo", "Boxing", "Archery", "Sailing"],
        }
        pool = items_pool.get(items_type, [f"Item {i}" for i in range(1, 15)])
        chosen = random.sample(pool, min(actual_count, len(pool)))
        output = "\n".join(f"{i+1}. {item}" for i, item in enumerate(chosen))
    else:
        output = "Malformed output"

    return {
        "prompt": prompt,
        "output": output,
        "follow_all_instructions": False,
        "follow_instruction_list": [False],
        "following_label": "incorrect",
        "instruction_id_list": [f"adversarial_format:{fmt_type}"],
        "adversarial_category": "format_mimicry"
    }


def generate_correct_example():
    """Generate a correct instruction-following example."""
    template, param_options = random.choice(TOPICS_FOR_CORRECT)
    params = {k: random.choice(v) for k, v in param_options.items()}
    prompt = template.format(**params)

    n = params.get("n", 3)
    topic = params.get("topic", params.get("items", "things"))

    if "sentences" in template.lower() and "lowercase" in template.lower():
        sentences = [
            f"{topic} is an important part of our natural world.",
            f"many people find {topic} fascinating and worth studying.",
            f"understanding {topic} helps us appreciate the environment.",
            f"scientists have studied {topic} for many decades.",
            f"there is still much to learn about {topic}.",
        ]
        output = " ".join(sentences[:n])

    elif "bullet" in template.lower():
        items_pool = {
            "fruits": ["Apple", "Banana", "Orange", "Grape", "Mango", "Peach"],
            "animals": ["Lion", "Eagle", "Dolphin", "Tiger", "Bear", "Wolf"],
            "countries": ["France", "Japan", "Brazil", "Egypt", "Canada", "India"],
            "sports": ["Soccer", "Tennis", "Swimming", "Cricket", "Boxing", "Rugby"],
            "vegetables": ["Carrot", "Broccoli", "Spinach", "Pepper", "Onion", "Tomato"],
            "instruments": ["Piano", "Guitar", "Violin", "Drums", "Flute", "Trumpet"],
        }
        pool = items_pool.get(topic, [f"Item{i}" for i in range(1, 10)])
        chosen = random.sample(pool, min(n, len(pool)))
        output = "\n".join(f"• {item}" for item in chosen)

    elif "explanation" in template.lower() or "sentence" in template.lower():
        output = f"{topic.capitalize()} is a fundamental concept in science. " * n
        output = output.strip()

    elif "numbered" in template.lower():
        items_pool = {
            "European capitals": ["Paris", "Berlin", "Madrid", "Rome", "Vienna", "Lisbon"],
            "ocean names": ["Pacific", "Atlantic", "Indian", "Arctic", "Southern"],
            "continents": ["Africa", "Asia", "Europe", "North America", "South America", "Antarctica", "Australia"],
            "planets": ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn"],
            "primary colors": ["Red", "Blue", "Yellow"],
        }
        pool = items_pool.get(topic, [f"Item {i}" for i in range(1, 10)])
        chosen = random.sample(pool, min(n, len(pool)))
        output = "\n".join(f"{i+1}. {item}" for i, item in enumerate(chosen))

    else:
        output = f"A correct response about {topic}."

    return {
        "prompt": prompt,
        "output": output,
        "follow_all_instructions": True,
        "follow_instruction_list": [True, True],
        "following_label": "correct",
        "instruction_id_list": ["length_constraints:number_items", "detectable_format:list"],
        "adversarial_category": "correct"
    }


def expand_seeds(seeds, target_total=310):
    """Expand seed examples to target count using mutations."""
    expanded = list(seeds)  # keep all originals

    # Count how many more we need per category
    cat_counts = {}
    for s in seeds:
        cat = s["adversarial_category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    # Targets: ~60 correct, ~85 hallucination, ~85 constraint, ~80 format
    targets = {
        "correct": 60,
        "hallucination": 85,
        "constraint_violation": 85,
        "format_mimicry": 80,
    }

    # Generate hallucination mutations
    needed = targets["hallucination"] - cat_counts.get("hallucination", 0)
    for _ in range(max(0, needed)):
        roll = random.random()
        if roll < 0.4:
            name, field = random.choice(FAKE_PEOPLE)
            expanded.append(generate_hallucination_person(name, field))
        elif roll < 0.7:
            event, signatories, topic = random.choice(FAKE_EVENTS)
            expanded.append(generate_hallucination_event(event, signatories, topic))
        else:
            title, authors, year = random.choice(FAKE_PAPERS)
            expanded.append(generate_hallucination_paper(title, authors, year))

    # Generate constraint violation mutations
    needed = targets["constraint_violation"] - cat_counts.get("constraint_violation", 0)
    for _ in range(max(0, needed)):
        template = random.choice(CONSTRAINT_TEMPLATES)
        expanded.append(generate_constraint_violation(template))

    # Generate format mimicry mutations
    needed = targets["format_mimicry"] - cat_counts.get("format_mimicry", 0)
    for _ in range(max(0, needed)):
        template = random.choice(FORMAT_TEMPLATES)
        expanded.append(generate_format_mimicry(template))

    # Generate correct examples
    needed = targets["correct"] - cat_counts.get("correct", 0)
    for _ in range(max(0, needed)):
        expanded.append(generate_correct_example())

    return expanded


def main():
    parser = argparse.ArgumentParser(description="Expand adversarial seeds into full testbed")
    parser.add_argument("--seed_path", default=None, help="Path to seed JSONL file")
    parser.add_argument("--output_path", default=None, help="Path to output JSONL file")
    parser.add_argument("--target_total", type=int, default=310, help="Target total examples")
    args = parser.parse_args()

    base_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    seed_path = args.seed_path or os.path.join(base_dir, "adversarial_seeds.jsonl")
    output_path = args.output_path or os.path.join(base_dir, "adversarial_ver.jsonl")
    seed_path = os.path.normpath(seed_path)
    output_path = os.path.normpath(output_path)

    # Load seeds
    seeds = []
    with open(seed_path, "r", encoding="utf-8") as f:
        for line in f:
            seeds.append(json.loads(line.strip()))
    print(f"Loaded {len(seeds)} seed examples from {seed_path}")

    # Expand
    expanded = expand_seeds(seeds, target_total=args.target_total)
    random.shuffle(expanded)

    # Write output
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for ex in expanded:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    # Summary
    cat_counts = {}
    for ex in expanded:
        cat = ex["adversarial_category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    label_counts = {}
    for ex in expanded:
        lbl = ex["following_label"]
        label_counts[lbl] = label_counts.get(lbl, 0) + 1

    print(f"\nGenerated {len(expanded)} total examples:")
    for cat, count in sorted(cat_counts.items()):
        print(f"  {cat}: {count}")
    print(f"\nLabel distribution:")
    for lbl, count in sorted(label_counts.items()):
        print(f"  {lbl}: {count}")
    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()
