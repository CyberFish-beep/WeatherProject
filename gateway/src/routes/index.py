from flask import Blueprint, request, jsonify
import requests

gateway_routes = Blueprint('gateway_routes', __name__)

@gateway_routes.route('/weather', methods=['GET'])
def get_weather():
    city = request.args.get('city')
    if not city:
        return jsonify({"error": "City parameter is required"}), 400

    # Use the Docker service name as the hostname
    weather_service_url = f"http://weather-service:5000/weather?city={city}"
    response = requests.get(weather_service_url)

    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch weather data"}), response.status_code

    return jsonify(response.json()), 200

@gateway_routes.route('/weather', methods=['GET'])
def get_weather():
    city = request.args.get('city')
    longitude = request.args.get('longitude')  # Add longitude as a query parameter

    if not city or not longitude:
        return jsonify({"error": "City and longitude parameters are required"}), 400

    # Use the Docker service name as the hostname
    weather_service_url = f"http://weather-service:5000/weather?city={city}&longitude={longitude}"
    response = requests.get(weather_service_url)

    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch weather data"}), response.status_code

    return jsonify(response.json()), 200