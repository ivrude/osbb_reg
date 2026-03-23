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
            f"👤 Ім'я: {user.first_name}"
            f"Хто ще проживає в квартирі: {user.who_else}"
            f"Їх контакти: {user.phone_else}"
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
                [KeyboardButton(text="👥 Змінити жильців")],
                [KeyboardButton(text="📞 Змінити контакти жильців")]
            ],
            resize_keyboard=True
        )
    )

    await state.set_state(UserActions.choosing_action)

    db.close()



async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())