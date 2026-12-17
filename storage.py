import json 
from settings import PETS_FILE, START_COINS

pets = {}

def save_pets():
    with open(PETS_FILE, 'w', encoding='utf-8') as file:
        json.dump(pets, file, ensure_ascii=False, indent=4)

def load_pets():
    try: 
        with open(PETS_FILE, 'r', encoding='utf-8') as file:
            saved_pets = json.load(file)
    except FileNotFoundError:
        return
    for user_id, pet in saved_pets.items():
        pet.setdefault('coins', START_COINS)
        pet.setdefault('inventory', {})
        pet.setdefault('stats', {})
        pet.setdefault('achievements', [])
        pets[int(user_id)] = pet