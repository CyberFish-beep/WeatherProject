import os

import requests
from flask import Blueprint, current_app, jsonify, request


gateway_routes = Blueprint("gateway_routes", __name__)
WEATHER_SERVICE_URL = os.getenv("WEATHER_SERVICE_URL", "http://localhost:5001").rstrip("/")
PLANNER_SERVICE_URL = os.getenv("PLANNER_SERVICE_URL", "http://localhost:5002").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("SERVICE_REQUEST_TIMEOUT", "10"))


def service_error(service_name, exc):
    current_app.logger.warning("%s request failed: %s", service_name, exc)
    return jsonify({"error": f"{service_name} is unavailable. Please try again."}), 502


@gateway_routes.get("/health")
def health():
    return jsonify({"status": "healthy", "service": "api-gateway"})


@gateway_routes.get("/weather")
def get_weather():
    params = {key: request.args.get(key) for key in ("city", "latitude", "longitude") if request.args.get(key) is not None}
    try:
        response = requests.get(f"{WEATHER_SERVICE_URL}/weather", params=params, timeout=REQUEST_TIMEOUT)
        return (jsonify(response.json()), response.status_code)
    except requests.RequestException as exc:
        return service_error("Weather service", exc)
    except ValueError:
        return jsonify({"error": "Weather service returned an invalid response."}), 502


@gateway_routes.post("/recommendations")
def get_recommendations():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("preferences"), dict):
        return jsonify({"error": "Request body must include a preferences object."}), 400

    location = payload.get("location") or {}
    if not isinstance(location, dict):
        return jsonify({"error": "location must be a JSON object."}), 400
    params = {key: location[key] for key in ("city", "latitude", "longitude") if location.get(key) is not None}
    if not params and isinstance(payload.get("weather"), dict):
        weather = payload["weather"]
    else:
        try:
            weather_response = requests.get(
                f"{WEATHER_SERVICE_URL}/weather", params=params, timeout=REQUEST_TIMEOUT
            )
            if not weather_response.ok:
                try:
                    return jsonify(weather_response.json()), weather_response.status_code
                except ValueError:
                    return jsonify({"error": "Weather service could not retrieve the requested location."}), weather_response.status_code
            weather = weather_response.json()
        except requests.RequestException as exc:
            return service_error("Weather service", exc)
        except ValueError:
            return jsonify({"error": "Weather service returned an invalid response."}), 502

    try:
        planner_response = requests.post(
            f"{PLANNER_SERVICE_URL}/recommendations",
            json={"preferences": payload["preferences"], "weather": weather},
            timeout=REQUEST_TIMEOUT,
        )
        return jsonify({"weather": weather, **planner_response.json()}), planner_response.status_code
    except requests.RequestException as exc:
        return service_error("Planner service", exc)
    except ValueError:
        return jsonify({"error": "Planner service returned an invalid response."}), 502