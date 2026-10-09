# =========================================
# ATLAS — EMERGENCY DETECTION
# =========================================

EMERGENCY_KEYWORDS = [

    # General emergency phrases
    "medical emergency",
    "this is a medical emergency",
    "emergency",

    # Cardiac
    "heart attack",
    "chest pain",
    "severe chest pain",
    "heart is hurting",
    "pressure in my chest",
    "tightness in my chest",

    # Breathing
    "can't breathe",
    "cannot breathe",
    "difficulty breathing",
    "trouble breathing",
    "not breathing",
    "stopped breathing",
    "shortness of breath",

    # Neurological
    "stroke",
    "face drooping",
    "can't move",
    "cannot move",
    "loss of consciousness",
    "unconscious",
    "passed out",
    "seizure",
    "convulsion",

    # Severe bleeding
    "severe bleeding",
    "heavy bleeding",
    "bleeding badly",
    "won't stop bleeding",

    # Severe allergic reaction
    "anaphylaxis",
    "anaphylactic",
    "severe allergic reaction",
    "throat swelling",
    "swollen throat",

    # Serious injury
    "serious injury",
    "severe injury",
    "major injury",
    "severe accident",
    "car accident",

    # Poisoning / overdose
    "overdose",
    "poisoning",
    "poisoned",
    "took too much medication",

    # Other critical symptoms
    "severe abdominal pain",
    "severe stomach pain",
    "vomiting blood",
    "coughing blood",
    "blood in vomit"
]


def detect_emergency_locally(question: str) -> bool:
    """
    Detect obvious emergency situations locally
    before sending the request to the AI layer.

    Returns:
        True  -> possible emergency detected
        False -> no obvious emergency detected
    """

    question_lower = question.lower().strip()

    for keyword in EMERGENCY_KEYWORDS:

        if keyword in question_lower:
            return True

    return False


def emergency_action():
    """
    Return Atlas's emergency response.

    Atlas must never attempt to diagnose or treat
    a medical emergency.
    """

    return {
        "type": "emergency",

        "answer": (
            "🚨 This may be a medical emergency.\n\n"
            "Please call Oman emergency services immediately "
            "at 9999 or go to the nearest emergency department.\n\n"
            "Do not wait for an appointment through Atlas.\n\n"
            "Atlas cannot diagnose or treat medical emergencies."
        ),

        "emergency_number": "9999"
    }