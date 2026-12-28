PETS_FILE = 'pets.json'

#Список питомцев
characters = {
    "Кот 😺": "😺",
    "Собака 🐶": "🐶",
    "Кролик 🐰": "🐰"
}

IMAGE_DIR = 'images'
DEFAULT_STATE = 'normal'
IMAGE_FOLDERS = {
    "Кот 😺": "cat",
    "Собака 🐶": "dog",
    "Кролик 🐰": "rabbit"
}

CB_FEED = 'pet_feed'
CB_PLAY = 'pet_play'
CB_SLEEP = 'pet_sleep'
CB_REFRESH = 'pet_refresh'
PET_ACTIONS = [CB_FEED,CB_PLAY,CB_REFRESH, CB_SLEEP]

CB_BUY_PREFIX = 'buy_'
CB_USE_PREFIX = 'use_'

#Питомцы пользователей
pets = {}

MAX_STAT = 100
START_STAT = 70
MIN_NAME_LENGHT = 2
MAX_NAME_LENGHT = 10
DECAY_INTERVAL = 10
DECAY_SATIETY_LOSS = 5
DECAY_MOOD_LOSS = 5
DECAY_ENERGY_LOSS = 5

START_COINS = 100
COINS_WIN = 10
COINS_DRAW = 5

ACHIEVEMENTS = {
    "first_feed": {"name": "Первый обед",    "desc": "покормить питомца",            "statistics": "feeds",        "goal": 1, "xp": 30},
    "feed_10":    {"name": "Гурман",         "desc": "покормить 10 раз",             "statistics": "feeds",        "goal": 10, "xp": 50},
    "first_win":  {"name": "Первая победа",  "desc": "выиграть в игру",              "statistics": "wons",    "goal": 1, "xp": 30},
    "wins_5":     {"name": "Чемпион",        "desc": "выиграть 5 игр подряд",               "statistics": "wons_row",    "goal": 1, "xp": 50},
    "first_buy":  {"name": "Первая покупка", "desc": "купить предмет в магазине",    "statistics": "purchases", "goal": 1, "xp": 50},
    "rich_500":   {"name": "Миллионер",         "desc": "заработать в играх 500 монет",  "field": "coins", "goal": 500, "xp": 100},
}

SHOP_ITEMS = {
    "golden_bowl": {"name": "золотая миска", "price": 50, "passive_bonus": {"satiety_decay": 2}, "desc": "сытость уменьшается медленнее на 2", "min_level": 3, "food": False},
    "soft_bed": {"name": "тёплая кроватка", "price": 50, "passive_bonus": {"energy_decay": 2}, "desc": "энергия уменьшается медленнее на 2", "min_level": 3, "food": False},
    "plush_toy": {"name": "плюшевая игрушка", "price": 50, "passive_bonus": {"mood_decay": 2}, "desc": "настроение уменьшается медленнее на 2", "min_level": 3, "food": False},
    #значение price -1000 добавленно для тестов
    "cookie": {"name": "печенье", "price": -1000, "effects": {"satiety": 25}, "desc": "+20 🍖", "food": True},
    "fish": {"name": "рыба", "price": 15, "effects": {"satiety": 30}, "desc": "+25 🍖", "food": True},
    "bone": {"name": "кость", "price": 5, "effects": {"satiety": -5, "mood": +5}, "desc": "+5 🍖", "food": True},
    "meat": {"name": "мясо", "price": 20, "effects": {"satiety": +40}, "desc": "+40 🍖", "food": True}
}

FEED_SATIETY_GAIN = 10

PLAY_MOOD_GAIN = 10
PLAY_ENERGY_COST = 10
PLAY_SATIETY_COST = 5
GAME_HAND = 'Угадай руку 🙌'
NUMBER_GAME = 'Угадай число 🔢'
BACK_BUTTON = 'Назад🔙'
ROCK_PAPER_SCISSORS = 'камень ножницы бумага'


SLEEP_ENERGY_GAIN = 25
SLEEP_SATIETY_COST = 10

BAR_LENGTH = 10
FULL_BLOCK = '🟩'
EMPTY_BLOCK = '⬜'

LOW_STAT = 20
HAPPY_STAT = 70

MAX_ATTEMPTS = 3

LEVEL_UP = 100

STATE_TEXT = {
    'sleepy': "хочет спать",
    'hungry': "голодный",
    'sad': "грустит",
    'happy': "Всё супер",
    'normal': "Всё норм"
}

DEFAULT_STATISRICS = {
    "feeds": 0,
    "wons": 0,
    "purchases": 0,
    "wons_row": 0,
    "coins": 0
}

EVOLUTION_STEP = 5
STAGE_STAT_BONUS = 10

STAGE_NAMES = [
    '1','2','3','4','5','6','7','8','9','10'
]