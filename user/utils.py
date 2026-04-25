import random
import requests
import os


def send_message_by_evolution_api(text, number):
    base_route = os.getenv("BASE_ROUTE_EVOLUTION_API")
    instance = os.getenv("INSTANCE_EVOLUTION_API")
    api_key = os.getenv("API_KEY_EVOLUTION_API")
    data = {"text": text, "number": number}
    headers = {"apikey": api_key}
    try:
        response = requests.post(
            f"{base_route}/message/sendText/{instance}", data=data, headers=headers
        )
        if response.status_code != 201:
            print(f"Falha ao enviar o código!")
            return None
        return True
    except:
        return None


def generate_random_code():
    code = str(random.randint(100000, 999999))
    return code
