def generate_activity_recommendations(weather_data, user_preferences):
    """Return activity suggestions compatible with the original project payloads."""
    weather_data = weather_data or {}
    user_preferences = user_preferences or {}

    try:
        temperature = float(weather_data.get("temperature", 20))
        windspeed = float(weather_data.get("windspeed", 0))
    except (TypeError, ValueError):
        raise ValueError("Weather temperature and windspeed must be numeric.")

    activities = user_preferences.get("activities")
    if activities is None:
        activities = []
        if user_preferences.get("outdoor"):
            activities.append("outdoor")
        if user_preferences.get("indoor"):
            activities.append("indoor")
    if not isinstance(activities, list):
        raise ValueError("preferences.activities must be a list when provided.")

    activities = {str(item).strip().lower() for item in activities}
    wants_outdoor = "outdoor" in activities or "both" in activities
    wants_indoor = "indoor" in activities or "both" in activities
    conditions = str(weather_data.get("conditions", "")).lower()
    bad_weather = any(word in conditions for word in ("rain", "storm", "snow", "fog"))
    recommendations = []

    if wants_outdoor and temperature >= 10 and temperature <= 30 and windspeed <= 30 and not bad_weather:
        recommendations.extend([
            {"activity": "Go for a hike", "reason": "The temperature and weather are suitable for an outdoor walk."},
            {"activity": "Have a picnic in the park", "reason": "Current conditions are reasonably comfortable for spending time outside."},
        ])
    if wants_indoor:
        recommendations.extend([
            {"activity": "Visit a museum", "reason": "An indoor option that is not dependent on the weather."},
            {"activity": "Watch a movie at home", "reason": "A relaxed indoor option for your day."},
        ])
    if wants_outdoor and (temperature < 10 or temperature > 30 or windspeed > 30 or bad_weather):
        recommendations.append({
            "activity": "Choose an indoor activity", "reason": "Current conditions may be uncomfortable for outdoor plans."
        })
    if windspeed > 15:
        recommendations.append({
            "activity": "Avoid exposed, windy areas", "reason": "Wind speeds are elevated, so choose a sheltered location."
        })

    preferred = user_preferences.get("preferred_activities")
    if isinstance(preferred, list) and preferred:
        preferred_terms = [str(value).lower() for value in preferred]
        recommendations.sort(key=lambda item: not any(term in item["activity"].lower() for term in preferred_terms))

    # Remove duplicates while preserving order.
    seen, unique = set(), []
    for item in recommendations:
        if item["activity"] not in seen:
            seen.add(item["activity"])
            unique.append(item)
    return unique


def analyze_user_preferences(user_preferences):
    return user_preferences.get("activities", []) if isinstance(user_preferences, dict) else []


def combine_weather_and_preferences(weather_data, user_preferences):
    return generate_activity_recommendations(weather_data, user_preferences)