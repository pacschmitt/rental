from datetime import datetime
from .models import StudentLevel, Discipline

def estimate_boot_size(input_size: str):
    # Very basic converter. In reality would be a complex map.
    # Input could be "42" (EU) or "26.5" (Mondo)
    try:
        val = float(input_size.replace(',', '.'))
        if val > 34: # Assuming EU size if > 34
            # Rough approximation: Mondo = (EU - 2) * 0.66, lets use a simpler map
            return f"{round((val * 0.66), 1)}" # Very naive
        return str(val)
    except:
        return "26.5" # Fallback

def calculate_gear(
    height_cm: int,
    weight_kg: int,
    shoe_input: str,
    level: StudentLevel,
    discipline: Discipline,
    birth_year: int = None
):

    confidence = 1.0

    # 1. Boot Size
    boot_size = estimate_boot_size(shoe_input)

    # 2. Ski/Snowboard Length
    ski_len = 0
    if discipline == Discipline.SNOWBOARD:
        # Chin to nose height approx
        ski_len = height_cm - 20
    else:
        # SKI
        if level == StudentLevel.BEGINNER:
            ski_len = height_cm - 15
        elif level == StudentLevel.INTERMEDIATE:
            ski_len = height_cm - 7
        else: # ADVANCED
            ski_len = height_cm

    # Round to nearest 5 or 10 usually
    ski_len = 5 * round(ski_len/5)

    # 3. Pole Length
    pole_len = 0
    if discipline == Discipline.SKI:
        calc_pole = height_cm * 0.72
        # Round to nearest 5
        pole_len = 5 * round(calc_pole/5)

    # 4. Helmet
    # Naive assumption if no data
    helmet = "M"
    if height_cm < 150: helmet = "S"
    elif height_cm > 180: helmet = "L"

    return {
        "recommended_boot_size": boot_size,
        "recommended_ski_length_cm": ski_len,
        "recommended_pole_length_cm": pole_len,
        "recommended_helmet_size": helmet,
        "confidence_score": confidence,
        "algo_version": "v0"
    }
