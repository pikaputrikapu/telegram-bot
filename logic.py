import time
from settings import *
from storage import pets, save_pets



def clamp(value,max_value):
    return max(0, min(value, max_value))

def create_pet(user_id, animal, name):
    pet = {
        'character': animal,
        'name': name,
        'satiety': START_STAT,
        'mood': START_STAT,
        'energy': START_STAT,
        'coins': START_COINS,
        'inventory': {},
        'items': {},
        'statistics':  dict(DEFAULT_STATISRICS),
        'achievements': [],
        'level': 0,
        'xp': 0,
        'last_update': time.time()

        
    }
    pets[user_id] = pet
    save_pets()
    return pet

def check_achievements(pet):
    new_ids = []
    for ach_id, ach in ACHIEVEMENTS.items():
        if ach_id in pet['achievements']:
            continue
        if get_achievements_value(pet, ach) >= ach['goal']:
            pet['achievements'].append(ach_id)
            new_ids.append(ach_id)
            pet['xp'] += ach['xp']
    if new_ids:
        level_up(pet)
        save_pets()
    return new_ids

def level_up(pet):
    while pet["xp"] >= xp_needed(pet['level']):
        pet['xp'] -= xp_needed(pet['level'])
        pet["level"] += 1
    else:
        return

def xp_needed(level):
    return int(LEVEL_UP * 1.25 ** level)

def get_achievements_value(pet, ach):
    if 'statistics' in ach:
        return pet['statistics'].get(ach['statistics'], 0)
    return pet[ach['field']]

def update_pet_stats(pet):
    current_time = time.time()
    elapssed_time = current_time - pet['last_update']
    intervals = int(elapssed_time // DECAY_INTERVAL)

    if intervals <= 0:
        return
    
    pet['satiety'] = max(0, pet['satiety'] - (DECAY_SATIETY_LOSS - find_items(pet, 'satiety_decay')) * intervals)
    pet['mood'] = max(0, pet['mood'] - (DECAY_MOOD_LOSS - find_items(pet, 'mood_decay')) * intervals)
    pet['energy'] = max(0, pet['energy'] - (DECAY_ENERGY_LOSS - find_items(pet, 'energy_decay')) * intervals)
    pet['last_update'] += intervals * DECAY_INTERVAL

    save_pets()

def find_items(pet, bonus_key):
    total = 0
    for item_id in pet.get('items', {}):
        bonus = SHOP_ITEMS[item_id].get('passive_bonus', {})
        total += bonus.get(bonus_key, 0)
    return total

def find_pet(user_id):
    pet = pets.get(user_id)
    if pet is not None:
        for key, value in DEFAULT_STATISRICS.items():
            pet['statistics'].setdefault(key, value)
        update_pet_stats(pet)
    return pet

def get_state(pet):
    if pet['energy'] < LOW_STAT:
        return "sleepy"
    if pet['satiety'] < LOW_STAT:
        return "hungry"
    if pet['mood'] < LOW_STAT:
        return "sad"
    average = (pet['mood'] + pet['satiety'] + pet['energy']) / 3
    if average >= HAPPY_STAT:
        return "happy"
    return "normal"

# ----------------------

def do_feed(pet):
    if pet['satiety'] >= get_max_stat(pet) :
        return 'твой питомец уже сыт'
    pet['satiety'] = min(pet['satiety'] + FEED_SATIETY_GAIN, get_max_stat(pet) )
    pet['statistics']['feeds'] += 1
    check_achievements(pet)
    save_pets()
    return f"ты покормил {pet['name']}! сытость: {pet['satiety']}/{[get_max_stat(pet)]}"

def do_sleep(pet):
    if pet['energy'] >= get_max_stat(pet) :
        return f"{pet['name']} полон сил и пока не хочет спать!"
    pet['energy'] = min(get_max_stat(pet) ,pet['energy'] + SLEEP_ENERGY_GAIN)
    pet['satiety'] = max(0, pet['satiety'] - SLEEP_SATIETY_COST)
    save_pets()
    return(
        f"{pet['name']} поспал и отдохнул!\n\n"
        f"энергия: {pet['energy']}/{get_max_stat(pet) }\n"
        f"Сытость: {pet['satiety']}/{get_max_stat(pet) }"
    )

def apply_game_result(pet, won, draw, result_text):
    pet['energy'] = max(pet['energy'] - PLAY_ENERGY_COST, 0)
    pet['satiety'] = max(pet['satiety'] - PLAY_SATIETY_COST, 0)
    if won:
        pet['mood'] = min(pet['mood'] + PLAY_MOOD_GAIN, get_max_stat(pet) )
        pet['coins'] += COINS_WIN
        pet['statistics']['wons'] += 1
        pet['xp'] += 10
    if draw:
        pet['mood'] = min(pet['mood'] + PLAY_MOOD_GAIN//2, get_max_stat(pet) )
        pet['coins'] += COINS_DRAW
        pet['xp'] += 5

    
    if won:
        pet['statistics']['wons_row'] += 1
    else:
        pet['statistics']['wons_row'] = 0
    level_up(pet)
    check_achievements(pet)
    save_pets()
    return result_text


def do_buy(pet, item_id):
    item = SHOP_ITEMS.get(item_id)
    if item is None:
        return "Такого товара нет"

    if pet['level'] < item.get('min_level', 0):
        return f"Предмет можно будет купить с уровня {item['min_level']}"
    if pet['coins'] < item['price']:
        return f"Не хватает монет! Нужно: {item['price']} монет, а у тебя: {pet['coins']} монет"

    inventory = pet['inventory']
    items = pet['items']

    if 'passive_bonus' in item and item_id not in pet['items']:
        items[item_id] = items.get(item_id, 0) + 1
    elif item_id in pet['items']:
        return "Нельзя купить больше одного предмета"

    inventory[item_id] = inventory.get(item_id, 0) + 1
    pet['coins'] -= item['price']
    pet['statistics']['purchases'] += 1
    save_pets()
    return f"Ты купил {item['name']}! монеты: {pet['coins']}"

def do_use(pet, item_id):
    inventory = pet['inventory']
    if inventory.get(item_id, 0) <= 0:
        return "У тебя не такого предмета"
    item = SHOP_ITEMS[item_id]
    checks = []
    for stat, value in item['effects'].items():
        checks.append(value > 0 and pet[stat] < get_max_stat(pet))
    if not any(checks):
        return f"{pet['name']} это сейчас не нужно"
    
    for stat, value in item['effects'].items():
        pet[stat] = clamp(pet[stat] + value, get_max_stat(pet))
    inventory[item_id] -= 1
    if inventory[item_id] == 0:
        del inventory[item_id]
    save_pets()
    return (f"ты использовал {item['name']}!"
            f"сытость: {pet['satiety']}, настроение: {pet['mood']},"
            f"энергия: {pet['energy']}")

def check_can_play(pet):
    if pet['satiety'] < PLAY_SATIETY_COST:
        return'Твой питомец слишком голоден, чтобы играть!'

    if pet['energy'] < PLAY_ENERGY_COST:
        return'Твой питомец слишком устал, чтобы играть'

    if pet['mood'] >= get_max_stat(pet):
        return'Твой питомец уже счастлив!'

    return None

def get_stage(pet):
    return min(pet['level'] // EVOLUTION_STEP, len(STAGE_NAMES) - 1)

def get_max_stat(pet):
    return MAX_STAT + (get_stage(pet) * STAGE_STAT_BONUS)
        

def  is_valid_name(name):
    return MIN_NAME_LENGHT <= len(name) <= MAX_NAME_LENGHT

def rename_pet(pet,new_name):
    new_name = new_name.strip()
    if not is_valid_name(new_name):
        return False
    pet['name'] = new_name
    save_pets()
    return True