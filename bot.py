import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import CommandStart, Command

from config import API_TOKEN
from db import SessionLocal, init_db
from models import User

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
class UserActions(StatesGroup):
    choosing_action = State()
    waiting_for_apartment = State()
    waiting_for_residents_count = State()
    waiting_for_pets = State()
    waiting_for_contacts = State()
    waiting_for_emergency_contact = State()
    waiting_for_residents_contacts = State()
# 📱 Кнопка для номера
contact_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Поділитися номером", request_contact=True)]
    ],
    resize_keyboard=True
)


# 🚀 /start
@dp.message(CommandStart())
async def start_handler(message: Message):
    db = SessionLocal()

    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        await message.answer("Ти вже зареєстрований ✅")
    else:
        await message.answer(
            "Привіт! Поділись номером телефону",
            reply_markup=contact_kb
        )

    db.close()


# 📞 контакт
@dp.message(F.contact)
async def contact_handler(message: Message):
    db = SessionLocal()

    contact = message.contact

    # перевірка що це свій номер
    if contact.user_id != message.from_user.id:
        await message.answer("❌ Надішли свій номер!")
        db.close()
        return

    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        await message.answer("Ти вже зареєстрований ✅")
        db.close()
        return

    new_user = User(
        telegram_id=message.from_user.id,
        phone=contact.phone_number,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )

    db.add(new_user)
    db.commit()

    await message.answer(
        "✅ Реєстрація успішна!",
        reply_markup=ReplyKeyboardRemove()
    )

    db.close()


# 📌 /me
@dp.message(Command("me"))
async def me_handler(message: Message):
    db = SessionLocal()

    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if not user:
        await message.answer("Ти не зареєстрований")
    else:
        await message.answer(
            f"📱 Телефон: {user.phone}\n"
            f"👤 Ім'я: {user.first_name}\n"
            f"Номер квартир: {user.h_number}\n"
            f"Хто ще проживає в квартирі: {user.who_else}\n"
            f"Кількість людей: {user.amount+1}\n"
            f"Тварини: {user.pets}\n"
            f"Телефон контактної особи поза будинком: {user.roduchi}"
        )

    db.close()

@dp.message(Command('send_info'))
async def send_info_handler(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if not user:
        await message.answer("Ти не зареєстрований")
        db.close()
        return

    await message.answer(
        "Що саме хочеш змінити?",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏠 Змінити квартиру")],
                [KeyboardButton(text="👥 Змінити кількість жильців")],
                [KeyboardButton(text="Змінити відомості про домашніх тварин")],
                [KeyboardButton(text="Змінити контактні данні жильців")],
                [KeyboardButton(text="Змінити данні контактної особи поза будинком")],
            ],
            resize_keyboard=True
        )
    )

    await state.set_state(UserActions.choosing_action)

    db.close()
from aiogram import F

@dp.message(UserActions.choosing_action, F.text == "🏠 Змінити квартиру")
async def change_apartment(message: Message, state: FSMContext):
    await message.answer("Введи номер квартири:")
    await state.set_state(UserActions.waiting_for_apartment)


@dp.message(UserActions.choosing_action, F.text == "👥 Змінити кількість жильців")
async def change_residents_count(message: Message, state: FSMContext):
    await message.answer("Введи кількість жильців:")
    await state.set_state(UserActions.waiting_for_residents_count)


@dp.message(UserActions.choosing_action, F.text == "Змінити відомості про домашніх тварин")
async def change_pets(message: Message, state: FSMContext):
    await message.answer("Опиши домашніх тварин:")
    await state.set_state(UserActions.waiting_for_pets)


@dp.message(UserActions.choosing_action, F.text == "Змінити контактні данні жильців")
async def change_contacts(message: Message, state: FSMContext):
    await message.answer("Введи контактні дані жильців:")
    await state.set_state(UserActions.waiting_for_contacts)


@dp.message(UserActions.choosing_action, F.text == "Змінити данні контактної особи поза будинком")
async def change_emergency(message: Message, state: FSMContext):
    await message.answer("Введи контакт поза будинком:")
    await state.set_state(UserActions.waiting_for_emergency_contact)



@dp.message(UserActions.waiting_for_apartment)
async def save_apartment(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        user.h_number = message.text
        db.commit()
        await message.answer("✅ Квартиру оновлено")
    db.close()
    await state.set_state(UserActions.choosing_action)

@dp.message(UserActions.waiting_for_residents_count)
async def save_residents_count(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        user.amount = message.text
        db.commit()
        await message.answer("✅ Кількість жильців оновлено")
    db.close()
    await state.set_state(UserActions.choosing_action)

@dp.message(UserActions.waiting_for_pets)
async def save_pets(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        user.pets = message.text
        db.commit()
        await message.answer("✅ Дані про тварин оновлено")
    db.close()
    await state.set_state(UserActions.choosing_action)

@dp.message(UserActions.waiting_for_contacts)
async def save_contacts(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        user.who_else = message.text
        db.commit()
        await message.answer("✅ Контактні дані оновлено")
    db.close()
    await state.set_state(UserActions.choosing_action)

@dp.message(UserActions.waiting_for_emergency_contact)
async def save_emergency(message: Message, state: FSMContext):
    db = SessionLocal()
    user = db.query(User).filter(User.telegram_id == message.from_user.id).first()

    if user:
        user.roduchi = message.text
        db.commit()
        await message.answer("✅ Контакт поза будинком оновлено")

    db.close()
    await state.set_state(UserActions.choosing_action)

async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())