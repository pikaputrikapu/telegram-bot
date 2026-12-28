import telebot, time, random, os
from telebot.apihelper import ApiTelegramException
from telebot import types
from config import TOKEN
from storage import load_pets
from logic import (
    create_pet, find_pet, get_state, do_feed, do_sleep, do_buy, do_use, check_can_play,
    apply_game_result, rename_pet, check_achievements, is_valid_name, get_max_stat 
)
from settings import *


bot = telebot.TeleBot(TOKEN, threaded = False)

def build_inventory_text(pet):
    inventory = pet['inventory']
    if not inventory:
        return "У тебя нет предметов в инвентаре."
    usable = {}
    for item_id, count in inventory.items():
        if 'effects' in SHOP_ITEMS[item_id]:
            usable[item_id] = count

    if not usable:
        return "У тебя нет используемых предметов в инвентаре."

    text = "Инвентарь:\n\n"
    for item_id, count in usable.items():
        item = SHOP_ITEMS[item_id]
        text += f"{item['name']} x{count} - {item['desc']}\n"
    return text

def get_inventory_keyboard(pet):
    Keyboard = types.InlineKeyboardMarkup()
    for item_id, count in pet['inventory'].items():
        item = SHOP_ITEMS[item_id]
        if 'effects' not in item:
            continue
        Keyboard.row(types.InlineKeyboardButton(
            f"Использовать {item['name']} x{count}",
            callback_data=CB_USE_PREFIX + item_id
        ))
    return Keyboard

@bot.message_handler(func=lambda message: message.text == "Инвентарь")
def open_inentory(message):
    pet = get_pet(message)
    if pet is None:
        return
    bot.send_message(message.chat.id,
                      build_inventory_text(pet),
                      reply_markup=get_inventory_keyboard(pet))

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

def get_mood(pet):
    return STATE_TEXT[get_state(pet)]

def get_pet_image_path(pet):
    folder = os.path.join(IMAGE_DIR, IMAGE_FOLDERS[pet['character']])
    path = os.path.join(folder, f"{get_state(pet)}.png")
    if os.path.exists(path):
        return path
    path = os.path.join(folder, f"{DEFAULT_STATE}.png")
    if os.path.exists(path):
        return path 
    return None

def make_bar (value):
    filled = value * BAR_LENGTH // MAX_STAT
    empty = BAR_LENGTH - filled
    return FULL_BLOCK * filled + EMPTY_BLOCK * empty

def show_earned_achievements(message):
    pet = get_pet(message)
    for ach_id in check_achievements(pet):
        ach = ACHIEVEMENTS[ach_id]
        bot.send_message(message.chat.id, f"🏆 Достижение: {ach['name']}\n{ach['desc']}")

def get_pet(message):
    pet = find_pet(message.from_user.id)
    if pet is None: 
        bot.send_message(message.chat.id, "У тебя нет питомца. напиши /start, чтобы завести его.")
        return None
    return pet

def get_main_keyboard():
    Keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    Keyboard.row('Мой питомец', 'Покормить', 'Поиграть', 'Поспать', 'Еда')
    Keyboard.row('Поменять имя', 'Инвентарь', "Уровень", "Магазин")
    return Keyboard

def get_games_keyboard():
    Keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    Keyboard.row(GAME_HAND)
    Keyboard.row(BACK_BUTTON)
    Keyboard.row(NUMBER_GAME)
    Keyboard.row(ROCK_PAPER_SCISSORS)
    return Keyboard

def get_number_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True)
    keyboard.row('1','2','3','4','5','6','7','8','9','10')
    return keyboard

def get_pet_inline_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    keyboard.row(
        types.InlineKeyboardButton('Покормить', callback_data=CB_FEED),
        types.InlineKeyboardButton('Поиграть', callback_data=CB_PLAY)
    )
    keyboard.row(
        types.InlineKeyboardButton('Поспать', callback_data=CB_SLEEP),
        types.InlineKeyboardButton('Обновить', callback_data=CB_REFRESH)
    )
    return keyboard

def clamp(value):
    return max(0, min(value, MAX_STAT))

def get_food_shop_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    for item_id, item in SHOP_ITEMS.items():
        if item['food'] == True:
            keyboard.row(types.InlineKeyboardButton(
            f"{item['name']} - {item['price']} монет ({item['desc']})",
        callback_data=CB_BUY_PREFIX + item_id
        ))
    return keyboard

def get_items_shop_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    for item_id, item in SHOP_ITEMS.items():
        if item['food'] == False:
            keyboard.row(types.InlineKeyboardButton(
            f"{item['name']} - {item['price']} монет ({item['desc']}). этот предмет доступен с {item['min_level']} уровня",
        callback_data=CB_BUY_PREFIX + item_id
        ))
    return keyboard

def build_shop_text(pet):
    return (f"🛒 еда \n\n"
            f'💰 у тебя {pet["coins"]}'
            f'\n сытость: {pet["satiety"]}/{MAX_STAT}\n'
            f'\n Энергия: {pet["energy"]}/{MAX_STAT}\n'
            f'\n Настроение: {pet["mood"]}/{MAX_STAT}\n'
            )

    
def build_pet_card(pet):
    emoji = characters[pet['character']]
    return(
        f"Вид: {pet['character']}\n"
        f"имя: {pet['name']}\n"
        f"Состояние: {get_state(pet)}\n"
        f"Сытость: {pet['satiety']}\n"
        f"{make_bar(pet['satiety'])}\n"
        f"настроение: {pet['mood']}\n"
        f"{make_bar(pet['mood'])}\n"
        f"Энергия: {pet['energy']}\n" 
        f"{make_bar(pet['energy'])}\n"
        f"Монеты: {pet['coins']}\n"
        f"Обновлено: {time.strftime('%H:%M:%S')}"
    )

def send_pet_card(chat_id, pet):
    path = get_pet_image_path(pet)
    if path is None:
        bot.send_message(chat_id, build_pet_card(pet), reply_markup=get_pet_inline_keyboard())
        return
    with open(path, 'rb') as photo:
        bot.send_photo(
            chat_id,
            photo,
            caption=build_pet_card(pet),
            reply_markup=get_pet_inline_keyboard()
        
        )

def remove_card_buttons(message):
    try:
        bot.edit_message_reply_markup(
            message.chat.id,
            message.message_id,
            reply_markup=None        )
    except ApiTelegramException:
        pass

def open_games_menu(chat_id):
    bot.send_message(chat_id, 'во что поиграем?', reply_markup=get_games_keyboard())
    bot.clear_step_handler_by_chat_id(chat_id)
    bot.register_next_step_handler_by_chat_id(chat_id, choose_game)



@bot.message_handler(func=lambda message: message.text == 'Поменять имя')
def change_name(message):
    bot.send_message(message.chat.id, "Напиши новое имя питомца.")
    bot.clear_step_handler_by_chat_id(message.chat.id)
    bot.register_next_step_handler(message, change_name_answer)

def change_name_answer(message):
    pet = get_pet(message)
    new_name = message.text.strip()
    pet['name'] = new_name
    bot.send_message(message.chat.id, f"Новое имя твоего питомца: {pet['name']}", reply_markup=get_main_keyboard())

def finish_game(message, pet, won, draw, result_text):
    result_text = apply_game_result(pet, won, draw, result_text)
    bot.send_message(message.chat.id,
     f"{result_text}\n Настроение питомца: {pet['mood']}, опыт питомца: {[pet['xp']]}, уровень питомца: {pet['level']}",
      reply_markup=get_main_keyboard())






@bot.message_handler(commands=['start'])
def start (message):
    bot.clear_step_handler_by_chat_id(message.chat.id)
    user_id = message.from_user.id
    pet = find_pet(user_id)
    if pet is not None:
        emoji = characters[pet['character']]
        bot.send_message(
            message.chat.id,
            f"{emoji} с возвращением\n\n"
            f"Имя: {pet['name']}\n"
            f"Вид: {pet['character']}\n"
            "Выбери действие с помощью кнопок ниже",
            reply_markup=get_main_keyboard()
        )
        return
    Keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)

    Keyboard.row(*characters.keys())

    bot.send_message(message.chat.id, "Привет! Выбери питомца:", reply_markup=Keyboard)
    bot.register_next_step_handler(message, choose_animal)

@bot.message_handler(func=lambda message: message.text == 'Еда')
def open_food_shop(message):
    pet = get_pet(message)
    if pet is None:
        return
    bot.send_message(message.chat.id, build_shop_text(pet), reply_markup=get_food_shop_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith(CB_BUY_PREFIX))
def buy_callback(call):
    pet = find_pet(call.from_user.id)
    if pet is None:
        bot.answer_callback_query(call.id, "У тебя нет питомца,напиши /start", show_alert = True)
        return
    item_id = call.data[len(CB_BUY_PREFIX):]
    bot.answer_callback_query(call.id, do_buy(pet, item_id))
    if SHOP_ITEMS[item_id]['food'] == True:
        try:
            bot.edit_message_text(
                build_shop_text(pet),
                call.message.chat.id,
                call.message.message_id,
                reply_markup=get_food_shop_keyboard()
            )
        except ApiTelegramException:
            pass
    else:
        try:
            bot.edit_message_text(
            build_shop_text(pet),
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_items_shop_keyboard()
        )
        except ApiTelegramException:
            pass

def choose_animal(message):
    if message.text == "/start":
        start(message)
        return
    animal = message.text
    if animal not in characters:
        bot.send_message(message.chat.id, "Выбери с помощью кнопок!")
        bot.register_next_step_handler(message, choose_animal)
        return
    bot.send_message(message.chat.id, "Как назовём питомца: ", reply_markup=types.ReplyKeyboardRemove())
    bot.register_next_step_handler(message, choose_name, animal)

def choose_name(message, animal):
    if message.text == "/start":
        start(message)
        return
    if message.text is None:
        bot.send_message(message.chat.id, "Папишии имя текстом.")
        bot.register_next_step_handler(message, choose_name, animal)
        return
    name = message.text.strip()

    if not is_valid_name(name):
        bot.send_message(message.chat.id, f"Имя должно быть от {MIN_NAME_LENGHT} до {MAX_NAME_LENGHT} символов")
        bot.register_next_step_handler(message, choose_name, animal)
        return
    user_id = message.from_user.id
    pet = create_pet(user_id, animal, name)
    emoji = characters[animal]

    bot.send_message(
        message.chat.id,
        f"{emoji} у тебя появился питоме\n\n"
        f"Вид: {animal}\n"
        f"имя: {name}\n\n"
        f"Не забывай его кормить и играть с ним!",
        reply_markup=get_main_keyboard()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith(CB_USE_PREFIX))
def use_callback(call):
    pet = find_pet(call.from_user.id)
    if pet is None:
        bot.answer_callback_query(call.id, "У тебя не питомца, напиши /start", show_alert=True)
        return
    item_id = call.data[len(CB_USE_PREFIX):]
    bot.answer_callback_query(call.id, do_use(pet, item_id))
    try:
        bot.edit_message_text(
            build_inventory_text(pet),
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_inventory_keyboard(pet)
        )
    except ApiTelegramException:
        pass

@bot.callback_query_handler(func=lambda call: call.data in PET_ACTIONS)
def pet_card_callback(call):
    pet = find_pet(call.from_user.id)
    games_opened = False
    
    if pet is None:
        bot.answer_callback_query(call.id,  "У тебя нет питомца. напиши /start, чтобы завести его.", show_alert=True)
        return
    if call.data == CB_FEED:
        popup = do_feed(pet)
    elif call.data == CB_SLEEP:
        popup = do_sleep(pet)
    elif call.data == CB_PLAY:
        error = check_can_play(pet)
        if error:
            popup = error
        else:
            popup = 'Выбери одну из игр'
            games_opened = True
    else:
        popup = 'Обновлено!'

    bot.answer_callback_query(call.id, popup)
    remove_card_buttons(call.message)
    if games_opened:
        open_games_menu(call.message.chat.id)
    else:
        send_pet_card(call.message.chat.id, pet)

@bot.message_handler(func=lambda message: message.text == "Мой питомец")
def show_pet(message):

    pet = get_pet(message)
    if pet is None:
        return

    send_pet_card(message.chat.id, pet)


@bot.message_handler(func=lambda message: message.text == 'Покормить')
def feed_pet(message):
    pet = get_pet(message)
    if pet is None:
        return 
    bot.send_message(message.chat.id, do_feed(pet))

@bot.message_handler(func=lambda message: message.text == 'Поиграть')
def play_with_pet(message):

    pet = get_pet(message)

    if pet is None:
        return
    error = check_can_play(pet)
    if error:
        bot.send_message(message.chat.id, error)
        return

    open_games_menu(message.chat.id)

def choose_game(message):
    text = message.text

    if text == "/start":
        start(message)
        return
    if text == BACK_BUTTON:
        bot.send_message(message.chat.id, 'Ладно, давай в другой раз', reply_markup=get_main_keyboard())
    elif text == GAME_HAND:
        start_hand_game(message)
    elif text == NUMBER_GAME:
        start_number_game(message)
    elif text == ROCK_PAPER_SCISSORS:
        rock_paper_scissors(message)
    else:
        bot.send_message(message.chat.id, 'Выбери игру кнопкой!')
        bot.register_next_step_handler(message, choose_game)

def start_hand_game(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row('В левой','В правой')

    bot.send_message(message.chat.id, "Выбери правильную руку.", reply_markup=keyboard)

    bot.clear_step_handler_by_chat_id(message.chat.id)
    bot.register_next_step_handler(message, hand_game_answer)

def hand_game_answer(message):
    text = message.text
    pet = get_pet(message)
    correct_hand = random.randint(1, 2)


    if text == "/start":
        start(message)
        return
    if text not in ['В левой','В правой']:
        bot.send_message(message.chat.id, 'Выбери руку кнопкой!')
        bot.register_next_step_handler(message, hand_game_answer)
        return


    if(text == 'В левой' and correct_hand == 1) or (text == 'В правой' and correct_hand == 2):
        finish_game(message, pet, True, False, 'Ты угадал')
    else:      
        if correct_hand == 1:
            hand_name = 'в левой'
        else:
            hand_name = 'в правой'  
        finish_game(message, pet, False, False, f'Ты не угадал. Лакомство было {hand_name} руке.')

def start_number_game(message):
    attempts = 0
    correct_number = random.randint(1,10)

    bot.send_message(message.chat.id, f"Выбери число от 1 до 10. у тебя {MAX_ATTEMPTS} попытки.", reply_markup=get_number_keyboard())

    bot.clear_step_handler_by_chat_id(message.chat.id)
    bot.register_next_step_handler(message, number_game_answer, correct_number, attempts)

def number_game_answer(message, correct_number, attempts):
    text = message.text
    if text == '/start':
        start(message)
        return
    if text is not None and text.isdigit():
        number = int(text)
    else:
        bot.send_message(message.chat.id, "Выбери число с помощью клавиатуры.", reply_markup=get_number_keyboard())
        bot.register_next_step_handler(message, number_game_answer, correct_number, attempts)
        return
    pet = get_pet(message)

    if attempts >= MAX_ATTEMPTS:
        bot.send_message(message.chat.id, 'Попытки закончились')
        finish_game(message, pet, False, False, f"Ты не угадал! Число было {correct_number}.")
    else:
        attempts += 1
        if number == correct_number:
            finish_game(message, pet, True, False, f"Ты угадал за {attempts} попытки! Число было {correct_number}.")
        elif number < correct_number:
            bot.send_message(message.chat.id, 'Число больше', reply_markup=get_number_keyboard())
            bot.register_next_step_handler(message, number_game_answer, correct_number, attempts)
        elif number > correct_number:
            bot.send_message(message.chat.id, 'Число меньше', reply_markup=get_number_keyboard())
            bot.register_next_step_handler(message, number_game_answer, correct_number, attempts)
        else:
            bot.send_message(message.chat.id, )

def rock_paper_scissors(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row('камень', 'ножницы', 'бумага')

    bot.send_message(message.chat.id, 'Выбери камень ножницы или бумагу', reply_markup=keyboard)

    bot.clear_step_handler_by_chat_id(message.chat.id)
    bot.register_next_step_handler(message, rock_paper_scissors_answer)

def rock_paper_scissors_answer(message):
    rock_paper_scissors_list = ['камень','ножницы','бумага']
    user_choice = message.text
    bot_choice = random.choice(rock_paper_scissors_list)
    pet = get_pet(message)

    if user_choice == '/start':
        start(message)
        return

    if user_choice not in rock_paper_scissors_list:
        bot.send_message(message.chat.id, 'Выбери камень, ножницы или бумагу с помощью кнопок снизу.')
        bot.register_next_step_handler(message, rock_paper_scissors_answer)
        return

    if user_choice == 'камень' and bot_choice == 'ножницы':
        finish_game(message, pet, True, False, f"Ты победил! Бот выбрал {bot_choice}")
    elif user_choice == 'ножницы' and bot_choice == 'бумага':
        finish_game(message, pet, True, False, f"Ты победил! Бот выбрал {bot_choice}")
    elif user_choice == 'бумага' and bot_choice == 'камень':
        finish_game(message, pet, True, False, f"Ты победил! Бот выбрал {bot_choice}")
    elif user_choice == bot_choice:
        finish_game(message, pet, False, True, 'Ничья!')
    else:
        finish_game(message, pet, False, False, 'Ты проиграл!')

@bot.message_handler(func=lambda message: message.text == 'Поспать')
def sleep(message):
    user_id = message.from_user.id

    pet = get_pet(message)
    if pet is None:
        return

    bot.send_message(message.chat.id, do_sleep(pet))

@bot.message_handler(commands=['help'])
def help(message):
    bot.send_message(message.chat.id, 
    "Команды:\n"
    "Посмотреть информацию о питомце - Мой питомец\n"
    "Увеличчить настроение - Поиграть\n"
    "Увеличить сытость - Покормить\n"
    "Увеличить энергию - Поспать\n"
    "Посмотреть информацию о боте - /about"
    )

def change_name_answer(message):
    pet = get_pet(message)
    if pet is None:
        return
    if message.text is None:
        bot.send_message(message.chat.id, "Напиши говое имя")
        bot.register_next_step_handler(message, change_name_answer)
        return
    if not rename_pet(pet, message.text):
        bot.send_message(message.chat.id,
        f"Имя должно быть от {MIN_NAME_LENGHT} до {MAX_NAME_LENGHT}")
        bot.register_next_step_handler(message, change_name_answer)
        return
    bot.send_message(message.chat.id, f"имя твоего питомц: {pet['name']}",
                    reply_markup=get_main_keyboard())

@bot.message_handler(commands=['about'])
def about(message):
    bot.send_message(
        message.chat.id,
        "Заглушка"
    )

@bot.message_handler(func=lambda message: message.text == 'Уровень')
def show_level(message):
    user_id = message.from_user.id
    pet = find_pet(user_id)
    bot.send_message(message.chat.id, f"Уровень: {pet['level']}, Опыт: {pet['xp']}")

@bot.message_handler(func=lambda message: message.text == 'Магазин')
def open_items_shop(message):
    pet = get_pet(message)
    if pet is None:
        return
    bot.send_message(message.chat.id, build_shop_text(pet), reply_markup=get_items_shop_keyboard())

    

@bot.message_handler(content_types=['text'])
def text_message(message):
    bot.send_message(message.chat.id, "Я тебя не понимаю. Используй кнопки в нижней части экрана")

load_pets()

bot.infinity_polling()