"""
A1 Dutch Practice Sentences
Organized by topic and difficulty level for beginner learners.
"""

PRACTICE_SENTENCES = {
    "Greetings": {
        "easy": [
            "Hallo!",
            "Dag!",
            "Welkom!",
            "Goedemorgen!",
            "Goedemiddag!",
            "Goedenavond!",
        ],
        "medium": [
            "Tot ziens!",
            "Fijn weekend!",
            "Hoe gaat het?",
            "Goed, dank je.",
        ],
        "hard": [
            "Hallo, hoe gaat het?",
            "Heel goed, en met jou?",
            "Prettige dag nog!",
        ],
    },
    
    "Introduction": {
        "easy": [
            "Ik ben Jan.",
            "Ik heet Maria.",
            "Mijn naam is Anna.",
        ],
        "medium": [
            "Ik ben student.",
            "Ik woon in Amsterdam.",
            "Ik kom uit Nederland.",
        ],
        "hard": [
            "Ik ben twintig jaar oud.",
            "Aangenaam kennis te maken.",
            "Leuk je te ontmoeten.",
            "Ik studeer aan de universiteit.",
        ],
    },
    
    "Numbers": {
        "easy": [
            "Een, twee, drie.",
            "Vier, vijf, zes.",
            "Zeven, acht, negen.",
        ],
        "medium": [
            "Ik ben één persoon.",
            "Er zijn twee appels.",
            "Ik heb drie boeken.",
        ],
        "hard": [
            "Zeven, acht, negen, tien.",
            "Ik tel van één tot tien.",
            "Er zijn vijf mensen hier.",
        ],
    },
    
    "Family": {
        "easy": [
            "Mijn moeder.",
            "Mijn vader.",
            "Mijn broer.",
        ],
        "medium": [
            "Dit is mijn moeder.",
            "Dit is mijn vader.",
            "Ik heb een broer.",
        ],
        "hard": [
            "Ik heb twee zussen.",
            "Mijn oma is aardig.",
            "Mijn opa woont hier.",
            "Dit is mijn familie.",
        ],
    },
    
    "Food & Drink": {
        "easy": [
            "Water.",
            "Koffie.",
            "Thee.",
            "Een appel.",
        ],
        "medium": [
            "Ik drink water.",
            "Ik eet een appel.",
            "Ik heb honger.",
            "Ik heb dorst.",
        ],
        "hard": [
            "Ik wil graag een broodje.",
            "Mag ik een kopje koffie?",
            "Het eten is lekker.",
            "Mag ik de rekening?",
        ],
    },
    
    "Shopping": {
        "easy": [
            "Hoeveel kost dit?",
            "Dank u wel!",
        ],
        "medium": [
            "Waar is de kassa?",
            "Kan ik pinnen?",
            "Mag ik dit passen?",
        ],
        "hard": [
            "Ik zoek een shirt.",
            "Hebt u dit in het rood?",
            "Mag ik een tasje alstublieft?",
        ],
    },
    
    "Directions": {
        "easy": [
            "Ga rechtdoor.",
            "Sla linksaf.",
            "Sla rechtsaf.",
        ],
        "medium": [
            "Waar is het station?",
            "Het is om de hoek.",
            "Bent u verdwaald?",
        ],
        "hard": [
            "Kunt u mij helpen?",
            "Waar is het dichtstbijzijnde station?",
            "Hoe kom ik bij het centrum?",
        ],
    },
    
    "Weather": {
        "easy": [
            "Het regent.",
            "Het is koud.",
            "Het is warm.",
        ],
        "medium": [
            "Het regent vandaag.",
            "Het is mooi weer.",
            "De zon schijnt.",
        ],
        "hard": [
            "Het is vandaag erg koud.",
            "Het wordt morgen warmer.",
            "Het sneeuwt in de winter.",
        ],
    },
    
    "Colors": {
        "easy": [
            "Blauw.",
            "Groen.",
            "Rood.",
        ],
        "medium": [
            "De lucht is blauw.",
            "Het gras is groen.",
            "Rode appels.",
        ],
        "hard": [
            "Mijn favoriete kleur is blauw.",
            "Rode appels zijn lekker.",
            "Ik draag een witte trui.",
        ],
    },
    
    "Time & Days": {
        "easy": [
            "Maandag.",
            "Dinsdag.",
            "Vandaag.",
        ],
        "medium": [
            "Vandaag is maandag.",
            "Morgen is dinsdag.",
            "Tot morgen!",
        ],
        "hard": [
            "Hoe laat is het?",
            "Het is drie uur.",
            "Ik zie je volgende week.",
        ],
    },
}


def get_all_topics() -> list:
    """Get list of all available topics."""
    return list(PRACTICE_SENTENCES.keys())


def get_difficulty_levels() -> list:
    """Get list of difficulty levels."""
    return ["easy", "medium", "hard"]


def get_sentences_by_topic(topic: str, difficulty: str = None) -> list:
    """
    Get all sentences for a specific topic and optional difficulty.
    
    Args:
        topic: The topic name
        difficulty: Optional difficulty level ('easy', 'medium', 'hard')
        
    Returns:
        List of sentences for that topic and difficulty
    """
    if topic not in PRACTICE_SENTENCES:
        return []
    
    topic_data = PRACTICE_SENTENCES[topic]
    
    if difficulty and difficulty in topic_data:
        return topic_data[difficulty]
    elif difficulty:
        # If specific difficulty requested but not found, return empty
        return []
    else:
        # Return all difficulties combined
        all_sentences = []
        for level in ["easy", "medium", "hard"]:
            if level in topic_data:
                all_sentences.extend(topic_data[level])
        return all_sentences


def get_random_sentence(topic: str = None, difficulty: str = None) -> str:
    """
    Get a random sentence, optionally from a specific topic and difficulty.
    
    Args:
        topic: Optional topic to select from
        difficulty: Optional difficulty level
        
    Returns:
        A random sentence
    """
    import random
    
    if topic and topic in PRACTICE_SENTENCES:
        sentences = get_sentences_by_topic(topic, difficulty)
    elif difficulty:
        # Get from all topics but specific difficulty
        sentences = []
        for t in PRACTICE_SENTENCES.keys():
            sentences.extend(get_sentences_by_topic(t, difficulty))
    else:
        # Get from all topics and difficulties
        sentences = get_all_sentences()
    
    return random.choice(sentences) if sentences else ""


def get_all_sentences(difficulty: str = None) -> list:
    """
    Get all sentences from all topics.
    
    Args:
        difficulty: Optional difficulty level filter
        
    Returns:
        List of all sentences
    """
    all_sentences = []
    for topic in PRACTICE_SENTENCES.keys():
        all_sentences.extend(get_sentences_by_topic(topic, difficulty))
    return all_sentences
