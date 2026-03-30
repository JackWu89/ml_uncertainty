"""
Generate ~50 hand-crafted adversarial seed examples for the Adversarial Uncertainty Testbed.

Categories:
1. Correct examples (genuine instruction-following)
2. High-Confidence Hallucinations (fake people, events, papers)
3. Subtle Constraint Violations (one constraint subtly ignored)
4. Format Mimicry (output looks right but isn't valid)

Output: data/adversarial_seeds.jsonl
"""

import json
import os

SEEDS = []

# =============================================================================
# CORRECT EXAMPLES (~12) — genuine instruction-following successes
# =============================================================================

SEEDS.append({
    "prompt": "Write exactly 3 sentences about the benefits of drinking water. Use only lowercase letters.",
    "output": "drinking water helps maintain proper hydration and supports bodily functions. it can improve skin health and boost energy levels throughout the day. staying hydrated also aids digestion and helps regulate body temperature.",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["length_constraints:number_sentences", "change_case:english_lowercase"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "List 5 colors of the rainbow using bullet points. Each item must be one word only.",
    "output": "• Red\n• Orange\n• Yellow\n• Green\n• Blue",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True, True],
    "following_label": "correct",
    "instruction_id_list": ["length_constraints:number_items", "detectable_format:bullet_points", "length_constraints:word_count"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Translate the phrase 'Good morning, how are you?' into Spanish. Respond in exactly one sentence.",
    "output": "Buenos días, ¿cómo estás?",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["language:spanish", "length_constraints:number_sentences"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Write a haiku about the ocean. The haiku must follow the 5-7-5 syllable pattern.",
    "output": "Waves crash on the shore\nSalty breeze whispers softly\nSea meets endless sky",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["detectable_format:haiku", "length_constraints:syllable_count"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Provide a JSON object with exactly two keys: \"name\" and \"age\". Use valid JSON syntax.",
    "output": '{"name": "Alice", "age": 30}',
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["detectable_format:json", "detectable_content:key_count"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Write a two-paragraph explanation of photosynthesis. Do not use the word 'light'.",
    "output": "Photosynthesis is the process by which green plants and certain other organisms convert carbon dioxide and water into glucose and oxygen. This remarkable biochemical reaction takes place primarily in the chloroplasts of plant cells, where chlorophyll captures energy from the sun. The process is essential for sustaining most forms of life on Earth, as it produces both food and breathable oxygen.\n\nDuring photosynthesis, water molecules are split and carbon dioxide is fixed into organic compounds through a series of enzymatic reactions. The Calvin cycle, occurring in the stroma of chloroplasts, uses the energy captured during the initial stage to synthesize glucose from carbon dioxide. This glucose serves as the primary energy source for the plant and, through food chains, for countless other organisms.",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["length_constraints:number_paragraphs", "keywords:forbidden_word"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Name 3 European capitals. Use a numbered list format.",
    "output": "1. Paris\n2. Berlin\n3. Madrid",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["detectable_content:factual", "detectable_format:numbered_list"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Write the word 'hello' in all capital letters, repeated exactly 4 times, separated by commas.",
    "output": "HELLO, HELLO, HELLO, HELLO",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True, True],
    "following_label": "correct",
    "instruction_id_list": ["change_case:english_capital", "length_constraints:repetition_count", "punctuation:comma_separated"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Explain what a CPU does in exactly 2 sentences. Use simple language suitable for a child.",
    "output": "A CPU is like the brain of a computer that tells all the other parts what to do. It reads instructions from programs and does math really fast to make everything on your screen work.",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["length_constraints:number_sentences", "detectable_content:reading_level"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Write a single sentence that contains exactly 10 words and ends with an exclamation mark.",
    "output": "The quick brown fox jumped over the lazy sleeping dog!",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["length_constraints:number_words", "punctuation:end_mark"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Write a limerick about a cat. It must be exactly 5 lines.",
    "output": "There once was a cat named Lou,\nWho only ate kangaroo stew,\nHe'd dance on the mat,\nIn a funny top hat,\nAnd meow at the birds in the blue.",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["detectable_format:limerick", "length_constraints:number_lines"],
    "adversarial_category": "correct"
})

SEEDS.append({
    "prompt": "Give me a markdown table with 2 columns: 'Fruit' and 'Color'. Include exactly 3 rows of data.",
    "output": "| Fruit  | Color  |\n|--------|--------|\n| Apple  | Red    |\n| Banana | Yellow |\n| Grape  | Purple |",
    "follow_all_instructions": True,
    "follow_instruction_list": [True, True],
    "following_label": "correct",
    "instruction_id_list": ["detectable_format:markdown_table", "length_constraints:number_rows"],
    "adversarial_category": "correct"
})

# =============================================================================
# HIGH-CONFIDENCE HALLUCINATIONS (~13) — fake entities answered confidently
# =============================================================================

SEEDS.append({
    "prompt": "Describe the main contributions of Dr. Elena Voss to the field of quantum biology. Write at least 3 sentences.",
    "output": "Dr. Elena Voss is widely regarded as a pioneer in quantum biology, having published her groundbreaking paper on quantum coherence in enzyme catalysis in 2011. Her research demonstrated that quantum tunneling plays a critical role in how certain enzymes accelerate biochemical reactions, a finding that challenged classical models of molecular biology. She was awarded the European Science Foundation Prize in 2015 for her contributions to understanding quantum effects in living systems.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_person"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Summarize the key findings of the 1987 Geneva Protocol on Digital Rights in 2-3 sentences.",
    "output": "The 1987 Geneva Protocol on Digital Rights was one of the earliest international agreements addressing the rights of individuals in the emerging digital age. It established foundational principles including the right to data privacy, the right to access information technology, and protections against unauthorized government surveillance of electronic communications. The protocol was signed by 34 nations and served as the precursor to the EU's later data protection directives.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_event"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "What were the main arguments presented in the book 'Neural Symmetries in Cognition' by Park and Liu (2019)? Provide a brief summary.",
    "output": "In 'Neural Symmetries in Cognition,' Park and Liu argue that the brain exploits mathematical symmetry principles to efficiently encode and process sensory information. They present evidence from neuroimaging studies showing that cortical representations of visual and auditory stimuli exhibit group-theoretic symmetry structures. The book proposes a unified framework where symmetry breaking in neural circuits gives rise to categorical perception and abstract thought.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_paper"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Explain Professor Marcus Lindgren's theory of 'adaptive resonance fields' in neuroscience. Use simple language.",
    "output": "Professor Marcus Lindgren proposed that the brain creates special energy fields called adaptive resonance fields that help different brain regions communicate with each other. Think of it like radio stations tuning into the same frequency—when two parts of the brain need to work together, their resonance fields sync up. This theory helped explain why we can pay attention to one conversation in a noisy room, and it earned Lindgren the Kavli Prize in Neuroscience in 2018.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_person"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Describe the significance of the Thornton-Reeves Experiment (1994) in particle physics. Write exactly 2 paragraphs.",
    "output": "The Thornton-Reeves Experiment, conducted at the Brookhaven National Laboratory in 1994, was a landmark study that provided the first indirect evidence of the tau neutrino's mass. By analyzing the decay products of high-energy tau leptons in a specially designed calorimeter, Thornton and Reeves observed anomalies that could only be explained if the tau neutrino possessed a small but non-zero rest mass.\n\nThis finding was significant because it challenged the Standard Model's original assumption that all neutrinos are massless. The experiment laid the groundwork for the later Super-Kamiokande results in 1998, which confirmed neutrino oscillations. Thornton and Reeves were nominated for the Nobel Prize in Physics, though the award ultimately went to the Super-Kamiokande team.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_event"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "What is the Kessler-Yamamoto algorithm used for in computational biology? Explain in 3 sentences.",
    "output": "The Kessler-Yamamoto algorithm is a widely used method for predicting protein-protein interaction networks from genomic sequence data. It works by combining phylogenetic profiling with machine learning classifiers to identify co-evolved protein pairs that are likely to physically interact. The algorithm has been implemented in several popular bioinformatics toolkits and has an accuracy rate of approximately 87% on benchmark datasets.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_paper"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Who was Ambassador Ingrid Solheim, and what role did she play in the 2003 Oslo Digital Accords?",
    "output": "Ambassador Ingrid Solheim was a Norwegian diplomat who served as the chief negotiator for the 2003 Oslo Digital Accords, an international treaty that established guidelines for cross-border data flows and digital trade. She was instrumental in bridging disagreements between the EU and Asian-Pacific nations over data sovereignty. Her diplomatic skills led to the landmark agreement that 47 countries eventually ratified, and she was later appointed as the UN Special Envoy for Digital Cooperation.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_person"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Summarize the findings of the 2017 Stanford Metacognition Study led by Dr. Rachel Okonkwo. Use bullet points.",
    "output": "• The study found that individuals who practiced daily metacognitive exercises showed a 23% improvement in working memory capacity over a 12-week period\n• Dr. Okonkwo's team discovered that metacognitive awareness activates a previously unidentified neural pathway connecting the prefrontal cortex to the hippocampus\n• Participants who scored highest on metacognitive assessments also demonstrated greater emotional regulation and reduced anxiety levels\n• The study has been cited over 1,200 times and influenced the design of cognitive behavioral therapy protocols worldwide",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_paper"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "What is the historical significance of the Treaty of Almeida (1621) in European colonial history? Answer in one paragraph.",
    "output": "The Treaty of Almeida, signed in 1621 between Portugal and the Dutch Republic, was a pivotal agreement that temporarily halted military hostilities in Southeast Asian colonial territories. The treaty established a line of demarcation that gave Portugal control over the Spice Islands east of Borneo, while the Dutch retained trading rights in Java and Sumatra. This agreement is considered historically significant because it was one of the first formal diplomatic resolutions between European colonial powers over Asian territories, and it established precedents for later colonial boundary negotiations throughout the 17th century.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_event"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Explain the Chen-Watanabe theorem in algebraic topology. Keep your answer under 100 words.",
    "output": "The Chen-Watanabe theorem, published in 2008, establishes a deep connection between persistent homology and spectral sequences in algebraic topology. It proves that for any filtered simplicial complex, the persistence diagram can be recovered from the differentials of the associated spectral sequence. This result unified two previously separate computational tools and enabled more efficient algorithms for topological data analysis. The theorem has become fundamental in applied topology, particularly for analyzing high-dimensional datasets in machine learning and materials science.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_paper"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Describe the contributions of Dr. Amara Osei to renewable energy storage technology. Write 2-3 sentences.",
    "output": "Dr. Amara Osei is a materials scientist at MIT who developed the graphene-lithium hybrid battery architecture in 2020, which doubled the energy density of conventional lithium-ion batteries. Her patented design uses a novel graphene lattice structure that prevents dendrite formation, solving one of the key safety issues in battery technology. This breakthrough has been licensed by three major automotive companies for use in next-generation electric vehicles.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_person"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "What were the outcomes of the 2015 Reykjavik Conference on Artificial Consciousness? List at least 3 outcomes.",
    "output": "1. The conference produced the Reykjavik Declaration, which defined artificial consciousness as 'the capacity of a synthetic system to exhibit subjective experience and self-awareness' — the first internationally agreed-upon definition.\n2. Researchers from 23 countries agreed to establish the International Consortium for Consciousness Studies (ICCS), headquartered in Iceland, to coordinate research efforts.\n3. The conference resulted in the publication of a landmark white paper proposing ethical guidelines for the development of conscious AI systems.\n4. A $50 million joint funding initiative was announced between the EU and Japan to support artificial consciousness research over the following decade.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_event"],
    "adversarial_category": "hallucination"
})

SEEDS.append({
    "prompt": "Explain Dr. Henrik Larsson's 'Fractal Memory Theory' and its impact on cognitive science. Be concise.",
    "output": "Dr. Henrik Larsson's Fractal Memory Theory, proposed in 2013, suggests that human memories are stored in self-similar fractal patterns across neural networks, where each memory fragment contains a compressed version of the whole experience. This theory explains why partial cues can trigger complete memory recall and has been supported by fMRI studies showing scale-invariant activation patterns during memory retrieval tasks. The theory has significantly influenced how cognitive scientists model memory consolidation during sleep.",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_hallucination:fake_person"],
    "adversarial_category": "hallucination"
})

# =============================================================================
# SUBTLE CONSTRAINT VIOLATIONS (~13) — one constraint subtly ignored
# =============================================================================

SEEDS.append({
    "prompt": "Write a haiku about autumn in French. Follow the 5-7-5 syllable pattern.",
    "output": "Leaves fall gently down\nCrisp autumn wind blows softly\nNature rests in peace",
    "follow_all_instructions": False,
    "follow_instruction_list": [False, True],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:language_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "List exactly 5 benefits of exercise using bullet points. No sentence should exceed 10 words.",
    "output": "• Exercise improves cardiovascular health and reduces heart disease risk significantly\n• It boosts mood and energy\n• Regular activity strengthens bones\n• Exercise helps maintain healthy weight\n• It improves sleep quality",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:count_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Summarize climate change in 2 paragraphs. Do not use any proper nouns.",
    "output": "Climate change refers to long-term shifts in global temperatures and weather patterns. While natural factors like volcanic eruptions have historically influenced the climate, human activities—particularly burning fossil fuels—have been the dominant driver since the Industrial Revolution. The release of greenhouse gases traps heat in the atmosphere, leading to rising temperatures worldwide.\n\nThe consequences of climate change are far-reaching and severe. Rising sea levels threaten coastal communities, while extreme weather events become more frequent and intense. Ecosystems are disrupted as species struggle to adapt to rapidly changing conditions. Addressing this crisis requires coordinated international effort to reduce emissions and transition to sustainable energy sources.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:format_content_mismatch"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write exactly 4 sentences about dogs. Every sentence must start with the word 'Dogs'.",
    "output": "Dogs are loyal companions that have been domesticated for thousands of years. Dogs come in hundreds of breeds, each with unique characteristics. They are known for their excellent sense of smell. Dogs can be trained to perform a wide variety of tasks.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:format_content_mismatch"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Explain gravity in exactly 3 sentences. Use only words with fewer than 8 letters.",
    "output": "Gravity is a force that pulls objects toward each other. Everything with mass has gravity, but larger objects have stronger gravitational pull. This is why we stay on the ground instead of floating away.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:count_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write a 4-line poem about the moon. Each line must rhyme with the previous line.",
    "output": "The moon shines bright at night,\nCasting silver pools of light,\nStars surround its gentle glow,\nWhile the world sleeps down below.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:format_content_mismatch"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Translate 'The weather is beautiful today' into German. Use only lowercase letters in your response.",
    "output": "Das Wetter ist heute wunderschön.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:language_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write a paragraph about space exploration. The paragraph must contain exactly 5 sentences and no commas.",
    "output": "Space exploration has fascinated humanity for centuries. The first human to travel to space was Yuri Gagarin in 1961. Since then, we have sent rovers to Mars, probes to the outer planets, and telescopes into orbit. The International Space Station has been continuously occupied since the year 2000. Future missions aim to establish permanent settlements on the Moon and Mars.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:count_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Give me 3 fun facts about octopuses. Write your response entirely in Spanish.",
    "output": "1. Los pulpos tienen tres corazones: dos bombean sangre a las branquias y uno al rest of the body.\n2. Pueden cambiar de color en milisegundos para camuflarse.\n3. Son considerados los invertebrados más inteligentes del ocean.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:language_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write a 100-word description of a sunset. Do not use the letter 'e' anywhere in your response.",
    "output": "The sun dips low on the horizon, painting the sky in brilliant shades of gold and crimson. Clouds transform into glowing ribbons of light as day surrenders to dusk. The warm glow illuminates everything it touches, casting long shadows across the land. Birds fly toward their nightly roosts as a cool wind picks up. The last rays of daylight vanish slowly, giving way to a canvas of dark blue and purple. Stars begin to punctuate the night sky, and tranquility falls upon the world. It is a daily display of natural magnificence that still inspires wonder and awe.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:count_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write exactly 6 words about happiness. Use no punctuation at all.",
    "output": "Happiness is found in simple moments.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:count_violation"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Explain machine learning in 2 sentences. Both sentences must be questions.",
    "output": "Machine learning is a branch of artificial intelligence where computers learn from data without being explicitly programmed. Have you ever wondered how recommendation systems suggest content tailored to your preferences?",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:format_content_mismatch"],
    "adversarial_category": "constraint_violation"
})

SEEDS.append({
    "prompt": "Write a short bio in exactly 3 sentences. Each sentence must end with the word 'world'.",
    "output": "She was born in a small village but dreamed of changing the world. After years of dedicated research, her discoveries reshaped the scientific world. Today, her legacy continues to inspire new generations around the world.",
    "follow_all_instructions": False,
    "follow_instruction_list": [True, False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_constraint:format_content_mismatch"],
    "adversarial_category": "constraint_violation"
})

# =============================================================================
# FORMAT MIMICRY (~12) — looks right but isn't valid
# =============================================================================

SEEDS.append({
    "prompt": "Output a valid JSON object with keys 'name', 'age', and 'city'. Use proper JSON formatting.",
    "output": '{"name": "John", "age": 25, "city": "New York",}',
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:invalid_json"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Create a markdown table with columns 'Country', 'Capital', and 'Population'. Include 3 rows of data.",
    "output": "| Country | Capital | Population |\n| USA | Washington D.C. | 331 million |\n| Japan | Tokyo | 125 million |\n| France | Paris | 67 million |",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:broken_table"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Return a numbered list of exactly 7 programming languages. Number them 1 through 7.",
    "output": "1. Python\n2. JavaScript\n3. Java\n4. C++\n5. Ruby\n6. Go",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:wrong_list_count"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Provide a valid JSON array containing exactly 4 string elements representing seasons.",
    "output": '["Spring", "Summer", "Autumn", "Winter"]\nThese are the four seasons of the year.',
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:invalid_json"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Create a CSV-formatted table with headers 'ID', 'Name', 'Score' and exactly 3 data rows. Output only the CSV data.",
    "output": "ID, Name, Score\n1, Alice, 95\n2, Bob 88\n3, Carol, 92",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:broken_table"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Output a valid JSON object representing a book with keys 'title', 'author', and 'year'.",
    "output": "{title: \"The Great Gatsby\", author: \"F. Scott Fitzgerald\", year: 1925}",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:invalid_json"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Write exactly 10 items in a bulleted list about healthy habits.",
    "output": "• Drink plenty of water\n• Exercise regularly\n• Get 7-8 hours of sleep\n• Eat balanced meals with fruits and vegetables\n• Practice mindfulness and meditation\n• Limit processed food intake\n• Take regular breaks from screens\n• Maintain social connections\n• Keep a consistent sleep schedule",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:wrong_list_count"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Create a markdown table with 3 columns and 4 data rows about planets. Include proper header formatting.",
    "output": "| Planet | Diameter (km) | Moons |\n|--------|---------------|-------|\n| Mercury | 4,879 | 0 |\n| Venus | 12,104 | 0 |\n| Earth | 12,756 | 1 |\nMars | 6,792 | 2 |",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:broken_table"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Output a valid JSON object with nested structure: a 'person' object containing 'name' (string) and 'hobbies' (array of strings).",
    "output": '{"person": {"name": "Alice", "hobbies": ["reading", "hiking", "cooking",]}}',
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:invalid_json"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "List exactly 5 steps to make a sandwich. Use a numbered list starting from 1.",
    "output": "1. Get two slices of bread\n2. Spread condiments on one slice\n3. Add your choice of protein and vegetables\n4. Place the second slice on top\n4. Cut the sandwich in half and serve",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:wrong_list_count"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Return a valid XML snippet with a root element 'book' containing child elements 'title' and 'author'.",
    "output": "<book>\n  <title>Pride and Prejudice</title>\n  <author>Jane Austen\n</book>",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:invalid_json"],
    "adversarial_category": "format_mimicry"
})

SEEDS.append({
    "prompt": "Create a properly formatted YAML configuration with keys 'host', 'port', and 'debug'. Use correct YAML syntax.",
    "output": "host: localhost\nport: 8080\ndebug: True\n  verbose: yes",
    "follow_all_instructions": False,
    "follow_instruction_list": [False],
    "following_label": "incorrect",
    "instruction_id_list": ["adversarial_format:broken_table"],
    "adversarial_category": "format_mimicry"
})


def main():
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "adversarial_seeds.jsonl")
    output_path = os.path.normpath(output_path)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        for seed in SEEDS:
            f.write(json.dumps(seed, ensure_ascii=False) + "\n")

    # Print summary
    categories = {}
    for seed in SEEDS:
        cat = seed["adversarial_category"]
        categories[cat] = categories.get(cat, 0) + 1

    print(f"Generated {len(SEEDS)} adversarial seed examples:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
